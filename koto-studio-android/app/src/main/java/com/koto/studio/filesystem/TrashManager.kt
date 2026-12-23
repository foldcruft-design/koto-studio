package com.koto.studio.filesystem

import android.content.Context
import com.koto.studio.core.AppResult
import com.koto.studio.core.runAppCatching
import com.koto.studio.domain.model.ProjectRecord
import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.domain.model.TrashItem
import com.koto.studio.domain.model.TrashItemKind
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import java.io.File
import java.util.UUID

/**
 * Real persistent Trash bin under filesDir/.koto-trash/ with JSON metadata index.
 * Supports moving files, directories, and whole internal projects to Trash,
 * restoring them to their original locations, and permanent deletion.
 */
class TrashManager(private val filesRoot: File) {
    constructor(context: Context) : this(context.filesDir)

    private val json = Json { ignoreUnknownKeys = true; prettyPrint = false }
    private val trashRoot: File get() = File(filesRoot, ".koto-trash").apply { mkdirs() }
    private val indexFile: File get() = File(trashRoot, "trash_index.json")

    fun isInternalPath(file: File): Boolean {
        val rootCanonical = runCatching { filesRoot.canonicalPath }.getOrDefault(filesRoot.absolutePath)
        val targetCanonical = runCatching { file.canonicalPath }.getOrDefault(file.absolutePath)
        return targetCanonical == rootCanonical || targetCanonical.startsWith("$rootCanonical${File.separator}")
    }

    @Synchronized
    fun listItems(): List<TrashItem> {
        if (!indexFile.exists()) return emptyList()
        return runCatching {
            json.decodeFromString<List<TrashItem>>(indexFile.readText(Charsets.UTF_8))
                .sortedByDescending { it.deletedAtMillis }
        }.getOrDefault(emptyList())
    }

    @Synchronized
    fun moveFileOrDirToTrash(source: File): AppResult<TrashItem> = runAppCatching {
        require(source.exists()) { "Файл или папка не найдены: ${source.name}" }
        val id = UUID.randomUUID().toString()
        val bucket = File(trashRoot, id).apply { mkdirs() }
        val target = File(bucket, source.name)
        val fileCount = countFiles(source)
        val sizeBytes = calculateSize(source)
        val kind = if (source.isDirectory) TrashItemKind.DIRECTORY else TrashItemKind.FILE

        moveRecursively(source, target)
        AutoSaveGuard.markDeleted(source.absolutePath)

        val item = TrashItem(
            id = id,
            name = source.name,
            kind = kind,
            originalPath = source.absolutePath,
            trashedFolderName = id,
            sizeBytes = sizeBytes,
            fileCount = fileCount,
            deletedAtMillis = System.currentTimeMillis()
        )
        saveIndex(listItems() + item)
        item
    }

    @Synchronized
    fun moveProjectToTrash(project: ProjectRecord): AppResult<TrashItem> = runAppCatching {
        val sourceDir = File(project.locationUri)
        val id = UUID.randomUUID().toString()
        val fileCount = if (sourceDir.exists()) countFiles(sourceDir) else 0
        val sizeBytes = if (sourceDir.exists()) calculateSize(sourceDir) else 0L

        if (sourceDir.exists()) {
            val bucket = File(trashRoot, id).apply { mkdirs() }
            val target = File(bucket, sourceDir.name)
            moveRecursively(sourceDir, target)
            AutoSaveGuard.markDeletedTree(sourceDir)
        }

        val item = TrashItem(
            id = id,
            name = project.name,
            kind = TrashItemKind.PROJECT,
            originalPath = project.locationUri,
            trashedFolderName = id,
            sizeBytes = sizeBytes,
            fileCount = fileCount,
            deletedAtMillis = System.currentTimeMillis(),
            projectId = project.id,
            projectLanguage = project.language,
            projectTemplateName = project.templateType.name
        )
        saveIndex(listItems() + item)
        item
    }

    @Synchronized
    fun restoreItem(itemId: String): AppResult<TrashItem> = runAppCatching {
        val items = listItems()
        val item = items.firstOrNull { it.id == itemId } ?: error("Элемент не найден в корзине")
        val bucket = File(trashRoot, item.trashedFolderName)
        val original = File(item.originalPath)
        val stored = bucket.listFiles()?.firstOrNull()
        if (stored != null && stored.exists()) {
            original.parentFile?.mkdirs()
            val destination = if (original.exists()) {
                resolveNonConflicting(original)
            } else original
            moveRecursively(stored, destination)
            AutoSaveGuard.clearDeleted(destination.absolutePath)
        }
        bucket.deleteRecursively()
        saveIndex(items.filterNot { it.id == itemId })
        item
    }

    @Synchronized
    fun restoreProjectRecord(item: TrashItem): ProjectRecord = ProjectRecord(
        id = item.projectId ?: UUID.randomUUID().toString(),
        name = item.name,
        language = item.projectLanguage ?: "Mixed",
        locationUri = item.originalPath,
        modifiedAtMillis = System.currentTimeMillis(),
        templateType = item.projectTemplateName
            ?.let { runCatching { ProjectTemplateType.valueOf(it) }.getOrNull() }
            ?: ProjectTemplateType.EMPTY
    )

    @Synchronized
    fun deletePermanently(itemId: String): AppResult<Unit> = runAppCatching {
        val items = listItems()
        val item = items.firstOrNull { it.id == itemId } ?: return@runAppCatching
        File(trashRoot, item.trashedFolderName).deleteRecursively()
        saveIndex(items.filterNot { it.id == itemId })
    }

    @Synchronized
    fun emptyTrash(): AppResult<Int> = runAppCatching {
        val items = listItems()
        items.forEach { File(trashRoot, it.trashedFolderName).deleteRecursively() }
        saveIndex(emptyList())
        items.size
    }

    private fun saveIndex(items: List<TrashItem>) {
        trashRoot.mkdirs()
        indexFile.writeText(json.encodeToString(items), Charsets.UTF_8)
    }

    private fun moveRecursively(src: File, dst: File) {
        dst.parentFile?.mkdirs()
        if (src.renameTo(dst)) return
        if (src.isDirectory) {
            dst.mkdirs()
            src.listFiles().orEmpty().forEach { child ->
                moveRecursively(child, File(dst, child.name))
            }
            src.deleteRecursively()
        } else {
            src.inputStream().use { input ->
                dst.outputStream().use { output -> input.copyTo(output) }
            }
            src.delete()
        }
    }

    private fun resolveNonConflicting(file: File): File {
        val parent = file.parentFile ?: return file
        val base = file.nameWithoutExtension
        val ext = file.extension
        var idx = 1
        while (true) {
            val candidateName = if (file.isDirectory || ext.isEmpty()) {
                "${file.name}_restored_$idx"
            } else {
                "${base}_restored_$idx.$ext"
            }
            val candidate = File(parent, candidateName)
            if (!candidate.exists()) return candidate
            idx++
        }
    }

    companion object {
        fun countFiles(file: File): Int {
            if (!file.exists()) return 0
            if (file.isFile) return 1
            var total = 0
            file.listFiles().orEmpty().forEach { child ->
                if (child.name == ".koto-venv") return@forEach
                total += countFiles(child)
            }
            return total
        }

        fun calculateSize(file: File): Long {
            if (!file.exists()) return 0L
            if (file.isFile) return file.length()
            var total = 0L
            file.listFiles().orEmpty().forEach { child ->
                if (child.name == ".koto-venv") return@forEach
                total += calculateSize(child)
            }
            return total
        }
    }
}
