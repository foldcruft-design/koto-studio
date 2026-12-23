package com.koto.studio.core

import java.io.File

/**
 * Guards all filesystem and archive extraction operations against path traversal
 * (including Zip Slip attacks using '../', absolute paths, or null bytes).
 */
object FileSafetyUtils {
    private val INVALID_NAME_CHARS = charArrayOf('/', '\\', '\u0000', ':', '*', '?', '"', '<', '>', '|')

    fun isValidFileName(name: String): Boolean {
        val trimmed = name.trim()
        if (trimmed.isEmpty() || trimmed == "." || trimmed == "..") return false
        return INVALID_NAME_CHARS.none { trimmed.contains(it) }
    }

    fun normalizeRelativePath(rawPath: String): String {
        val cleaned = rawPath.replace('\\', '/').trim()
        require(!cleaned.contains('\u0000')) { "Path contains null byte" }
        require(!cleaned.startsWith("/")) { "Absolute paths are not allowed: $rawPath" }
        val parts = cleaned.split('/').filter { it.isNotEmpty() && it != "." }
        require(parts.none { it == ".." }) { "Path traversal is not allowed: $rawPath" }
        return parts.joinToString("/")
    }

    fun resolveSafeChild(baseDir: File, relativeEntryPath: String): File {
        val normalized = normalizeRelativePath(relativeEntryPath)
        val canonicalBase = baseDir.canonicalFile
        val target = File(canonicalBase, normalized).canonicalFile
        val basePrefix = if (canonicalBase.path.endsWith(File.separator)) {
            canonicalBase.path
        } else {
            canonicalBase.path + File.separator
        }
        require(target == canonicalBase || target.path.startsWith(basePrefix)) {
            "Resolved path escapes target directory: $relativeEntryPath"
        }
        return target
    }
}
