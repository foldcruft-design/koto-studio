package com.koto.studio.filesystem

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
        path.replace('\\', '/').trimEnd('/')
}
