package com.koto.studio.filesystem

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
                val rel = file.canonicalFile.relativeTo(baseDir.canonicalFile).path.replace('\\', '/')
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
