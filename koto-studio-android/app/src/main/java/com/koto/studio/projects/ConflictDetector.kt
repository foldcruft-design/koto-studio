package com.koto.studio.projects

enum class FileConflictState {
    NO_CONFLICT,
    EXTERNAL_MODIFIED,
    DELETED_EXTERNALLY
}

object ConflictDetector {
    fun evaluate(knownLastModifiedMillis: Long, currentDiskModifiedMillis: Long?, fileExists: Boolean): FileConflictState {
        if (!fileExists) return FileConflictState.DELETED_EXTERNALLY
        if (currentDiskModifiedMillis == null || knownLastModifiedMillis <= 0L) return FileConflictState.NO_CONFLICT
        return if (currentDiskModifiedMillis > knownLastModifiedMillis) {
            FileConflictState.EXTERNAL_MODIFIED
        } else {
            FileConflictState.NO_CONFLICT
        }
    }
}
