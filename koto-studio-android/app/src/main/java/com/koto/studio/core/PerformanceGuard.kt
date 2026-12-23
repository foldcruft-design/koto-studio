package com.koto.studio.core

object PerformanceGuard {
    const val LARGE_FILE_BYTES_THRESHOLD = 512 * 1024L // 512 KB
    const val MAX_DIRECT_OPEN_BYTES = 10 * 1024 * 1024L // 10 MB
    const val MAX_OPEN_LARGE_TABS = 3
    const val SEARCH_MAX_FILE_BYTES = 1 * 1024 * 1024L

    fun isLargeFile(sizeBytes: Long): Boolean = sizeBytes >= LARGE_FILE_BYTES_THRESHOLD
    fun canOpenInEditor(sizeBytes: Long): Boolean = sizeBytes <= MAX_DIRECT_OPEN_BYTES
}
