package com.koto.studio.settings

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.EditorFontFamily
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.domain.model.SyntaxColorScheme
import com.koto.studio.domain.repository.SettingsRepository
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

class SettingsViewModel(
    private val repository: SettingsRepository
) : ViewModel() {
    val settings: StateFlow<StudioSettings> = repository.settings.stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5_000),
        initialValue = StudioSettings()
    )

    fun setTheme(mode: AppThemeMode) = viewModelScope.launch { repository.update { it.copy(themeMode = mode) } }
    fun setFontSize(size: Int) = viewModelScope.launch { repository.update { it.copy(fontSizeSp = size.coerceIn(10, 28)) } }
    fun setFontFamily(family: EditorFontFamily) = viewModelScope.launch { repository.update { it.copy(fontFamily = family) } }
    fun setColorScheme(scheme: SyntaxColorScheme) = viewModelScope.launch { repository.update { it.copy(colorScheme = scheme) } }
    fun setTabSize(size: Int) = viewModelScope.launch { repository.update { it.copy(tabSize = size.coerceIn(2, 8)) } }
    fun setAutoIndent(value: Boolean) = viewModelScope.launch { repository.update { it.copy(autoIndent = value) } }
    fun setAutoSave(value: Boolean) = viewModelScope.launch { repository.update { it.copy(autoSave = value) } }
    fun setWordWrap(value: Boolean) = viewModelScope.launch { repository.update { it.copy(wordWrap = value) } }
    fun setLineNumbers(value: Boolean) = viewModelScope.launch { repository.update { it.copy(showLineNumbers = value) } }
    fun setHighlightLine(value: Boolean) = viewModelScope.launch { repository.update { it.copy(highlightCurrentLine = value) } }
}
