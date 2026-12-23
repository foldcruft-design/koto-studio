package com.koto.studio.editor

import com.koto.studio.domain.model.FindOptions
import com.koto.studio.domain.model.TextMatchRange

object FindReplaceEngine {
    fun findAll(text: String, options: FindOptions): List<TextMatchRange> {
        if (options.query.isEmpty()) return emptyList()
        val regex = buildRegex(options) ?: return emptyList()
        return regex.findAll(text).map { match ->
            val line = text.substring(0, match.range.first).count { it == '\n' } + 1
            TextMatchRange(start = match.range.first, end = match.range.last + 1, line = line)
        }.toList()
    }

    fun replaceAll(text: String, options: FindOptions): Pair<String, Int> {
        if (options.query.isEmpty()) return text to 0
        val regex = buildRegex(options) ?: return text to 0
        var count = 0
        val updated = regex.replace(text) {
            count++
            if (options.useRegex) options.replacement else Regex.escapeReplacement(options.replacement)
        }
        return updated to count
    }

    private fun buildRegex(options: FindOptions): Regex? = runCatching {
        val pattern = when {
            options.useRegex -> options.query
            options.wholeWord -> "\\b${Regex.escape(options.query)}\\b"
            else -> Regex.escape(options.query)
        }
        val regexOpts = if (options.caseSensitive) emptySet() else setOf(RegexOption.IGNORE_CASE)
        Regex(pattern, regexOpts)
    }.getOrNull()
}
