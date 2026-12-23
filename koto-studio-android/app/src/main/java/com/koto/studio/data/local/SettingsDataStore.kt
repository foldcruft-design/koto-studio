package com.koto.studio.data.local

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.floatPreferencesKey
import androidx.datastore.preferences.core.intPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import com.koto.studio.domain.model.AccentColorOption
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.EditorFontFamily
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.domain.model.SyntaxColorScheme
import com.koto.studio.domain.model.TerminalColorScheme
import com.koto.studio.domain.model.UiDensityOption
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map

private val Context.kotoSettingsDataStore: DataStore<Preferences> by preferencesDataStore(
    name = "koto_studio_settings"
)

class SettingsDataStore(private val context: Context) {
    private object Keys {
        val THEME = stringPreferencesKey("theme_mode")
        val ACCENT = stringPreferencesKey("accent_color")
        val UI_DENSITY = stringPreferencesKey("ui_density")
        val ANIMATIONS = booleanPreferencesKey("animations_enabled")
        val FONT_SIZE = intPreferencesKey("font_size_sp")
        val FONT_FAMILY = stringPreferencesKey("font_family")
        val COLOR_SCHEME = stringPreferencesKey("color_scheme")
        val PINCH_ZOOM = booleanPreferencesKey("pinch_zoom_enabled")
        val TAB_SIZE = intPreferencesKey("tab_size")
        val AUTO_INDENT = booleanPreferencesKey("auto_indent")
        val AUTO_SAVE = booleanPreferencesKey("auto_save")
        val AUTO_SAVE_SEC = intPreferencesKey("auto_save_interval_sec")
        val WORD_WRAP = booleanPreferencesKey("word_wrap")
        val LINE_NUMBERS = booleanPreferencesKey("show_line_numbers")
        val SYNTAX_HL = booleanPreferencesKey("syntax_highlighting_enabled")
        val HIGHLIGHT_LINE = booleanPreferencesKey("highlight_current_line")
        val AUTOCOMPLETE = booleanPreferencesKey("autocomplete_enabled")
        val AUTO_CLOSE_PAIRS = booleanPreferencesKey("auto_close_pairs")
        val RESTORE_TABS = booleanPreferencesKey("restore_tabs")
        val INDENT_GUIDES = booleanPreferencesKey("show_indent_guides")
        val SHOW_KB_BAR = booleanPreferencesKey("show_keyboard_toolbar")
        val PIN_KB_BAR = booleanPreferencesKey("pin_keyboard_toolbar")
        val KB_SYMBOLS = stringPreferencesKey("keyboard_symbols_order")
        val TERM_FONT = intPreferencesKey("terminal_font_size_sp")
        val TERM_SCHEME = stringPreferencesKey("terminal_color_scheme")
        val TERM_AUTO_SCROLL = booleanPreferencesKey("terminal_auto_scroll")
        val TERM_CLEAR_ON_RUN = booleanPreferencesKey("terminal_clear_before_run")
        val TERM_KEEP_HISTORY = booleanPreferencesKey("terminal_keep_history")
        val TERM_AUTO_OPEN = booleanPreferencesKey("terminal_auto_open_on_run")
        val AUTO_COLLAPSE_IME = booleanPreferencesKey("auto_collapse_console_on_ime")
        val AUTO_CLOSE_DRAWER = booleanPreferencesKey("auto_close_drawer_on_select")
        val SAVE_BEFORE_RUN = booleanPreferencesKey("save_before_run")
        val DEFAULT_RUN_ARGS = stringPreferencesKey("default_run_args")
        val DEFAULT_WORK_DIR = stringPreferencesKey("default_working_dir")
        val HIGH_REFRESH = booleanPreferencesKey("high_refresh_rate_mode")
        val LARGE_THRESHOLD_KB = intPreferencesKey("large_file_threshold_kb")
        val GLASS_OPACITY = floatPreferencesKey("glass_opacity")
        val GLASS_BLUR = floatPreferencesKey("glass_blur_dp")
        val GLASS_REFRACTION = floatPreferencesKey("glass_refraction")
        val REDUCED_GLASS = booleanPreferencesKey("reduced_glass_effects")
        val SHOW_HIDDEN = booleanPreferencesKey("show_hidden_files")
        val GIT_AUTHOR_NAME = stringPreferencesKey("git_author_name")
        val GIT_AUTHOR_EMAIL = stringPreferencesKey("git_author_email")
        val LAST_PROJECT_ID = stringPreferencesKey("last_opened_project_id")
        val LAST_FILE_PATH = stringPreferencesKey("last_opened_file_path")
        val AUTO_OPEN_LAST = booleanPreferencesKey("auto_open_last_project")
        val CONFIRM_TRASH = booleanPreferencesKey("confirm_delete_to_trash")
    }

