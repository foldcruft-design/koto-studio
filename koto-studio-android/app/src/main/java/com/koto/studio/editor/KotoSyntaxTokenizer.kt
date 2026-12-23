package com.koto.studio.editor

import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.SyntaxSpan
import com.koto.studio.domain.model.SyntaxTokenType

/**
 * Pure Kotlin tokenizer used for syntax highlighting across all 19 languages.
 * Runs asynchronously on Dispatchers.Default and never blocks the UI thread.
 */
object KotoSyntaxTokenizer {
    private val KEYWORDS_MAP: Map<CodeLanguage, Set<String>> = mapOf(
        CodeLanguage.KOTLIN to setOf(
            "package", "import", "class", "interface", "object", "fun", "val", "var", "if", "else",
            "when", "for", "while", "do", "return", "break", "continue", "data", "sealed", "enum",
            "override", "private", "public", "protected", "internal", "suspend", "inline", "companion",
            "true", "false", "null", "try", "catch", "finally", "throw", "in", "is", "as", "by"
        ),
        CodeLanguage.JAVA to setOf(
            "package", "import", "class", "interface", "enum", "public", "private", "protected",
            "static", "final", "void", "return", "if", "else", "switch", "case", "for", "while",
            "new", "try", "catch", "finally", "throw", "extends", "implements", "true", "false", "null"
        ),
        CodeLanguage.PYTHON to setOf(
            "def", "class", "import", "from", "as", "if", "elif", "else", "for", "while", "return",
            "try", "except", "finally", "with", "yield", "lambda", "pass", "break", "continue",
            "True", "False", "None", "and", "or", "not", "in", "is", "async", "await"
        ),
        CodeLanguage.JAVASCRIPT to setOf(
            "const", "let", "var", "function", "return", "if", "else", "for", "while", "switch",
            "case", "break", "continue", "class", "extends", "import", "export", "from", "default",
            "async", "await", "try", "catch", "finally", "throw", "new", "true", "false", "null", "undefined"
        ),
        CodeLanguage.TYPESCRIPT to setOf(
            "const", "let", "var", "function", "return", "if", "else", "for", "while", "interface",
            "type", "enum", "class", "extends", "implements", "import", "export", "from", "default",
            "async", "await", "try", "catch", "finally", "throw", "new", "true", "false", "null", "readonly"
        ),
        CodeLanguage.RUST to setOf(
            "fn", "let", "mut", "struct", "enum", "impl", "trait", "pub", "use", "mod", "match",
            "if", "else", "for", "while", "loop", "return", "async", "await", "where", "true", "false"
        ),
        CodeLanguage.GO to setOf(
            "package", "import", "func", "type", "struct", "interface", "var", "const", "if", "else",
            "for", "range", "switch", "case", "return", "defer", "go", "chan", "select", "true", "false", "nil"
        ),
        CodeLanguage.C to setOf(
            "int", "char", "float", "double", "void", "struct", "typedef", "const", "static", "if",
            "else", "for", "while", "switch", "case", "return", "break", "continue", "sizeof", "NULL"
        ),
        CodeLanguage.CPP to setOf(
            "int", "char", "float", "double", "bool", "void", "auto", "class", "struct", "namespace",
            "using", "template", "typename", "const", "constexpr", "static", "virtual", "override",
            "if", "else", "for", "while", "return", "new", "delete", "nullptr", "true", "false"
        ),
        CodeLanguage.PHP to setOf(
            "php", "function", "class", "public", "private", "protected", "return", "if", "else",
            "foreach", "for", "while", "use", "namespace", "new", "echo", "true", "false", "null"
        ),
        CodeLanguage.SQL to setOf(
            "SELECT", "FROM", "WHERE", "INSERT", "INTO", "VALUES", "UPDATE", "SET", "DELETE",
            "CREATE", "TABLE", "PRIMARY", "KEY", "JOIN", "LEFT", "INNER", "ON", "ORDER", "BY",
            "GROUP", "LIMIT", "AS", "AND", "OR", "NOT", "NULL", "select", "from", "where"
        ),
        CodeLanguage.BASH to setOf(
            "if", "then", "elif", "else", "fi", "for", "in", "do", "done", "while", "case", "esac",
            "function", "export", "local", "echo", "exit", "return", "set", "cd", "mkdir", "chmod"
        ),
        CodeLanguage.GRADLE to setOf(
            "plugins", "android", "defaultConfig", "buildTypes", "dependencies", "implementation",
            "testImplementation", "repositories", "mavenCentral", "google", "id", "version", "apply"
        )
    )

