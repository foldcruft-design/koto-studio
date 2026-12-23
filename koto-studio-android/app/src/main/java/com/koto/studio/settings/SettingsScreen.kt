package com.koto.studio.settings

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.ArrowDownward
import androidx.compose.material.icons.filled.ArrowUpward
import androidx.compose.material.icons.filled.Download
import androidx.compose.material.icons.filled.Extension
import androidx.compose.material.icons.filled.Restore
import androidx.compose.material3.Button
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.ExposedDropdownMenuBox
import androidx.compose.material3.ExposedDropdownMenuDefaults
import androidx.compose.material3.FilterChip
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.MenuAnchorType
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Slider
import androidx.compose.material3.Surface
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.EditorFontFamily
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.domain.model.SyntaxColorScheme
import com.koto.studio.ui.components.parseKeyboardSymbols
import com.koto.studio.ui.theme.KotoPalette
import kotlin.math.roundToInt

@OptIn(ExperimentalMaterial3Api::class, ExperimentalLayoutApi::class)
@Composable
fun SettingsScreen(
    settings: StudioSettings,
    pythonInfo: String = "Python 3.12 (Chaquopy 17.2)",
    hasActiveProject: Boolean = false,
    onBack: () -> Unit,
    onUpdate: ((StudioSettings) -> StudioSettings) -> Unit,
    onOpenPackages: (() -> Unit)? = null,
    onExportDiagnostics: () -> Unit
) {
    var fontExpanded by remember { mutableStateOf(false) }
    var schemeExpanded by remember { mutableStateOf(false) }
    var showSymbolEditor by remember { mutableStateOf(false) }

    Scaffold(
        containerColor = MaterialTheme.colorScheme.background,
        contentWindowInsets = WindowInsets(0, 0, 0, 0),
        topBar = {
            Column {
                TopAppBar(
                    colors = TopAppBarDefaults.topAppBarColors(
                        containerColor = MaterialTheme.colorScheme.surface,
                        titleContentColor = MaterialTheme.colorScheme.onSurface
                    ),
                    navigationIcon = {
                        IconButton(onClick = onBack) {
                            Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Назад")
                        }
                    },
                    title = { Text("Настройки", fontSize = 17.sp, fontWeight = FontWeight.SemiBold) }
                )
                HorizontalDivider(color = MaterialTheme.colorScheme.outline)
            }
        }
    ) { padding ->
        LazyColumn(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .windowInsetsPadding(WindowInsets.navigationBars.union(WindowInsets.ime)),
            contentPadding = PaddingValues(14.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            // 1. Внешний вид
            item {
                SettingsSectionCard(title = "Внешний вид") {
                    AppThemeMode.entries.forEach { mode ->
                        val swatches = themeSwatches(mode)
                        val selected = settings.themeMode == mode
                        Surface(
                            shape = RoundedCornerShape(10.dp),
                            color = if (selected) {
                                MaterialTheme.colorScheme.primary.copy(alpha = 0.12f)
                            } else {
                                MaterialTheme.colorScheme.background
                            },
                            border = BorderStroke(
                                width = 1.dp,
                                color = if (selected) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.outline
                            ),
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable { onUpdate { it.copy(themeMode = mode) } }
                        ) {
                            Row(
                                modifier = Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 10.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(10.dp)
                            ) {
                                RadioButton(
                                    selected = selected,
                                    onClick = { onUpdate { it.copy(themeMode = mode) } }
                                )
                                Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                                    Text(mode.displayName, fontSize = 14.sp, fontWeight = FontWeight.Medium)
                                    Text(
                                        text = mode.description,
                                        fontSize = 11.sp,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                                        maxLines = 2,
                                        overflow = TextOverflow.Ellipsis
                                    )
                                }
                                Row(horizontalArrangement = Arrangement.spacedBy(3.dp)) {
                                    swatches.forEach { color ->
                                        Box(
                                            modifier = Modifier
                                                .size(12.dp)
                                                .clip(RoundedCornerShape(3.dp))
                                                .background(color)
                                                .border(0.5.dp, Color.Gray.copy(alpha = 0.5f), RoundedCornerShape(3.dp))
                                        )
                                    }
                                }
                            }
                        }
                    }

                    Spacer(Modifier.height(4.dp))
                    ExposedDropdownMenuBox(
                        expanded = schemeExpanded,
                        onExpandedChange = { schemeExpanded = it }
                    ) {
                        OutlinedTextField(
                            value = settings.colorScheme.displayName,
                            onValueChange = {},
                            readOnly = true,
                            label = { Text("Палитра подсветки синтаксиса") },
                            trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(expanded = schemeExpanded) },
                            modifier = Modifier.fillMaxWidth().menuAnchor(MenuAnchorType.PrimaryNotEditable)
                        )
                        ExposedDropdownMenu(
                            expanded = schemeExpanded,
                            onDismissRequest = { schemeExpanded = false }
                        ) {
                            SyntaxColorScheme.entries.forEach { scheme ->
                                DropdownMenuItem(
                                    text = { Text(scheme.displayName) },
                                    onClick = {
                                        onUpdate { it.copy(colorScheme = scheme) }
                                        schemeExpanded = false
                                    }
                                )
                            }
                        }
                    }
                }
            }

            // 2. Редактор
            item {
                SettingsSectionCard(title = "Редактор") {
                    ExposedDropdownMenuBox(
                        expanded = fontExpanded,
                        onExpandedChange = { fontExpanded = it }
                    ) {
                        OutlinedTextField(
                            value = settings.fontFamily.displayName,
                            onValueChange = {},
                            readOnly = true,
                            label = { Text("Шрифт кода") },
                            trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(expanded = fontExpanded) },
                            modifier = Modifier.fillMaxWidth().menuAnchor(MenuAnchorType.PrimaryNotEditable)
                        )
                        ExposedDropdownMenu(
                            expanded = fontExpanded,
                            onDismissRequest = { fontExpanded = false }
                        ) {
                            EditorFontFamily.entries.forEach { family ->
                                DropdownMenuItem(
                                    text = { Text(family.displayName, maxLines = 1, overflow = TextOverflow.Ellipsis) },
                                    onClick = {
                                        onUpdate { it.copy(fontFamily = family) }
                                        fontExpanded = false
                                    }
                                )
                            }
                        }
                    }

                    Column {
                        Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                            Text("Размер шрифта редактора", fontSize = 13.sp)
                            Text("${settings.fontSizeSp} sp", fontSize = 13.sp, fontFamily = FontFamily.Monospace)
                        }
                        Slider(
                            value = settings.fontSizeSp.toFloat(),
                            onValueChange = { v -> onUpdate { it.copy(fontSizeSp = v.roundToInt()) } },
                            valueRange = 10f..24f,
                            steps = 13
                        )
                    }

                    Text("Размер отступа (Tab)", fontSize = 13.sp)
                    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        listOf(2, 4, 8).forEach { size ->
                            FilterChip(
                                selected = settings.tabSize == size,
                                onClick = { onUpdate { it.copy(tabSize = size) } },
                                label = { Text("$size пробела") }
                            )
                        }
                    }

                    SwitchRow("Номера строк", settings.showLineNumbers) { v -> onUpdate { it.copy(showLineNumbers = v) } }
                    SwitchRow("Направляющие отступов", settings.showIndentGuides) { v -> onUpdate { it.copy(showIndentGuides = v) } }
                    SwitchRow("Подсветка текущей строки", settings.highlightCurrentLine) { v -> onUpdate { it.copy(highlightCurrentLine = v) } }
                    SwitchRow("Перенос длинных строк", settings.wordWrap) { v -> onUpdate { it.copy(wordWrap = v) } }
                    SwitchRow("Автоотступы", settings.autoIndent) { v -> onUpdate { it.copy(autoIndent = v) } }
                    SwitchRow("Автозакрытие скобок и кавычек", settings.autoClosePairs) { v -> onUpdate { it.copy(autoClosePairs = v) } }
                    SwitchRow("Автосохранение", settings.autoSave) { v -> onUpdate { it.copy(autoSave = v) } }
                    SwitchRow("Восстанавливать вкладки при запуске", settings.restoreTabsOnLaunch) { v -> onUpdate { it.copy(restoreTabsOnLaunch = v) } }
                }
            }

            // 3. Клавиатура
            item {
                val symbols = parseKeyboardSymbols(settings.keyboardSymbolsOrder)
                SettingsSectionCard(title = "Клавиатура разработчика") {
                    SwitchRow("Показывать панель символов", settings.showKeyboardToolbar) { v ->
                        onUpdate { it.copy(showKeyboardToolbar = v) }
                    }
                    SwitchRow("Сворачивать консоль при открытии IME", settings.autoCollapseConsoleOnIme) { v ->
                        onUpdate { it.copy(autoCollapseConsoleOnIme = v) }
                    }
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text(
                            text = "Порядок символов (${symbols.size})",
                            fontSize = 13.sp,
                            fontWeight = FontWeight.Medium
                        )
                        Row {
                            TextButton(onClick = { showSymbolEditor = !showSymbolEditor }) {
                                Text(if (showSymbolEditor) "Скрыть" else "Настроить")
                            }
                            TextButton(onClick = {
                                onUpdate { it.copy(keyboardSymbolsOrder = StudioSettings.DEFAULT_KEYBOARD_SYMBOLS) }
                            }) {
                                Icon(Icons.Default.Restore, contentDescription = "Сбросить", modifier = Modifier.size(16.dp))
                            }
                        }
                    }
                    if (showSymbolEditor) {
                        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                            symbols.forEachIndexed { idx, sym ->
                                Surface(
                                    shape = RoundedCornerShape(8.dp),
                                    color = MaterialTheme.colorScheme.background,
                                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline),
                                    modifier = Modifier.fillMaxWidth()
                                ) {
                                    Row(
                                        modifier = Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 2.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.SpaceBetween
                                    ) {
                                        Text(
                                            text = sym,
                                            fontFamily = FontFamily.Monospace,
                                            fontWeight = FontWeight.SemiBold,
                                            fontSize = 13.sp
                                        )
                                        Row {
                                            IconButton(
                                                enabled = idx > 0,
                                                onClick = {
                                                    val mutable = symbols.toMutableList()
                                                    val tmp = mutable[idx - 1]
                                                    mutable[idx - 1] = mutable[idx]
                                                    mutable[idx] = tmp
                                                    onUpdate { it.copy(keyboardSymbolsOrder = mutable.joinToString(",")) }
                                                },
                                                modifier = Modifier.size(34.dp)
                                            ) {
                                                Icon(Icons.Default.ArrowUpward, contentDescription = "Выше", modifier = Modifier.size(16.dp))
                                            }
                                            IconButton(
                                                enabled = idx < symbols.lastIndex,
                                                onClick = {
                                                    val mutable = symbols.toMutableList()
                                                    val tmp = mutable[idx + 1]
                                                    mutable[idx + 1] = mutable[idx]
                                                    mutable[idx] = tmp
                                                    onUpdate { it.copy(keyboardSymbolsOrder = mutable.joinToString(",")) }
                                                },
                                                modifier = Modifier.size(34.dp)
                                            ) {
                                                Icon(Icons.Default.ArrowDownward, contentDescription = "Ниже", modifier = Modifier.size(16.dp))
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }

            // 4. Терминал
            item {
                SettingsSectionCard(title = "Терминал и запуск") {
                    Column {
                        Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                            Text("Размер шрифта терминала", fontSize = 13.sp)
                            Text("${settings.terminalFontSizeSp} sp", fontSize = 13.sp, fontFamily = FontFamily.Monospace)
                        }
                        Slider(
                            value = settings.terminalFontSizeSp.toFloat(),
                            onValueChange = { v -> onUpdate { it.copy(terminalFontSizeSp = v.roundToInt()) } },
                            valueRange = 10f..18f,
                            steps = 7
                        )
                    }
                    SwitchRow("Открывать консоль при запуске", settings.terminalAutoOpenOnRun) { v ->
                        onUpdate { it.copy(terminalAutoOpenOnRun = v) }
                    }
                    SwitchRow("Сохранять файл перед запуском", settings.saveBeforeRun) { v ->
                        onUpdate { it.copy(saveBeforeRun = v) }
                    }
                }
            }

            // 5. Среда исполнения
            item {
                SettingsSectionCard(title = "Среда исполнения") {
                    Text(
                        text = pythonInfo,
                        fontSize = 13.sp,
                        fontFamily = FontFamily.Monospace,
                        color = KotoPalette.RunGreen
                    )
                    Text(
                        text = "Python 3.12 исполняется локально через Chaquopy 17.2. HTML/CSS/JS запускаются во встроенном Web Preview. Компиляция Kotlin, Java, C++, Rust и Go на устройстве не встроена.",
                        fontSize = 12.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        lineHeight = 17.sp
                    )
                }
            }

            // 6. Библиотеки
            item {
                SettingsSectionCard(title = "Библиотеки Python") {
                    Text(
                        text = "Встроенные в APK (офлайн): requests, rich, sympy. Дополнительные pure-Python пакеты загружаются из PyPI в .koto-venv проекта.",
                        fontSize = 12.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        lineHeight = 17.sp
                    )
                    if (hasActiveProject && onOpenPackages != null) {
                        Button(onClick = onOpenPackages, modifier = Modifier.fillMaxWidth()) {
                            Icon(Icons.Default.Extension, contentDescription = null, modifier = Modifier.size(16.dp))
                            Spacer(Modifier.width(6.dp))
                            Text("Открыть менеджер пакетов")
                        }
                    } else {
                        Text(
                            text = "Откройте любой проект, чтобы управлять его библиотеками.",
                            fontSize = 11.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }

            // 7. Производительность
            item {
                SettingsSectionCard(title = "Производительность") {
                    SwitchRow("Приоритет высокой частоты (120 Гц)", settings.highRefreshRateMode) { v ->
                        onUpdate { it.copy(highRefreshRateMode = v) }
                    }
                    SwitchRow("Автозакрытие проводника после выбора файла", settings.autoCloseDrawerOnSelect) { v ->
                        onUpdate { it.copy(autoCloseDrawerOnSelect = v) }
                    }
                    Text("Порог большого файла (КБ)", fontSize = 13.sp)
                    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        listOf(256, 512, 1024, 2048).forEach { kb ->
                            FilterChip(
                                selected = settings.largeFileThresholdKb == kb,
                                onClick = { onUpdate { it.copy(largeFileThresholdKb = kb) } },
                                label = { Text("$kb") }
                            )
                        }
                    }
                    OutlinedButton(onClick = onExportDiagnostics, modifier = Modifier.fillMaxWidth()) {
                        Icon(Icons.Default.Download, contentDescription = null, modifier = Modifier.size(16.dp))
                        Spacer(Modifier.width(6.dp))
                        Text("Экспортировать отчёт диагностики")
                    }
                }
            }
        }
    }
}

@Composable
private fun SettingsSectionCard(
    title: String,
    content: @Composable ColumnScope.() -> Unit
) {
    Surface(
        shape = RoundedCornerShape(12.dp),
        color = MaterialTheme.colorScheme.surface,
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline),
        modifier = Modifier.fillMaxWidth()
    ) {
        Column(
            modifier = Modifier.fillMaxWidth().padding(14.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            Text(
                text = title,
                fontSize = 13.sp,
                fontWeight = FontWeight.SemiBold,
                color = MaterialTheme.colorScheme.primary
            )
            content()
        }
    }
}

@Composable
private fun SwitchRow(
    label: String,
    checked: Boolean,
    onCheckedChange: (Boolean) -> Unit
) {
    Row(
        modifier = Modifier.fillMaxWidth().clickable { onCheckedChange(!checked) },
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(
            text = label,
            fontSize = 13.sp,
            modifier = Modifier.weight(1f).padding(end = 12.dp)
        )
        Switch(checked = checked, onCheckedChange = onCheckedChange)
    }
}

private fun themeSwatches(mode: AppThemeMode): List<Color> = when (mode) {
    AppThemeMode.DARK -> listOf(KotoPalette.GraphiteBg, KotoPalette.GraphitePanel, KotoPalette.CalmBlue)
    AppThemeMode.AMOLED -> listOf(KotoPalette.AmoledBg, KotoPalette.AmoledPanel, KotoPalette.CalmBlue)
    AppThemeMode.LIGHT -> listOf(KotoPalette.SilverBg, KotoPalette.SilverPanel, KotoPalette.SilverAccent)
    AppThemeMode.NORD -> listOf(KotoPalette.NordBg, KotoPalette.NordPanel, KotoPalette.NordAccent)
}