    val settingsFlow: Flow<StudioSettings> = context.kotoSettingsDataStore.data.map { prefs ->
        StudioSettings(
            themeMode = prefs[Keys.THEME]?.let { runCatching { AppThemeMode.valueOf(it) }.getOrNull() }
                ?: AppThemeMode.DARK,
            accentColor = prefs[Keys.ACCENT]?.let { runCatching { AccentColorOption.valueOf(it) }.getOrNull() }
                ?: AccentColorOption.BLUE,
            uiDensity = prefs[Keys.UI_DENSITY]?.let { runCatching { UiDensityOption.valueOf(it) }.getOrNull() }
                ?: UiDensityOption.STANDARD,
            animationsEnabled = prefs[Keys.ANIMATIONS] ?: true,
            fontSizeSp = (prefs[Keys.FONT_SIZE] ?: 14).coerceIn(10, 28),
            fontFamily = prefs[Keys.FONT_FAMILY]?.let { runCatching { EditorFontFamily.valueOf(it) }.getOrNull() }
                ?: EditorFontFamily.JETBRAINS_MONO,
            colorScheme = prefs[Keys.COLOR_SCHEME]?.let { runCatching { SyntaxColorScheme.valueOf(it) }.getOrNull() }
                ?: SyntaxColorScheme.KOTO_GRAPHITE,
            pinchZoomEnabled = prefs[Keys.PINCH_ZOOM] ?: true,
            tabSize = (prefs[Keys.TAB_SIZE] ?: 4).coerceIn(2, 8),
            autoIndent = prefs[Keys.AUTO_INDENT] ?: true,
            autoSave = prefs[Keys.AUTO_SAVE] ?: true,
            autoSaveIntervalSec = (prefs[Keys.AUTO_SAVE_SEC] ?: 5).coerceIn(1, 60),
            wordWrap = prefs[Keys.WORD_WRAP] ?: false,
            showLineNumbers = prefs[Keys.LINE_NUMBERS] ?: true,
            syntaxHighlightingEnabled = prefs[Keys.SYNTAX_HL] ?: true,
            highlightCurrentLine = prefs[Keys.HIGHLIGHT_LINE] ?: true,
            autocompleteEnabled = prefs[Keys.AUTOCOMPLETE] ?: true,
            autoClosePairs = prefs[Keys.AUTO_CLOSE_PAIRS] ?: true,
            restoreTabsOnLaunch = prefs[Keys.RESTORE_TABS] ?: true,
            showIndentGuides = prefs[Keys.INDENT_GUIDES] ?: true,
            showKeyboardToolbar = prefs[Keys.SHOW_KB_BAR] ?: false,
            pinKeyboardToolbar = prefs[Keys.PIN_KB_BAR] ?: false,
            keyboardSymbolsOrder = prefs[Keys.KB_SYMBOLS]?.takeIf { it.isNotBlank() }
                ?: StudioSettings.DEFAULT_KEYBOARD_SYMBOLS,
            terminalFontSizeSp = (prefs[Keys.TERM_FONT] ?: 12).coerceIn(9, 20),
            terminalColorScheme = prefs[Keys.TERM_SCHEME]?.let { runCatching { TerminalColorScheme.valueOf(it) }.getOrNull() }
                ?: TerminalColorScheme.GRAPHITE,
            terminalAutoScroll = prefs[Keys.TERM_AUTO_SCROLL] ?: true,
            terminalClearBeforeRun = prefs[Keys.TERM_CLEAR_ON_RUN] ?: false,
            terminalKeepHistory = prefs[Keys.TERM_KEEP_HISTORY] ?: true,
            terminalAutoOpenOnRun = prefs[Keys.TERM_AUTO_OPEN] ?: true,
            autoCollapseConsoleOnIme = prefs[Keys.AUTO_COLLAPSE_IME] ?: true,
            autoCloseDrawerOnSelect = prefs[Keys.AUTO_CLOSE_DRAWER] ?: true,
            saveBeforeRun = prefs[Keys.SAVE_BEFORE_RUN] ?: true,
            defaultRunArgs = prefs[Keys.DEFAULT_RUN_ARGS].orEmpty(),
            defaultWorkingDir = prefs[Keys.DEFAULT_WORK_DIR].orEmpty(),
            highRefreshRateMode = prefs[Keys.HIGH_REFRESH] ?: true,
            largeFileThresholdKb = (prefs[Keys.LARGE_THRESHOLD_KB] ?: 512).coerceIn(128, 4096),
            glassOpacity = (prefs[Keys.GLASS_OPACITY] ?: 0.78f).coerceIn(0.45f, 0.96f),
            glassBlurDp = (prefs[Keys.GLASS_BLUR] ?: 18f).coerceIn(0f, 30f),
            glassRefractionIntensity = (prefs[Keys.GLASS_REFRACTION] ?: 0.65f).coerceIn(0f, 1f),
            reducedGlassEffects = prefs[Keys.REDUCED_GLASS] ?: false,
            showHiddenFiles = prefs[Keys.SHOW_HIDDEN] ?: false,
            gitAuthorName = prefs[Keys.GIT_AUTHOR_NAME]?.takeIf { it.isNotBlank() } ?: "Koto Developer",
            gitAuthorEmail = prefs[Keys.GIT_AUTHOR_EMAIL].orEmpty(),
            lastOpenedProjectId = prefs[Keys.LAST_PROJECT_ID].orEmpty(),
            lastOpenedFilePath = prefs[Keys.LAST_FILE_PATH].orEmpty(),
            autoOpenLastProject = prefs[Keys.AUTO_OPEN_LAST] ?: false,
            confirmDeleteToTrash = prefs[Keys.CONFIRM_TRASH] ?: true
        )
    }

