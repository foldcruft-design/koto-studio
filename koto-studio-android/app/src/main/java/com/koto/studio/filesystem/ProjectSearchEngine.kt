package com.koto.studio.filesystem

import com.koto.studio.core.PerformanceGuard
import java.io.File

data class ContentSearchHit(
    val relativePath: String,
    val fileName: String,
    val line: Int,
    val snippet: String
)

object ProjectSearchEngine {
    fun searchByName(rootDir: File, query: String): List<String> {
        val needle = query.trim().lowercase()
        if (needle.isEmpty() || !rootDir.exists()) return emptyList()
        val base = rootDir.canonicalFile
        return base.walkTopDown()
            .filter { it.isFile && it.name.lowercase().contains(needle) }
            .map { it.canonicalFile.relativeTo(base).path.replace('\\', '/') }
            .take(200)
            .toList()
    }

    fun searchInContent(rootDir: File, query: String): List<ContentSearchHit> {
        val needle = query.trim()
        if (needle.isEmpty() || !rootDir.exists()) return emptyList()
        val base = rootDir.canonicalFile
        val results = mutableListOf<ContentSearchHit>()
        base.walkTopDown()
            .filter { it.isFile && it.length() <= PerformanceGuard.SEARCH_MAX_FILE_BYTES }
            .forEach { file ->
                if (results.size >= 300) return@forEach
                val rel = file.canonicalFile.relativeTo(base).path.replace('\\', '/')
                runCatching {
                    file.readLines().forEachIndexed { index, line ->
                        if (results.size < 300 && line.contains(needle, ignoreCase = true)) {
                            results.add(ContentSearchHit(rel, file.name, index + 1, line.trim().take(120)))
                        }
                    }
                }
            }
        return results
    }
}
