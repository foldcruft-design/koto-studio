package com.koto.studio.projects

import android.content.Context
import com.koto.studio.core.AppResult
import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.core.runAppCatching
import com.koto.studio.domain.model.FileHistoryEntry
import com.koto.studio.domain.model.ProjectRecord
import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.domain.repository.FileHistoryRepository
import com.koto.studio.domain.repository.ProjectRepository
import com.koto.studio.git.GitWorkspaceManager
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream
import java.util.UUID

class ProjectManager(
    private val context: Context,
    private val projectRepository: ProjectRepository,
    private val historyRepository: FileHistoryRepository,
    private val gitManager: GitWorkspaceManager = GitWorkspaceManager()
) {
    private val projectsRoot: File by lazy {
        File(context.filesDir, "projects").apply { mkdirs() }
    }
    private val backupsRoot: File by lazy {
        File(context.filesDir, "backups").apply { mkdirs() }
    }

    suspend fun createProject(
        name: String,
        template: ProjectTemplateType = ProjectTemplateType.EMPTY,
        initGit: Boolean = false,
        customParentDir: File? = null
    ): AppResult<ProjectRecord> =
        runAppCatching {
            require(FileSafetyUtils.isValidFileName(name)) { "Недопустимое имя проекта" }
            val id = UUID.randomUUID().toString()
            val baseParent = customParentDir ?: projectsRoot
            if (!baseParent.exists()) baseParent.mkdirs()
            val dir = FileSafetyUtils.resolveSafeChild(baseParent, id)
            dir.mkdirs()

            // Default EMPTY creates a truly empty polyglot project with zero generated boilerplate files.
            val files = ProjectTemplates.generateFiles(template, name)
            files.forEach { (relPath, content) ->
                val target = FileSafetyUtils.resolveSafeChild(dir, relPath)
                target.parentFile?.mkdirs()
                target.writeText(content)
            }

            if (initGit) {
                gitManager.initRepository(dir, "main")
            }

            val record = ProjectRecord(
                id = id,
                name = name.trim(),
                language = template.primaryLanguage,
                locationUri = dir.absolutePath,
                modifiedAtMillis = System.currentTimeMillis(),
                templateType = template
            )
            projectRepository.upsert(record)
            record
        }

    fun getProjectsRootDir(): File = projectsRoot

    suspend fun saveFileWithHistory(
        projectId: String,
        projectDir: File,
        relativePath: String,
        content: String,
        note: String = "Сохранено в редакторе"
    ): AppResult<Unit> = runAppCatching {
        val target = FileSafetyUtils.resolveSafeChild(projectDir, relativePath)
        target.parentFile?.mkdirs()
        target.writeText(content)
        historyRepository.recordSave(
            FileHistoryEntry(
                projectId = projectId,
                relativePath = relativePath,
                content = content,
                savedAtMillis = System.currentTimeMillis(),
                note = note
            )
        )
        historyRepository.clearDraft("$projectId::$relativePath")
    }

    fun createBackup(project: ProjectRecord): AppResult<File> = runAppCatching {
        val sourceDir = File(project.locationUri)
        require(sourceDir.exists()) { "Папка проекта не найдена" }
        val backupFile = File(backupsRoot, "${project.id}_${System.currentTimeMillis()}.zip")
        FileOutputStream(backupFile).use { fos ->
            SafeZipManager.exportDirectory(sourceDir, fos)
        }
        backupFile
    }

    fun restoreBackup(backupZip: File, targetDir: File): AppResult<Int> = runAppCatching {
        require(backupZip.exists()) { "Файл резервной копии не найден" }
        FileInputStream(backupZip).use { fis ->
            SafeZipManager.extractSafely(fis, targetDir)
        }
    }
}
