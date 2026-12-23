package com.koto.studio.domain.model

enum class CodeLanguage(
    val displayName: String,
    val extensions: Set<String>,
    val lineCommentPrefix: String?,
    val blockCommentPair: Pair<String, String>?,
    val supportsSyntaxHighlighting: Boolean = true,
    val supportsLocalCompilation: Boolean = false
) {
    KOTLIN("Kotlin", setOf("kt", "kts"), "//", "/*" to "*/"),
    JAVA("Java", setOf("java"), "//", "/*" to "*/"),
    PYTHON("Python", setOf("py", "pyw"), "#", null),
    JAVASCRIPT("JavaScript", setOf("js", "mjs", "cjs", "jsx"), "//", "/*" to "*/"),
    TYPESCRIPT("TypeScript", setOf("ts", "mts", "cts", "tsx"), "//", "/*" to "*/"),
    HTML("HTML", setOf("html", "htm"), null, "<!--" to "-->"),
    CSS("CSS", setOf("css", "scss"), null, "/*" to "*/"),
    C("C", setOf("c", "h"), "//", "/*" to "*/"),
    CPP("C++", setOf("cpp", "cc", "cxx", "hpp", "hh", "hxx"), "//", "/*" to "*/"),
    RUST("Rust", setOf("rs"), "//", "/*" to "*/"),
    GO("Go", setOf("go"), "//", "/*" to "*/"),
    PHP("PHP", setOf("php"), "//", "/*" to "*/"),
    SQL("SQL", setOf("sql"), "--", "/*" to "*/"),
    JSON("JSON", setOf("json"), null, null),
    XML("XML", setOf("xml", "svg"), null, "<!--" to "-->"),
    YAML("YAML", setOf("yml", "yaml"), "#", null),
    MARKDOWN("Markdown", setOf("md", "markdown"), null, "<!--" to "-->"),
    GRADLE("Gradle", setOf("gradle"), "//", "/*" to "*/"),
    BASH("Bash", setOf("sh", "bash", "zsh"), "#", null),
    LUA("Lua", setOf("lua"), "--", "--[[" to "]]"),
    DOCKERFILE("Dockerfile", setOf("dockerfile"), "#", null),
    PLAIN_TEXT("Text", setOf("txt", "log"), null, null, supportsSyntaxHighlighting = false)
}
