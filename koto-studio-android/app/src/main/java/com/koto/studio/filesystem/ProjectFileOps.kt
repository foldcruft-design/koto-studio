package com.koto.studio.filesystem

import com.koto.studio.core.AppResult
import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.core.runAppCatching
import java.io.File

/**
 * Full real local filesystem operations with path-traversal protection.
 */
object ProjectFileOps {
    fun createDirectory(projectDir: File, relativePath: String): AppResult<File> = runAppCatching {
        val target = FileSafetyUtils.resolveSafeChild(projectDir, relativePath)
        require(target.mkdirs() || target.isDirectory) { "Не удалось создать папку: $relativePath" }
        target
    }

    fun rename(projectDir: File, oldRelPath: String, newName: String): AppResult<File> = runAppCatching {
        require(FileSafetyUtils.isValidFileName(newName)) { "Недопустимое имя: $newName" }
        val source = FileSafetyUtils.resolveSafeChild(projectDir, oldRelPath)
        require(source.exists()) { "Файл не найден: $oldRelPath" }
        val parent = source.parentFile ?: projectDir
        val target = File(parent, newName.trim())
        require(!target.exists()) { "Уже существует: $newName" }
        require(source.renameTo(target)) { "Не удалось переименовать" }
        target
    }

    fun copy(projectDir: File, sourceRelPath: String, targetRelPath: String): AppResult<File> = runAppCatching {
        val src = FileSafetyUtils.resolveSafeChild(projectDir, sourceRelPath)
        val dst = FileSafetyUtils.resolveSafeChild(projectDir, targetRelPath)
        require(src.exists()) { "Источник не найден: $sourceRelPath" }
        dst.parentFile?.mkdirs()
        if (src.isDirectory) src.copyRecursively(dst, overwrite = false)
        else src.copyTo(dst, overwrite = false)
        dst
    }

    fun move(projectDir: File, sourceRelPath: String, targetDirRelPath: String): AppResult<File> = runAppCatching {
        val src = FileSafetyUtils.resolveSafeChild(projectDir, sourceRelPath)
        val dstDir = FileSafetyUtils.resolveSafeChild(projectDir, targetDirRelPath)
        require(src.exists()) { "Источник не найден: $sourceRelPath" }
        dstDir.mkdirs()
        val dst = File(dstDir, src.name)
        require(!dst.exists()) { "В папке назначения уже есть ${src.name}" }
        if (!src.renameTo(dst)) {
            if (src.isDirectory) src.copyRecursively(dst, overwrite = false)
            else src.copyTo(dst, overwrite = false)
            src.deleteRecursively()
        }
        dst
    }
}
