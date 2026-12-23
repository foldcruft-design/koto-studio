package com.koto.studio.domain.model

data class EditorTab(
    val id: String,
    val projectId: String,
    val relativePath: String,
    val fileName: String,
    val language: CodeLanguage,
    val content: String,
    val savedContent: String,
    val cursorLine: Int = 1,
    val cursorColumn: Int = 1,
    val scrollOffsetY: Int = 0,
    val isLargeFile: Boolean = false,
    val lastDiskModifiedMillis: Long = 0L,
    val hasExternalConflict: Boolean = false
) {
    val isDirty: Boolean get() = content != savedContent
}

data class FindOptions(
    val query: String,
    val replacement: String = "",
    val caseSensitive: Boolean = false,
    val wholeWord: Boolean = false,
    val useRegex: Boolean = false
)

data class TextMatchRange(
    val start: Int,
    val end: Int,
    val line: Int
)

data class FoldRegion(
    val startLine: Int,
    val endLine: Int,
    val label: String
)

data class SyntaxSpan(
    val start: Int,
    val end: Int,
    val tokenType: SyntaxTokenType
)

enum class SyntaxTokenType {
    KEYWORD,
    TYPE,
    STRING,
    NUMBER,
    COMMENT,
    FUNCTION,
    ANNOTATION,
    OPERATOR,
    TAG,
    ATTRIBUTE,
    PUNCTUATION
}
