package com.koto.studio.settings

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Slider
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.domain.model.SyntaxColorScheme

@Composable
fun SettingsScreen(
    settings: StudioSettings,
    onBack: () -> Unit,
    onUpdate: ((StudioSettings) -> StudioSettings) -> Unit,
    onExportDiagnostics: () -> Unit
) {
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Настройки") },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Назад")
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            Text("Тема оформления", style = MaterialTheme.typography.titleMedium)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                AppThemeMode.entries.forEach { mode ->
                    TextButton(onClick = { onUpdate { it.copy(themeMode = mode) } }) {
                        Text(
                            text = mode.displayName,
                            color = if (settings.themeMode == mode) MaterialTheme.colorScheme.primary
                            else MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }

            Text("Цветовая схема синтаксиса", style = MaterialTheme.typography.titleMedium)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                SyntaxColorScheme.entries.forEach { scheme ->
                    TextButton(onClick = { onUpdate { it.copy(colorScheme = scheme) } }) {
                        Text(
                            text = scheme.displayName,
                            color = if (settings.colorScheme == scheme) MaterialTheme.colorScheme.primary
                            else MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }

            Text("Размер шрифта: ${settings.fontSizeSp} sp", style = MaterialTheme.typography.titleMedium)
            Slider(
                value = settings.fontSizeSp.toFloat(),
                onValueChange = { value -> onUpdate { it.copy(fontSizeSp = value.toInt()) } },
                valueRange = 10f..26f
            )

            Text("Размер табуляции: ${settings.tabSize}", style = MaterialTheme.typography.titleMedium)
            Slider(
                value = settings.tabSize.toFloat(),
                onValueChange = { value -> onUpdate { it.copy(tabSize = value.toInt()) } },
                valueRange = 2f..8f,
                steps = 5
            )

            SwitchRow("Автоматические отступы", settings.autoIndent) { v -> onUpdate { it.copy(autoIndent = v) } }
            SwitchRow("Автосохранение", settings.autoSave) { v -> onUpdate { it.copy(autoSave = v) } }
            SwitchRow("Перенос длинных строк", settings.wordWrap) { v -> onUpdate { it.copy(wordWrap = v) } }
            SwitchRow("Нумерация строк", settings.showLineNumbers) { v -> onUpdate { it.copy(showLineNumbers = v) } }
            SwitchRow("Подсветка текущей строки", settings.highlightCurrentLine) { v -> onUpdate { it.copy(highlightCurrentLine = v) } }

            Button(onClick = onExportDiagnostics, modifier = Modifier.fillMaxWidth()) {
                Text("Экспорт диагностики")
            }
        }
    }
}

@Composable
private fun SwitchRow(label: String, checked: Boolean, onCheckedChange: (Boolean) -> Unit) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(label, style = MaterialTheme.typography.bodyMedium)
        Switch(checked = checked, onCheckedChange = onCheckedChange)
    }
}
