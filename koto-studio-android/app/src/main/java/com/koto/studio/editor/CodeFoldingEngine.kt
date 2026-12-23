package com.koto.studio.editor

import com.koto.studio.domain.model.FoldRegion

object CodeFoldingEngine {
    fun detectBraceRegions(text: String): List<FoldRegion> {
        val lines = text.split('\n')
        val stack = ArrayDeque<Pair<Int, String>>()
        val regions = mutableListOf<FoldRegion>()
        lines.forEachIndexed { index, raw ->
            val lineNumber = index + 1
            val trimmed = raw.trim()
            if (trimmed.contains('{') && !trimmed.contains('}')) {
                stack.addLast(lineNumber to trimmed.take(40))
            } else if (trimmed.contains('}') && !trimmed.contains('{')) {
                val open = stack.removeLastOrNull()
                if (open != null && lineNumber > open.first + 1) {
                    regions.add(FoldRegion(open.first, lineNumber, open.second))
                }
            }
        }
        return regions.sortedBy { it.startLine }
    }
}
