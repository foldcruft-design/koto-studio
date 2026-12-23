package com.koto.studio.filesystem

import android.content.Context
import android.content.Intent
import android.net.Uri
import androidx.documentfile.provider.DocumentFile
import com.koto.studio.core.AppResult
import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.core.runAppCatching
import com.koto.studio.domain.model.FileNode
import java.io.File

/**
 * Manages project folder trees using Storage Access Framework (SAF) and internal app dirs.
 * Properly handles revoked permissions, missing files, and unsupported provider operations.
 */
class SafFileTreeManager(private val context: Context) {

    fun persistTreePermission(treeUri: Uri): AppResult<Unit> = runAppCatching {
        val flags = Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_WRITE_URI_PERMISSION
        context.contentResolver.takePersistableUriPermission(treeUri, flags)
    }

    fun hasPersistedPermission(treeUri: Uri): Boolean =
        context.contentResolver.persistedUriPermissions.any {
            it.uri == treeUri && it.isReadPermission
        }

    fun listLocalDirectoryLazy(dir: File, rootDir: File = dir): AppResult<List<FileNode>> = runAppCatching {
        require(dir.exists() && dir.isDirectory) { "Директория недоступна: ${dir.name}" }
        val entries = dir.listFiles().orEmpty()
        entries.map { file ->
            val rel = file.canonicalFile.relativeTo(rootDir.canonicalFile).path.replace('\\', '/')
            FileNode(
                id = rel,
                name = file.name,
                relativePath = rel,
                isDirectory = file.isDirectory,
                sizeBytes = if (file.isFile) file.length() else 0L,
                lastModifiedMillis = file.lastModified()
            )
        }
    }

    fun listSafChildrenLazy(treeUri: Uri, parentPath: String = ""): AppResult<List<FileNode>> = runAppCatching {
        require(hasPersistedPermission(treeUri)) { "Доступ к папке был отозван системой" }
        val root = DocumentFile.fromTreeUri(context, treeUri)
            ?: error("Не удалось открыть выбранную папку")
        root.listFiles().mapNotNull { doc ->
            val name = doc.name ?: return@mapNotNull null
            val rel = if (parentPath.isEmpty()) name else "$parentPath/$name"
            FileNode(
                id = doc.uri.toString(),
                name = name,
                relativePath = rel,
                isDirectory = doc.isDirectory,
                sizeBytes = doc.length(),
                lastModifiedMillis = doc.lastModified()
            )
        }
    }

    fun createLocalFile(rootDir: File, relativePath: String, content: String = ""): AppResult<File> =
        runAppCatching {
            val target = FileSafetyUtils.resolveSafeChild(rootDir, relativePath)
            target.parentFile?.mkdirs()
            target.writeText(content)
            target
        }

    fun deleteLocalRecursively(rootDir: File, relativePath: String): AppResult<Unit> =
        runAppCatching {
            val target = FileSafetyUtils.resolveSafeChild(rootDir, relativePath)
            require(target != rootDir.canonicalFile) { "Нельзя удалить корневую папку проекта" }
            target.deleteRecursively()
        }
}
