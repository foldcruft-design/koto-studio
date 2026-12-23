package com.koto.studio.editor

object AutoEditEngine {
    private val AUTO_CLOSE_MAP = mapOf(
        '(' to ')',
        '{' to '}',
        '[' to ']',
        '"' to '"',
        '\'' to '\'',
        '`' to '`'
    )

    fun closingCharFor(typed: Char): Char? = AUTO_CLOSE_MAP[typed]

    fun computeNewLineIndent(currentLine: String, tabSize: Int, autoIndent: Boolean): String {
        if (!autoIndent) return ""
        val baseIndent = currentLine.takeWhile { it == ' ' || it == '\t' }
        val trimmed = currentLine.trimEnd()
        val opensBlock = trimmed.endsWith('{') || trimmed.endsWith(':') || trimmed.endsWith('(')
        return if (opensBlock) baseIndent + " ".repeat(tabSize) else baseIndent
    }
}
