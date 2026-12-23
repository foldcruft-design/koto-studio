package com.koto.studio.data.local

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.intPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.EditorFontFamily
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.domain.model.SyntaxColorScheme
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map

private val Context.kotoSettingsDataStore: DataStore<Preferences> by preferencesDataStore(
    name = "koto_studio_settings"
)

class SettingsDataStore(private val context: Context) {
    private object Keys {
        val THEME = stringPreferencesKey("theme_mode")
        val FONT_SIZE = intPreferencesKey("font_size_sp")
        val FONT_FAMILY = stringPreferencesKey("font_family")
        val COLOR_SCHEME = stringPreferencesKey("color_scheme")
        val TAB_SIZE = intPreferencesKey("tab_size")
        val AUTO_INDENT = booleanPreferencesKey("auto_indent")
        val AUTO_SAVE = booleanPreferencesKey("auto_save")
        val WORD_WRAP = booleanPreferencesKey("word_wrap")
        val LINE_NUMBERS = booleanPreferencesKey("show_line_numbers")
        val HIGHLIGHT_LINE = booleanPreferencesKey("highlight_current_line")
        val AUTO_CLOSE_PAIRS = booleanPreferencesKey("auto_close_pairs")
        val RESTORE_TABS = booleanPreferencesKey("restore_tabs")
        val INDENT_GUIDES = booleanPreferencesKey("show_indent_guides")
        val SHOW_KB_BAR = booleanPreferencesKey("show_keyboard_toolbar")
        val KB_SYMBOLS = stringPreferencesKey("keyboard_symbols_order")
        val TERM_FONT = intPreferencesKey("terminal_font_size_sp")
        val TERM_AUTO_OPEN = booleanPreferencesKey("terminal_auto_open_on_run")
        val AUTO_COLLAPSE_IME = booleanPreferencesKey("auto_collapse_console_on_ime")
        val AUTO_CLOSE_DRAWER = booleanPreferencesKey("auto_close_drawer_on_select")
        val SAVE_BEFORE_RUN = booleanPreferencesKey("save_before_run")
        val HIGH_REFRESH = booleanPreferencesKey("high_refresh_rate_mode")
        val LARGE_THRESHOLD_KB = intPreferencesKey("large_file_threshold_kb")
    }

    val settingsFlow: Flow<StudioSettings> = context.kotoSettingsDataStore.data.map { prefs ->
        StudioSettings(
            themeMode = prefs[Keys.THEME]?.let { runCatching { AppThemeMode.valueOf(it) }.getOrNull() }
                ?: AppThemeMode.DARK,
            fontSizeSp = (prefs[Keys.FONT_SIZE] ?: 14).coerceIn(10, 28),
            fontFamily = prefs[Keys.FONT_FAMILY]?.let { runCatching { EditorFontFamily.valueOf(it) }.getOrNull() }
                ?: EditorFontFamily.JETBRAINS_MONO,
            colorScheme = prefs[Keys.COLOR_SCHEME]?.let { runCatching { SyntaxColorScheme.valueOf(it) }.getOrNull() }
                ?: SyntaxColorScheme.KOTO_GRAPHITE,
            tabSize = (prefs[Keys.TAB_SIZE] ?: 4).coerceIn(2, 8),
            autoIndent = prefs[Keys.AUTO_INDENT] ?: true,
            autoSave = prefs[Keys.AUTO_SAVE] ?: true,
            wordWrap = prefs[Keys.WORD_WRAP] ?: false,
            showLineNumbers = prefs[Keys.LINE_NUMBERS] ?: true,
            highlightCurrentLine = prefs[Keys.HIGHLIGHT_LINE] ?: true,
            autoClosePairs = prefs[Keys.AUTO_CLOSE_PAIRS] ?: true,
            restoreTabsOnLaunch = prefs[Keys.RESTORE_TABS] ?: true,
            showIndentGuides = prefs[Keys.INDENT_GUIDES] ?: true,
            showKeyboardToolbar = prefs[Keys.SHOW_KB_BAR] ?: true,
            keyboardSymbolsOrder = prefs[Keys.KB_SYMBOLS]?.takeIf { it.isNotBlank() }
                ?: StudioSettings.DEFAULT_KEYBOARD_SYMBOLS,
            terminalFontSizeSp = (prefs[Keys.TERM_FONT] ?: 12).coerceIn(9, 20),
            terminalAutoOpenOnRun = prefs[Keys.TERM_AUTO_OPEN] ?: true,
            autoCollapseConsoleOnIme = prefs[Keys.AUTO_COLLAPSE_IME] ?: true,
            autoCloseDrawerOnSelect = prefs[Keys.AUTO_CLOSE_DRAWER] ?: true,
            saveBeforeRun = prefs[Keys.SAVE_BEFORE_RUN] ?: true,
            highRefreshRateMode = prefs[Keys.HIGH_REFRESH] ?: true,
            largeFileThresholdKb = (prefs[Keys.LARGE_THRESHOLD_KB] ?: 512).coerceIn(128, 4096)
        )
    }

    suspend fun save(settings: StudioSettings) {
        context.kotoSettingsDataStore.edit { prefs ->
            prefs[Keys.THEME] = settings.themeMode.name
            prefs[Keys.FONT_SIZE] = settings.fontSizeSp.coerceIn(10, 28)
            prefs[Keys.FONT_FAMILY] = settings.fontFamily.name
            prefs[Keys.COLOR_SCHEME] = settings.colorScheme.name
            prefs[Keys.TAB_SIZE] = settings.tabSize.coerceIn(2, 8)
            prefs[Keys.AUTO_INDENT] = settings.autoIndent
            prefs[Keys.AUTO_SAVE] = settings.autoSave
            prefs[Keys.WORD_WRAP] = settings.wordWrap
            prefs[Keys.LINE_NUMBERS] = settings.showLineNumbers
            prefs[Keys.HIGHLIGHT_LINE] = settings.highlightCurrentLine
            prefs[Keys.AUTO_CLOSE_PAIRS] = settings.autoClosePairs
            prefs[Keys.RESTORE_TABS] = settings.restoreTabsOnLaunch
            prefs[Keys.INDENT_GUIDES] = settings.showIndentGuides
            prefs[Keys.SHOW_KB_BAR] = settings.showKeyboardToolbar
            prefs[Keys.KB_SYMBOLS] = settings.keyboardSymbolsOrder
            prefs[Keys.TERM_FONT] = settings.terminalFontSizeSp.coerceIn(9, 20)
            prefs[Keys.TERM_AUTO_OPEN] = settings.terminalAutoOpenOnRun
            prefs[Keys.AUTO_COLLAPSE_IME] = settings.autoCollapseConsoleOnIme
            prefs[Keys.AUTO_CLOSE_DRAWER] = settings.autoCloseDrawerOnSelect
            prefs[Keys.SAVE_BEFORE_RUN] = settings.saveBeforeRun
            prefs[Keys.HIGH_REFRESH] = settings.highRefreshRateMode
            prefs[Keys.LARGE_THRESHOLD_KB] = settings.largeFileThresholdKb.coerceIn(128, 4096)
        }
    }
}
