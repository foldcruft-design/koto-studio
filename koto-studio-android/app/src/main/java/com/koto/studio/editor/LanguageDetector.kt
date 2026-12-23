package com.koto.studio.editor

import com.koto.studio.domain.model.CodeLanguage

object LanguageDetector {
    fun detectFromFileName(fileName: String): CodeLanguage {
        val lower = fileName.trim().lowercase()
        if (lower == "dockerfile" || lower.endsWith(".dockerfile") || lower.startsWith("dockerfile.")) return CodeLanguage.DOCKERFILE
        if (lower == "makefile") return CodeLanguage.BASH
        if (lower.endsWith(".gradle.kts")) return CodeLanguage.KOTLIN
        val dotIndex = lower.lastIndexOf('.')
        if (dotIndex < 0 || dotIndex == lower.lastIndex) return CodeLanguage.PLAIN_TEXT
        val ext = lower.substring(dotIndex + 1)
        return CodeLanguage.entries.firstOrNull { ext in it.extensions } ?: CodeLanguage.PLAIN_TEXT
    }
}
