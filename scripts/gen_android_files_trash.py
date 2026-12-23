"""Trash, Standalone 'My Files', FileShareHelper, AutoSaveGuard, and unit tests for Koto Studio."""

from typing import Dict


def get_files_and_trash_modules() -> Dict[str, str]:
    base = "app/src/main/java/com/koto/studio"
    test = "app/src/test/java/com/koto/studio"
    return {
        f"{base}/domain/model/TrashModels.kt": """package com.koto.studio.domain.model

import kotlinx.serialization.Serializable

@Serializable
enum class TrashItemKind {
    FILE,
    DIRECTORY,
    PROJECT
}

@Serializable
data class TrashItem(
    val id: String,
    val name: String,
    val kind: TrashItemKind,
    val originalPath: String,
    val trashedFolderName: String,
    val sizeBytes: Long,
    val fileCount: Int,
    val deletedAtMillis: Long,
    val projectId: String? = null,
    val projectLanguage: String? = null,
    val projectTemplateName: String? = null
)
""",
        f"{base}/filesystem/AutoSaveGuard.kt": """package com.koto.studio.filesystem

import java.io.File
import java.util.Collections

/**
 * Prevents debounced auto-save coroutines from silently recreating files or projects
 * that the user just deleted or moved to Trash.
 */
object AutoSaveGuard {
    private val deletedPaths = Collections.synchronizedSet(mutableSetOf<String>())

    fun markDeleted(absolutePath: String) {
        val norm = normalize(absolutePath)
        if (norm.isNotEmpty()) deletedPaths.add(norm)
    }

    fun markDeletedTree(dir: File) {
        val norm = normalize(dir.absolutePath)
        if (norm.isNotEmpty()) deletedPaths.add(norm)
    }

    fun clearDeleted(absolutePath: String) {
        deletedPaths.remove(normalize(absolutePath))
    }

    fun isBlocked(absolutePath: String): Boolean {
        val target = normalize(absolutePath)
        if (target.isEmpty()) return false
        synchronized(deletedPaths) {
            return deletedPaths.any { blocked ->
                target == blocked || target.startsWith("$blocked/")
            }
        }
    }

    fun resetForTest() {
        deletedPaths.clear()
    }

    private fun normalize(path: String): String =
        path.replace('\\\\', '/').trimEnd('/')
}
""",
        f"{base}/filesystem/TrashManager.kt": """package com.koto.studio.filesystem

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
""",
        f"{base}/filesystem/StandaloneFilesManager.kt": """package com.koto.studio.filesystem

import android.content.Context
import com.koto.studio.core.AppResult
import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.core.runAppCatching
import com.koto.studio.domain.model.FileNode
import java.io.File
import java.util.Locale

/**
 * Manages standalone scripts and folders in "Мои файлы" (filesDir/standalone/),
 * strictly creating 0-byte empty files with zero boilerplate code or comments.
 */
class StandaloneFilesManager(private val filesRoot: File) {
    constructor(context: Context) : this(context.filesDir)

    val rootDir: File
        get() = File(filesRoot, "standalone").apply { mkdirs() }

    /**
     * Creates a strictly empty (0 bytes) file at relativePath inside rootDir.
     */
    fun createEmptyFile(baseDir: File = rootDir, relativePath: String): AppResult<File> = runAppCatching {
        baseDir.mkdirs()
        val trimmed = relativePath.trim().trimStart('/')
        require(trimmed.isNotBlank()) { "Имя файла не может быть пустым" }
        val target = FileSafetyUtils.resolveSafeChild(baseDir, trimmed)
        target.parentFile?.mkdirs()
        if (!target.exists()) {
            target.writeBytes(ByteArray(0))
        }
        AutoSaveGuard.clearDeleted(target.absolutePath)
        target
    }

    fun duplicate(baseDir: File, relativePath: String): AppResult<File> = runAppCatching {
        val src = FileSafetyUtils.resolveSafeChild(baseDir, relativePath)
        require(src.exists()) { "Исходный объект не найден" }
        val parent = src.parentFile ?: baseDir
        val dst = findUniqueCopyTarget(src, parent)
        if (src.isDirectory) {
            src.copyRecursively(dst, overwrite = false)
        } else {
            src.copyTo(dst, overwrite = false)
        }
        dst
    }

    private fun findUniqueCopyTarget(src: File, parent: File): File {
        var idx = 1
        while (true) {
            val candidateName = if (src.isDirectory) {
                "${src.name}_copy$idx"
            } else {
                val stem = src.nameWithoutExtension
                val ext = src.extension
                if (ext.isNotEmpty()) "${stem}_copy$idx.$ext" else "${src.name}_copy$idx"
            }
            val candidate = File(parent, candidateName)
            if (!candidate.exists()) return candidate
            idx++
        }
    }

    fun listRecursive(baseDir: File = rootDir, currentDir: File = baseDir): List<FileNode> {
        if (!currentDir.exists()) return emptyList()
        return currentDir.listFiles().orEmpty()
            .filterNot { it.name == ".koto-venv" || it.name == ".koto-trash" }
            .map { file ->
                val rel = file.canonicalFile.relativeTo(baseDir.canonicalFile).path.replace('\\\\', '/')
                FileNode(
                    id = rel,
                    name = file.name,
                    relativePath = rel,
                    isDirectory = file.isDirectory,
                    sizeBytes = if (file.isFile) file.length() else TrashManager.calculateSize(file),
                    lastModifiedMillis = file.lastModified(),
                    children = if (file.isDirectory) listRecursive(baseDir, file) else emptyList()
                )
            }
    }

    companion object {
        fun formatSize(bytes: Long): String = when {
            bytes < 1024L -> "$bytes Б"
            bytes < 1024L * 1024L -> String.format(Locale.getDefault(), "%.1f КБ", bytes / 1024.0)
            else -> String.format(Locale.getDefault(), "%.2f МБ", bytes / (1024.0 * 1024.0))
        }
    }
}
""",
        f"{base}/filesystem/FileShareHelper.kt": """package com.koto.studio.filesystem

import android.content.Context
import android.content.Intent
import java.io.File

object FileShareHelper {
    fun shareTextFile(context: Context, file: File): Boolean {
        if (!file.exists() || !file.isFile) return false
        return runCatching {
            val content = file.readText(Charsets.UTF_8)
            val intent = Intent(Intent.ACTION_SEND).apply {
                type = "text/plain"
                putExtra(Intent.EXTRA_SUBJECT, file.name)
                putExtra(Intent.EXTRA_TEXT, content)
            }
            context.startActivity(Intent.createChooser(intent, "Поделиться ${file.name}"))
        }.isSuccess
    }

    fun shareProjectSummary(context: Context, name: String, fileCount: Int): Boolean {
        return runCatching {
            val intent = Intent(Intent.ACTION_SEND).apply {
                type = "text/plain"
                putExtra(Intent.EXTRA_SUBJECT, name)
                putExtra(Intent.EXTRA_TEXT, "Проект Koto Studio: $name ($fileCount файл.)")
            }
            context.startActivity(Intent.createChooser(intent, "Поделиться проектом"))
        }.isSuccess
    }
}
""",
        f"{test}/EmptyFileAndTrashTest.kt": """package com.koto.studio

import com.koto.studio.core.AppResult
import com.koto.studio.domain.model.ProjectRecord
import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.domain.model.TrashItemKind
import com.koto.studio.filesystem.AutoSaveGuard
import com.koto.studio.filesystem.StandaloneFilesManager
import com.koto.studio.filesystem.TrashManager
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import java.io.File
import kotlin.io.path.createTempDirectory

class EmptyFileAndTrashTest {
    private lateinit var tempRoot: File
    private lateinit var trashManager: TrashManager
    private lateinit var standalone: StandaloneFilesManager

    @Before
    fun setUp() {
        AutoSaveGuard.resetForTest()
        tempRoot = createTempDirectory("koto_empty_trash_test").toFile()
        trashManager = TrashManager(tempRoot)
        standalone = StandaloneFilesManager(tempRoot)
    }

    @After
    fun tearDown() {
        AutoSaveGuard.resetForTest()
        tempRoot.deleteRecursively()
    }

    @Test
    fun newFilesAreStrictlyZeroBytesWithoutBoilerplate() {
        val names = listOf("script.py", "app.js", "index.html", "Main.kt", "Main.java", "style.css")
        names.forEach { name ->
            val res = standalone.createEmptyFile(relativePath = name)
            assertTrue("Failed to create $name", res is AppResult.Success)
            val file = (res as AppResult.Success).value
            assertTrue(file.exists())
            assertEquals("Expected 0 bytes for $name", 0L, file.length())
            assertEquals("Expected empty text for $name", "", file.readText(Charsets.UTF_8))
        }
    }

    @Test
    fun duplicateFileCreatesExactCopy() {
        val created = (standalone.createEmptyFile(relativePath = "main.py") as AppResult.Success).value
        created.writeText("x = 42")
        val dupRes = standalone.duplicate(standalone.rootDir, "main.py")
        assertTrue(dupRes is AppResult.Success)
        val dup = (dupRes as AppResult.Success).value
        assertEquals("main_copy1.py", dup.name)
        assertEquals("x = 42", dup.readText(Charsets.UTF_8))
    }

    @Test
    fun fileMoveToTrashAndRestoreWorksAndGuardsAutoSave() {
        val file = (standalone.createEmptyFile(relativePath = "todo.py") as AppResult.Success).value
        file.writeText("print('ok')")

        val trashed = trashManager.moveFileOrDirToTrash(file)
        assertTrue(trashed is AppResult.Success)
        val item = (trashed as AppResult.Success).value

        assertFalse(file.exists())
        assertTrue(AutoSaveGuard.isBlocked(file.absolutePath))
        assertEquals(TrashItemKind.FILE, item.kind)
        assertEquals(1, trashManager.listItems().size)

        val restored = trashManager.restoreItem(item.id)
        assertTrue(restored is AppResult.Success)
        assertTrue(file.exists())
        assertFalse(AutoSaveGuard.isBlocked(file.absolutePath))
        assertEquals("print('ok')", file.readText(Charsets.UTF_8))
        assertEquals(0, trashManager.listItems().size)
    }

    @Test
    fun projectMoveToTrashAndPermanentDeleteWork() {
        val projectDir = File(tempRoot, "projects/p1").apply { mkdirs() }
        File(projectDir, "main.py").writeText("a = 1")
        File(projectDir, "utils.py").writeText("b = 2")
        val record = ProjectRecord(
            id = "p1",
            name = "Demo",
            language = "Python",
            locationUri = projectDir.absolutePath,
            modifiedAtMillis = System.currentTimeMillis(),
            templateType = ProjectTemplateType.PYTHON
        )

        val trashed = trashManager.moveProjectToTrash(record)
        assertTrue(trashed is AppResult.Success)
        val item = (trashed as AppResult.Success).value
        assertEquals(TrashItemKind.PROJECT, item.kind)
        assertEquals(2, item.fileCount)
        assertFalse(projectDir.exists())
        assertTrue(AutoSaveGuard.isBlocked(File(projectDir, "main.py").absolutePath))

        val restoredRec = trashManager.restoreProjectRecord(item)
        assertEquals("p1", restoredRec.id)
        assertEquals("Demo", restoredRec.name)

        trashManager.deletePermanently(item.id)
        assertEquals(0, trashManager.listItems().size)
    }
}
""",
    }