    private val IDENT_REGEX = Regex("\\b[A-Za-z_][A-Za-z0-9_]*\\b")
    private val NUMBER_REGEX = Regex("\\b\\d+(?:\\.\\d+)?[fFLu]?\\b")
    private val STRING_REGEX = Regex("\"(?:\\\\.|[^\"\\\\])*\"|'(?:\\\\.|[^'\\\\])*'")
    private val LINE_COMMENT_REGEX = Regex("(//|#|--).*")
    private val ANNOTATION_REGEX = Regex("@[A-Za-z_][A-Za-z0-9_]*")

    fun tokenize(code: String, language: CodeLanguage): List<SyntaxSpan> {
        if (!language.supportsSyntaxHighlighting || code.isEmpty()) return emptyList()
        val spans = mutableListOf<SyntaxSpan>()
        val keywords = KEYWORDS_MAP[language].orEmpty()

        val lines = code.split('\n')
        var offset = 0
        for (line in lines) {
            val commentPrefix = language.lineCommentPrefix
            val commentMatch = if (commentPrefix != null) {
                val idx = line.indexOf(commentPrefix)
                if (idx >= 0) idx else -1
            } else -1

            val activeSegment = if (commentMatch >= 0) line.substring(0, commentMatch) else line
            if (commentMatch >= 0) {
                spans.add(SyntaxSpan(offset + commentMatch, offset + line.length, SyntaxTokenType.COMMENT))
            } else if (language == CodeLanguage.XML || language == CodeLanguage.HTML) {
                Regex("<!--.*?-->").findAll(line).forEach {
                    spans.add(SyntaxSpan(offset + it.range.first, offset + it.range.last + 1, SyntaxTokenType.COMMENT))
                }
            }

            STRING_REGEX.findAll(activeSegment).forEach {
                spans.add(SyntaxSpan(offset + it.range.first, offset + it.range.last + 1, SyntaxTokenType.STRING))
            }
            ANNOTATION_REGEX.findAll(activeSegment).forEach {
                spans.add(SyntaxSpan(offset + it.range.first, offset + it.range.last + 1, SyntaxTokenType.ANNOTATION))
            }
            NUMBER_REGEX.findAll(activeSegment).forEach {
                spans.add(SyntaxSpan(offset + it.range.first, offset + it.range.last + 1, SyntaxTokenType.NUMBER))
            }
            if (keywords.isNotEmpty()) {
                IDENT_REGEX.findAll(activeSegment).forEach { match ->
                    if (match.value in keywords) {
                        spans.add(SyntaxSpan(offset + match.range.first, offset + match.range.last + 1, SyntaxTokenType.KEYWORD))
                    } else if (match.value.first().isUpperCase() && match.value.length > 1) {
                        spans.add(SyntaxSpan(offset + match.range.first, offset + match.range.last + 1, SyntaxTokenType.TYPE))
                    }
                }
            }
            if (language == CodeLanguage.HTML || language == CodeLanguage.XML) {
                Regex("</?[A-Za-z][A-Za-z0-9:_-]*").findAll(activeSegment).forEach {
                    spans.add(SyntaxSpan(offset + it.range.first, offset + it.range.last + 1, SyntaxTokenType.TAG))
                }
            }
            if (language == CodeLanguage.MARKDOWN && line.trimStart().startsWith("#")) {
                spans.add(SyntaxSpan(offset, offset + line.length, SyntaxTokenType.KEYWORD))
            }
            offset += line.length + 1
        }
        return spans.sortedBy { it.start }
    }
}
