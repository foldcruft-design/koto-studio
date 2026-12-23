package com.koto.studio.domain.model

import kotlinx.serialization.Serializable

@Serializable
enum class AppThemeMode(val displayName: String) {
    DARK("Тёмная (Графит)"),
    LIGHT("Светлая"),
    AMOLED("AMOLED (Чёрная)")
}

@Serializable
enum class SyntaxColorScheme(val displayName: String) {
    KOTO_GRAPHITE("Koto Graphite"),
    NORD_SILVER("Nord Silver"),
    MINIMAL_MONO("Minimal Mono")
}

@Serializable
enum class EditorFontFamily(val displayName: String) {
    JETBRAINS_MONO("JetBrains Mono"),
    SOURCE_CODE_PRO("Source Code Pro"),
    SYSTEM_MONO("Системный моно")
}

@Serializable
data class StudioSettings(
    val themeMode: AppThemeMode = AppThemeMode.DARK,
    val fontSizeSp: Int = 14,
    val fontFamily: EditorFontFamily = EditorFontFamily.JETBRAINS_MONO,
    val colorScheme: SyntaxColorScheme = SyntaxColorScheme.KOTO_GRAPHITE,
    val tabSize: Int = 4,
    val autoIndent: Boolean = true,
    val autoSave: Boolean = true,
    val wordWrap: Boolean = false,
    val showLineNumbers: Boolean = true,
    val highlightCurrentLine: Boolean = true,
    val autoClosePairs: Boolean = true,
    val restoreTabsOnLaunch: Boolean = true
)