    suspend fun save(settings: StudioSettings) {
        context.kotoSettingsDataStore.edit { prefs ->
            prefs[Keys.THEME] = settings.themeMode.name
            prefs[Keys.ACCENT] = settings.accentColor.name
            prefs[Keys.UI_DENSITY] = settings.uiDensity.name
            prefs[Keys.ANIMATIONS] = settings.animationsEnabled
            prefs[Keys.FONT_SIZE] = settings.fontSizeSp.coerceIn(10, 28)
            prefs[Keys.FONT_FAMILY] = settings.fontFamily.name
            prefs[Keys.COLOR_SCHEME] = settings.colorScheme.name
            prefs[Keys.PINCH_ZOOM] = settings.pinchZoomEnabled
            prefs[Keys.TAB_SIZE] = settings.tabSize.coerceIn(2, 8)
            prefs[Keys.AUTO_INDENT] = settings.autoIndent
            prefs[Keys.AUTO_SAVE] = settings.autoSave
            prefs[Keys.AUTO_SAVE_SEC] = settings.autoSaveIntervalSec.coerceIn(1, 60)
            prefs[Keys.WORD_WRAP] = settings.wordWrap
            prefs[Keys.LINE_NUMBERS] = settings.showLineNumbers
            prefs[Keys.SYNTAX_HL] = settings.syntaxHighlightingEnabled
            prefs[Keys.HIGHLIGHT_LINE] = settings.highlightCurrentLine
            prefs[Keys.AUTOCOMPLETE] = settings.autocompleteEnabled
            prefs[Keys.AUTO_CLOSE_PAIRS] = settings.autoClosePairs
            prefs[Keys.RESTORE_TABS] = settings.restoreTabsOnLaunch
            prefs[Keys.INDENT_GUIDES] = settings.showIndentGuides
            prefs[Keys.SHOW_KB_BAR] = settings.showKeyboardToolbar
            prefs[Keys.PIN_KB_BAR] = settings.pinKeyboardToolbar
            prefs[Keys.KB_SYMBOLS] = settings.keyboardSymbolsOrder
            prefs[Keys.TERM_FONT] = settings.terminalFontSizeSp.coerceIn(9, 20)
            prefs[Keys.TERM_SCHEME] = settings.terminalColorScheme.name
            prefs[Keys.TERM_AUTO_SCROLL] = settings.terminalAutoScroll
            prefs[Keys.TERM_CLEAR_ON_RUN] = settings.terminalClearBeforeRun
            prefs[Keys.TERM_KEEP_HISTORY] = settings.terminalKeepHistory
            prefs[Keys.TERM_AUTO_OPEN] = settings.terminalAutoOpenOnRun
            prefs[Keys.AUTO_COLLAPSE_IME] = settings.autoCollapseConsoleOnIme
            prefs[Keys.AUTO_CLOSE_DRAWER] = settings.autoCloseDrawerOnSelect
            prefs[Keys.SAVE_BEFORE_RUN] = settings.saveBeforeRun
            prefs[Keys.DEFAULT_RUN_ARGS] = settings.defaultRunArgs
            prefs[Keys.DEFAULT_WORK_DIR] = settings.defaultWorkingDir
            prefs[Keys.HIGH_REFRESH] = settings.highRefreshRateMode
            prefs[Keys.LARGE_THRESHOLD_KB] = settings.largeFileThresholdKb.coerceIn(128, 4096)
            prefs[Keys.GLASS_OPACITY] = settings.glassOpacity.coerceIn(0.45f, 0.96f)
            prefs[Keys.GLASS_BLUR] = settings.glassBlurDp.coerceIn(0f, 30f)
            prefs[Keys.GLASS_REFRACTION] = settings.glassRefractionIntensity.coerceIn(0f, 1f)
            prefs[Keys.REDUCED_GLASS] = settings.reducedGlassEffects
            prefs[Keys.SHOW_HIDDEN] = settings.showHiddenFiles
            prefs[Keys.GIT_AUTHOR_NAME] = settings.gitAuthorName
            prefs[Keys.GIT_AUTHOR_EMAIL] = settings.gitAuthorEmail
            prefs[Keys.LAST_PROJECT_ID] = settings.lastOpenedProjectId
            prefs[Keys.LAST_FILE_PATH] = settings.lastOpenedFilePath
            prefs[Keys.AUTO_OPEN_LAST] = settings.autoOpenLastProject
            prefs[Keys.CONFIRM_TRASH] = settings.confirmDeleteToTrash
        }
    }
}
