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
            restoreTabsOnLaunch = prefs[Keys.RESTORE_TABS] ?: true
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
        }
    }
}
