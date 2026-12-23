package com.koto.studio.domain.model

import kotlinx.serialization.Serializable

@Serializable
enum class AppThemeMode(val displayName: String, val description: String) {
    DARK("Koto Graphite", "Фирменная графитовая тема (#111318) со спокойным синим акцентом"),
    AMOLED("Koto AMOLED", "Глубокий чёрный (#000000) для OLED-экранов"),
    LIGHT("Koto Silver", "Светлая профессиональная тема для яркого освещения"),
    NORD("Nord", "Холодные спокойные арктические оттенки")
}

@Serializable
enum class SyntaxColorScheme(val displayName: String) {
    KOTO_GRAPHITE("Koto Graphite"),
    NORD_SILVER("Nord"),
    MINIMAL_MONO("Koto Silver")
}

@Serializable
enum class EditorFontFamily(val displayName: String) {
    JETBRAINS_MONO("JetBrains Mono (fallback: system mono)"),
    SOURCE_CODE_PRO("Source Code Pro (fallback: system mono)"),
    SYSTEM_MONO("Системный моноширинный")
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
    val restoreTabsOnLaunch: Boolean = true,
    val showIndentGuides: Boolean = true,
    val showKeyboardToolbar: Boolean = true,
    val keyboardSymbolsOrder: String = DEFAULT_KEYBOARD_SYMBOLS,
    val terminalFontSizeSp: Int = 12,
    val terminalAutoOpenOnRun: Boolean = true,
    val autoCollapseConsoleOnIme: Boolean = true,
    val autoCloseDrawerOnSelect: Boolean = true,
    val saveBeforeRun: Boolean = true,
    val highRefreshRateMode: Boolean = true,
    val largeFileThresholdKb: Int = 512
) {
    companion object {
        const val DEFAULT_KEYBOARD_SYMBOLS = "Tab,←,→,(,),{,},[,],:,;,\",',_,=,/,-,+"
    }
}
