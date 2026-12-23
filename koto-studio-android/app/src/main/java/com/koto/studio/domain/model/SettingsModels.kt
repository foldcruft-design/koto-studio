package com.koto.studio.domain.model

import kotlinx.serialization.Serializable

@Serializable
enum class AppThemeMode(val displayName: String, val description: String) {
    DARK("Koto Graphite", "Фирменная графитовая тема (#111318) со спокойным акцентом"),
    AMOLED("Koto AMOLED", "Глубокий чёрный (#000000) для OLED-экранов"),
    LIGHT("Koto Silver", "Светлая профессиональная тема для яркого освещения"),
    NORD("Nord", "Холодные спокойные арктические оттенки"),
    SYSTEM("Системная", "Автоматически повторяет светлую или тёмную тему Android")
}

@Serializable
enum class AccentColorOption(val displayName: String, val hex: String, val lightHex: String) {
    BLUE("Синий", "#79B8FF", "#0969DA"),
    TEAL("Бирюзовый", "#56D4DD", "#0E7490"),
    GREEN("Зелёный", "#3FB950", "#1A7F37"),
    AMBER("Янтарный", "#E3B341", "#9A6700"),
    SILVER("Серебряный", "#B1BAC4", "#4B5563")
}

@Serializable
enum class UiDensityOption(val displayName: String, val scale: Float) {
    COMPACT("Компактный", 0.92f),
    STANDARD("Стандартный", 1.0f),
    LARGE("Крупный", 1.08f)
}

@Serializable
enum class TerminalColorScheme(val displayName: String) {
    GRAPHITE("Графитовая"),
    HIGH_CONTRAST("Контрастная"),
    LIGHT("Светлая")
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
    val accentColor: AccentColorOption = AccentColorOption.BLUE,
    val uiDensity: UiDensityOption = UiDensityOption.STANDARD,
    val animationsEnabled: Boolean = true,
    val fontSizeSp: Int = 14,
    val fontFamily: EditorFontFamily = EditorFontFamily.JETBRAINS_MONO,
    val colorScheme: SyntaxColorScheme = SyntaxColorScheme.KOTO_GRAPHITE,
    val pinchZoomEnabled: Boolean = true,
    val tabSize: Int = 4,
    val autoIndent: Boolean = true,
    val autoSave: Boolean = true,
    val autoSaveIntervalSec: Int = 5,
    val wordWrap: Boolean = false,
    val showLineNumbers: Boolean = true,
    val syntaxHighlightingEnabled: Boolean = true,
    val highlightCurrentLine: Boolean = true,
    val autocompleteEnabled: Boolean = true,
    val autoClosePairs: Boolean = true,
    val restoreTabsOnLaunch: Boolean = true,
    val showIndentGuides: Boolean = true,
    val showKeyboardToolbar: Boolean = false,
    val pinKeyboardToolbar: Boolean = false,
    val keyboardSymbolsOrder: String = DEFAULT_KEYBOARD_SYMBOLS,
    val terminalFontSizeSp: Int = 12,
    val terminalColorScheme: TerminalColorScheme = TerminalColorScheme.GRAPHITE,
    val terminalAutoScroll: Boolean = true,
    val terminalClearBeforeRun: Boolean = false,
    val terminalKeepHistory: Boolean = true,
    val terminalAutoOpenOnRun: Boolean = true,
    val autoCollapseConsoleOnIme: Boolean = true,
    val autoCloseDrawerOnSelect: Boolean = true,
    val saveBeforeRun: Boolean = true,
    val defaultRunArgs: String = "",
    val defaultWorkingDir: String = "",
    val highRefreshRateMode: Boolean = true,
    val largeFileThresholdKb: Int = 512,
    val glassOpacity: Float = 0.78f,
    val glassBlurDp: Float = 18f,
    val glassRefractionIntensity: Float = 0.65f,
    val reducedGlassEffects: Boolean = false,
    val showHiddenFiles: Boolean = false,
    val gitAuthorName: String = "Koto Developer",
    val gitAuthorEmail: String = "",
    val lastOpenedProjectId: String = "",
    val lastOpenedFilePath: String = "",
    val autoOpenLastProject: Boolean = false,
    val confirmDeleteToTrash: Boolean = true
) {
    companion object {
        const val DEFAULT_KEYBOARD_SYMBOLS = "Tab,Undo,Redo,←,→,⌫,(,),{,},[,],:,\",',_,#"
    }
}
