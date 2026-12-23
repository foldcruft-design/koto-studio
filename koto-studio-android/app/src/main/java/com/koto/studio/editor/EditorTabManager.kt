package com.koto.studio.editor

import com.koto.studio.core.PerformanceGuard
import com.koto.studio.domain.model.EditorTab

class EditorTabManager(private val maxLargeTabs: Int = PerformanceGuard.MAX_OPEN_LARGE_TABS) {
    fun addOrActivate(tabs: List<EditorTab>, incoming: EditorTab): List<EditorTab> {
        val existingIndex = tabs.indexOfFirst { it.id == incoming.id }
        if (existingIndex >= 0) return tabs
        val updated = tabs.toMutableList()
        if (incoming.isLargeFile) {
            val largeCount = updated.count { it.isLargeFile }
            if (largeCount >= maxLargeTabs) {
                val evictIndex = updated.indexOfFirst { it.isLargeFile && !it.isDirty }
                if (evictIndex >= 0) updated.removeAt(evictIndex)
            }
        }
        updated.add(incoming)
        return updated
    }
}
