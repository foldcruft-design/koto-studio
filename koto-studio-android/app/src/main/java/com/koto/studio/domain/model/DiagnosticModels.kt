package com.koto.studio.domain.model

enum class DiagnosticSeverity {
    ERROR,
    WARNING,
    INFO
}

data class DiagnosticItem(
    val id: String,
    val fileName: String,
    val relativePath: String,
    val line: Int,
    val column: Int,
    val severity: DiagnosticSeverity,
    val message: String,
    val source: String
)

data class JsConsoleMessage(
    val level: String,
    val message: String,
    val line: Int,
    val sourceId: String,
    val timestampMillis: Long = System.currentTimeMillis()
)
