package com.koto.studio.editor

import com.koto.studio.domain.model.CodeLanguage

object CommentToggler {
    fun toggleLines(text: String, startLine: Int, endLine: Int, language: CodeLanguage): String {
        val prefix = language.lineCommentPrefix ?: return text
        val lines = text.split('\n').toMutableList()
        val safeStart = (startLine - 1).coerceIn(0, lines.lastIndex)
        val safeEnd = (endLine - 1).coerceIn(safeStart, lines.lastIndex)
        val targetSlice = lines.subList(safeStart, safeEnd + 1)
        val shouldUncomment = targetSlice.filter { it.isNotBlank() }.all { it.trimStart().startsWith(prefix) }

        for (i in safeStart..safeEnd) {
            val line = lines[i]
            if (line.isBlank()) continue
            lines[i] = if (shouldUncomment) {
                val idx = line.indexOf(prefix)
                if (idx >= 0) {
                    val after = line.substring(idx + prefix.length).removePrefix(" ")
                    line.substring(0, idx) + after
                } else line
            } else {
                val indent = line.takeWhile { it == ' ' || it == '\t' }
                "$indent$prefix ${line.substring(indent.length)}"
            }
        }
        return lines.joinToString("\n")
    }
}
