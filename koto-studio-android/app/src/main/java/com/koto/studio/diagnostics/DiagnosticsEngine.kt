package com.koto.studio.diagnostics

import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.DiagnosticItem
import com.koto.studio.domain.model.DiagnosticSeverity
import kotlinx.serialization.json.Json

/**
 * Performs genuine lightweight static checks without fabricating fake errors.
 * Checks JSON syntax, balanced brackets/quotes, XML/HTML tag nesting, and YAML indentation.
 */
object DiagnosticsEngine {
    private val jsonParser = Json { isLenient = false }

    fun analyze(
        relativePath: String,
        fileName: String,
        language: CodeLanguage,
        content: String
    ): List<DiagnosticItem> {
        val items = mutableListOf<DiagnosticItem>()
        when (language) {
            CodeLanguage.JSON -> items.addAll(checkJson(relativePath, fileName, content))
            CodeLanguage.XML, CodeLanguage.HTML -> items.addAll(checkMarkupBalance(relativePath, fileName, content))
            CodeLanguage.YAML -> items.addAll(checkYamlIndent(relativePath, fileName, content))
            CodeLanguage.PLAIN_TEXT, CodeLanguage.MARKDOWN -> Unit
            else -> items.addAll(checkBalancedBrackets(relativePath, fileName, content))
        }
        return items
    }

    private fun checkJson(path: String, fileName: String, content: String): List<DiagnosticItem> {
        if (content.isBlank()) return emptyList()
        return try {
            jsonParser.parseToJsonElement(content)
            emptyList()
        } catch (ex: Exception) {
            val message = ex.message ?: "Некорректный JSON"
            val lineMatch = Regex("line (\\d+)").find(message)
            val line = lineMatch?.groupValues?.get(1)?.toIntOrNull() ?: 1
            listOf(
                DiagnosticItem(
                    id = "$path:$line:json",
                    fileName = fileName,
                    relativePath = path,
                    line = line,
                    column = 1,
                    severity = DiagnosticSeverity.ERROR,
                    message = message.take(180),
                    source = "JSON Validator"
                )
            )
        }
    }

    private fun checkBalancedBrackets(path: String, fileName: String, content: String): List<DiagnosticItem> {
        val stack = ArrayDeque<Pair<Char, Int>>()
        val pairs = mapOf('(' to ')', '{' to '}', '[' to ']')
        val reverse = pairs.entries.associate { (k, v) -> v to k }
        val issues = mutableListOf<DiagnosticItem>()
        val lines = content.split('\n')
        var inString: Char? = null

        lines.forEachIndexed { idx, line ->
            val lineNum = idx + 1
            var i = 0
            while (i < line.length) {
                val c = line[i]
                if (inString == null && i + 1 < line.length && c == '/' && line[i + 1] == '/') break
                if (c == '"' || c == '\'') {
                    if (inString == null) inString = c
                    else if (inString == c && (i == 0 || line[i - 1] != '\\')) inString = null
                } else if (inString == null) {
                    if (c in pairs) stack.addLast(c to lineNum)
                    else if (c in reverse) {
                        val expected = reverse.getValue(c)
                        val popped = stack.removeLastOrNull()
                        if (popped == null || popped.first != expected) {
                            issues.add(
                                DiagnosticItem(
                                    id = "$path:$lineNum:bracket:$i",
                                    fileName = fileName,
                                    relativePath = path,
                                    line = lineNum,
                                    column = i + 1,
                                    severity = DiagnosticSeverity.ERROR,
                                    message = "Неожиданная закрывающая скобка '$c'",
                                    source = "Bracket Analyzer"
                                )
                            )
                        }
                    }
                }
                i++
            }
        }
        stack.forEach { (open, lineNum) ->
            issues.add(
                DiagnosticItem(
                    id = "$path:$lineNum:unclosed:$open",
                    fileName = fileName,
                    relativePath = path,
                    line = lineNum,
                    column = 1,
                    severity = DiagnosticSeverity.ERROR,
                    message = "Незакрытая скобка '$open'",
                    source = "Bracket Analyzer"
                )
            )
        }
        return issues
    }

    private fun checkMarkupBalance(path: String, fileName: String, content: String): List<DiagnosticItem> {
        val voidTags = setOf("meta", "link", "br", "hr", "img", "input", "source", "area", "base", "col", "embed", "wbr")
        val stack = ArrayDeque<Pair<String, Int>>()
        val issues = mutableListOf<DiagnosticItem>()
        val tagRegex = Regex("<(/?)([a-zA-Z][a-zA-Z0-9:-]*)(?:\\s[^>]*)?(/?)>")
        tagRegex.findAll(content).forEach { match ->
            val isClose = match.groupValues[1] == "/"
            val tag = match.groupValues[2].lowercase()
            val isSelfClose = match.groupValues[3] == "/" || tag in voidTags
            val lineNum = content.substring(0, match.range.first).count { it == '\n' } + 1
            if (isSelfClose) return@forEach
            if (!isClose) {
                stack.addLast(tag to lineNum)
            } else {
                val top = stack.removeLastOrNull()
                if (top == null || top.first != tag) {
                    issues.add(
                        DiagnosticItem(
                            id = "$path:$lineNum:tag:$tag",
                            fileName = fileName,
                            relativePath = path,
                            line = lineNum,
                            column = 1,
                            severity = DiagnosticSeverity.WARNING,
                            message = "Несоответствие закрывающего тега </$tag>",
                            source = "Markup Checker"
                        )
                    )
                }
            }
        }
        stack.forEach { (tag, lineNum) ->
            issues.add(
                DiagnosticItem(
                    id = "$path:$lineNum:unclosedtag:$tag",
                    fileName = fileName,
                    relativePath = path,
                    line = lineNum,
                    column = 1,
                    severity = DiagnosticSeverity.WARNING,
                    message = "Незакрытый тег <$tag>",
                    source = "Markup Checker"
                )
            )
        }
        return issues
    }

    private fun checkYamlIndent(path: String, fileName: String, content: String): List<DiagnosticItem> {
        val issues = mutableListOf<DiagnosticItem>()
        content.split('\n').forEachIndexed { idx, line ->
            if (line.startsWith('\t')) {
                issues.add(
                    DiagnosticItem(
                        id = "$path:${idx + 1}:yamltab",
                        fileName = fileName,
                        relativePath = path,
                        line = idx + 1,
                        column = 1,
                        severity = DiagnosticSeverity.ERROR,
                        message = "YAML не допускает табуляцию в отступах — используйте пробелы",
                        source = "YAML Checker"
                    )
                )
            }
        }
        return issues
    }
}
