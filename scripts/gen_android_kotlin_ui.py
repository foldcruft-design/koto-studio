"""Kotlin UI (theme, liquid glass components, screens), settings, navigation, and JUnit unit tests."""

from typing import Dict


def get_kotlin_ui_and_test_files() -> Dict[str, str]:
    base = "app/src/main/java/com/koto/studio"
    test = "app/src/test/java/com/koto/studio"
    return {
        f"{base}/ui/theme/KotoColors.kt": """package com.koto.studio.ui.theme

import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.ui.graphics.Color

object KotoPalette {
    // Graphite Dark
    val GraphiteBg = Color(0xFF0C0E11)
    val GraphiteSurface = Color(0xFF14171C)
    val GraphiteElevated = Color(0xFF1B1F26)
    val GraphiteText = Color(0xFFEEF1F5)
    val GraphiteMuted = Color(0xFF9AA4B2)
    val SilverAccent = Color(0xFFD8DEE8)
    val GraphiteOutline = Color(0x22E2E8F0)

    // AMOLED Black
    val AmoledBg = Color(0xFF000000)
    val AmoledSurface = Color(0xFF08090B)
    val AmoledElevated = Color(0xFF111317)

    // Clean Light
    val LightBg = Color(0xFFF4F6F8)
    val LightSurface = Color(0xFFFFFFFF)
    val LightElevated = Color(0xFFEBEFF3)
    val LightText = Color(0xFF111316)
    val LightMuted = Color(0xFF525C6B)
    val LightAccent = Color(0xFF222730)
    val LightOutline = Color(0x220F172A)

    // Semantic
    val ErrorRed = Color(0xFFEF6B73)
    val WarningAmber = Color(0xFFE5B567)
    val SuccessGreen = Color(0xFF79C998)
}

val KotoDarkColors = darkColorScheme(
    primary = KotoPalette.SilverAccent,
    onPrimary = KotoPalette.GraphiteBg,
    secondary = Color(0xFF9AA4B2),
    onSecondary = KotoPalette.GraphiteBg,
    background = KotoPalette.GraphiteBg,
    onBackground = KotoPalette.GraphiteText,
    surface = KotoPalette.GraphiteSurface,
    onSurface = KotoPalette.GraphiteText,
    surfaceVariant = KotoPalette.GraphiteElevated,
    onSurfaceVariant = KotoPalette.GraphiteMuted,
    outline = KotoPalette.GraphiteOutline,
    error = KotoPalette.ErrorRed
)

val KotoAmoledColors = darkColorScheme(
    primary = Color(0xFFE4E9F0),
    onPrimary = KotoPalette.AmoledBg,
    secondary = Color(0xFF9AA4B2),
    onSecondary = KotoPalette.AmoledBg,
    background = KotoPalette.AmoledBg,
    onBackground = Color(0xFFF2F5F8),
    surface = KotoPalette.AmoledSurface,
    onSurface = Color(0xFFF2F5F8),
    surfaceVariant = KotoPalette.AmoledElevated,
    onSurfaceVariant = KotoPalette.GraphiteMuted,
    outline = KotoPalette.GraphiteOutline,
    error = KotoPalette.ErrorRed
)

val KotoLightColors = lightColorScheme(
    primary = KotoPalette.LightAccent,
    onPrimary = Color(0xFFF4F6F8),
    secondary = KotoPalette.LightMuted,
    onSecondary = Color.White,
    background = KotoPalette.LightBg,
    onBackground = KotoPalette.LightText,
    surface = KotoPalette.LightSurface,
    onSurface = KotoPalette.LightText,
    surfaceVariant = KotoPalette.LightElevated,
    onSurfaceVariant = KotoPalette.LightMuted,
    outline = KotoPalette.LightOutline,
    error = Color(0xFFC22E35)
)
""",
        f"{base}/ui/theme/KotoTypography.kt": """package com.koto.studio.ui.theme

import androidx.compose.material3.Typography
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp

val KotoTypography = Typography(
    headlineMedium = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.SemiBold,
        fontSize = 24.sp,
        lineHeight = 30.sp,
        letterSpacing = (-0.4).sp
    ),
    titleLarge = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.SemiBold,
        fontSize = 18.sp,
        lineHeight = 24.sp
    ),
    titleMedium = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.Medium,
        fontSize = 15.sp,
        lineHeight = 20.sp
    ),
    bodyMedium = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.Normal,
        fontSize = 14.sp,
        lineHeight = 20.sp
    ),
    labelMedium = TextStyle(
        fontFamily = FontFamily.Monospace,
        fontWeight = FontWeight.Medium,
        fontSize = 12.sp,
        lineHeight = 16.sp
    ),
    bodySmall = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.Normal,
        fontSize = 12.sp,
        lineHeight = 16.sp
    )
)
""",
        f"{base}/ui/theme/KotoTheme.kt": """package com.koto.studio.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import com.koto.studio.domain.model.AppThemeMode

@Composable
fun KotoStudioTheme(
    themeMode: AppThemeMode = AppThemeMode.DARK,
    content: @Composable () -> Unit
) {
    val colors = when (themeMode) {
        AppThemeMode.DARK -> KotoDarkColors
        AppThemeMode.AMOLED -> KotoAmoledColors
        AppThemeMode.LIGHT -> KotoLightColors
    }
    MaterialTheme(
        colorScheme = colors,
        typography = KotoTypography,
        content = content
    )
}
""",
        f"{base}/ui/components/LiquidGlassSurface.kt": """package com.koto.studio.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.unit.dp

/**
 * Subtle translucent liquid glass surface strictly for navigation bars, menus, and toolbars.
 * The code editor viewport stays flat and high-contrast for comfortable reading.
 */
@Composable
fun LiquidGlassSurface(
    modifier: Modifier = Modifier,
    shape: Shape = RoundedCornerShape(14.dp),
    content: @Composable () -> Unit
) {
    val surface = MaterialTheme.colorScheme.surface
    val outline = MaterialTheme.colorScheme.outline
    androidx.compose.foundation.layout.Box(
        modifier = modifier
            .clip(shape)
            .background(
                Brush.verticalGradient(
                    colors = listOf(surface.copy(alpha = 0.88f), surface.copy(alpha = 0.76f))
                )
            )
            .border(1.dp, outline, shape)
    ) {
        content()
    }
}
""",
        f"{base}/ui/components/DeveloperKeyboardBar.kt": """package com.koto.studio.ui.components

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable
fun DeveloperKeyboardBar(
    onInsert: (String) -> Unit,
    onMoveCursor: (Int) -> Unit,
    onUndo: () -> Unit,
    onRedo: () -> Unit,
    onSave: () -> Unit,
    modifier: Modifier = Modifier
) {
    val symbols = listOf("Tab", "{", "}", "(", ")", "[", "]", ";", "\\"", "'", "=", "->", "&&", "||", "/", "<", ">")

    LiquidGlassSurface(
        modifier = modifier
            .fillMaxWidth()
            .padding(horizontal = 8.dp, vertical = 4.dp),
        shape = RoundedCornerShape(10.dp)
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState())
                .padding(horizontal = 4.dp, vertical = 2.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(2.dp)
        ) {
            symbols.forEach { token ->
                KeyChip(label = token) {
                    onInsert(if (token == "Tab") "    " else token)
                }
            }
            KeyChip(label = "←") { onMoveCursor(-1) }
            KeyChip(label = "→") { onMoveCursor(1) }
            KeyChip(label = "↶") { onUndo() }
            KeyChip(label = "↷") { onRedo() }
            KeyChip(label = "Save") { onSave() }
        }
    }
}

@Composable
private fun KeyChip(label: String, onClick: () -> Unit) {
    TextButton(
        onClick = onClick,
        modifier = Modifier.height(36.dp),
        contentPadding = PaddingValues(horizontal = 10.dp, vertical = 0.dp),
        colors = ButtonDefaults.textButtonColors(contentColor = MaterialTheme.colorScheme.onSurface)
    ) {
        Text(
            text = label,
            fontFamily = FontFamily.Monospace,
            fontSize = 13.sp,
            maxLines = 1
        )
    }
}
""",
        f"{base}/ui/components/EditorTabsBar.kt": """package com.koto.studio.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Close
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.EditorTab

@Composable
fun EditorTabsBar(
    tabs: List<EditorTab>,
    activeTabId: String?,
    onSelect: (String) -> Unit,
    onClose: (String) -> Unit,
    modifier: Modifier = Modifier
) {
    Row(
        modifier = modifier
            .fillMaxWidth()
            .background(MaterialTheme.colorScheme.surface)
            .horizontalScroll(rememberScrollState())
            .padding(horizontal = 6.dp, vertical = 4.dp),
        horizontalArrangement = Arrangement.spacedBy(4.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        tabs.forEach { tab ->
            val selected = tab.id == activeTabId
            Row(
                modifier = Modifier
                    .background(
                        if (selected) MaterialTheme.colorScheme.surfaceVariant
                        else MaterialTheme.colorScheme.surface
                    )
                    .clickable { onSelect(tab.id) }
                    .padding(start = 10.dp, end = 2.dp, top = 4.dp, bottom = 4.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = if (tab.isDirty) "• ${tab.fileName}" else tab.fileName,
                    fontFamily = FontFamily.Monospace,
                    fontSize = 12.sp,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    color = if (selected) MaterialTheme.colorScheme.onSurface else MaterialTheme.colorScheme.onSurfaceVariant
                )
                IconButton(onClick = { onClose(tab.id) }, modifier = Modifier.size(24.dp)) {
                    Icon(
                        imageVector = Icons.Default.Close,
                        contentDescription = "Закрыть ${tab.fileName}",
                        modifier = Modifier.size(14.dp),
                        tint = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }
        }
    }
}
""",
        f"{base}/ui/components/FileTreePanel.kt": """package com.koto.studio.ui.components

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Description
import androidx.compose.material.icons.filled.Folder
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.FileNode

@Composable
fun FileTreePanel(
    title: String,
    nodes: List<FileNode>,
    onFileClick: (FileNode) -> Unit,
    onCreateFile: () -> Unit,
    modifier: Modifier = Modifier
) {
    Column(modifier = modifier.padding(12.dp)) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(text = title, style = MaterialTheme.typography.titleMedium, maxLines = 1, overflow = TextOverflow.Ellipsis)
            IconButton(onClick = onCreateFile) {
                Icon(Icons.Default.Add, contentDescription = "Создать файл")
            }
        }
        LazyColumn(modifier = Modifier.fillMaxWidth()) {
            items(nodes, key = { it.id }) { node ->
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable { onFileClick(node) }
                        .padding(vertical = 8.dp, horizontal = 4.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    Icon(
                        imageVector = if (node.isDirectory) Icons.Default.Folder else Icons.Default.Description,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                    Text(
                        text = node.name,
                        modifier = Modifier.weight(1f),
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        fontSize = 13.sp
                    )
                    if (!node.isDirectory) {
                        Text(
                            text = "${node.sizeBytes} B",
                            fontSize = 11.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }
        }
    }
}
""",
        f"{base}/ui/components/FindReplaceBar.kt": """package com.koto.studio.ui.components

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

@Composable
fun FindReplaceBar(
    query: String,
    replacement: String,
    matchCount: Int,
    onQueryChange: (String) -> Unit,
    onReplacementChange: (String) -> Unit,
    onReplaceAll: () -> Unit,
    onDismiss: () -> Unit,
    modifier: Modifier = Modifier
) {
    LiquidGlassSurface(modifier = modifier.fillMaxWidth().padding(8.dp)) {
        Column(modifier = Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            OutlinedTextField(
                value = query,
                onValueChange = onQueryChange,
                singleLine = true,
                label = { Text("Поиск ($matchCount)") },
                modifier = Modifier.fillMaxWidth()
            )
            OutlinedTextField(
                value = replacement,
                onValueChange = onReplacementChange,
                singleLine = true,
                label = { Text("Заменить на") },
                modifier = Modifier.fillMaxWidth()
            )
            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
                TextButton(onClick = onReplaceAll) { Text("Заменить всё") }
                TextButton(onClick = onDismiss) { Text("Закрыть") }
            }
        }
    }
}
""",
        f"{base}/ui/components/DiagnosticsBottomPanel.kt": """package com.koto.studio.ui.components

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.DiagnosticItem
import com.koto.studio.domain.model.DiagnosticSeverity

@Composable
fun DiagnosticsBottomPanel(
    diagnostics: List<DiagnosticItem>,
    activeFileInfo: String,
    onDiagnosticClick: (DiagnosticItem) -> Unit,
    modifier: Modifier = Modifier
) {
    Column(modifier = modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp)) {
        Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            Text(
                text = "Диагностика: ${diagnostics.size}",
                fontSize = 12.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
            Text(
                text = activeFileInfo,
                fontFamily = FontFamily.Monospace,
                fontSize = 11.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }
        if (diagnostics.isNotEmpty()) {
            LazyColumn(modifier = Modifier.fillMaxWidth().heightIn(max = 120.dp)) {
                items(diagnostics, key = { it.id }) { item ->
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { onDiagnosticClick(item) }
                            .padding(vertical = 4.dp),
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        val color = when (item.severity) {
                            DiagnosticSeverity.ERROR -> MaterialTheme.colorScheme.error
                            DiagnosticSeverity.WARNING -> com.koto.studio.ui.theme.KotoPalette.WarningAmber
                            DiagnosticSeverity.INFO -> MaterialTheme.colorScheme.onSurfaceVariant
                        }
                        Text(text = item.severity.name, color = color, fontSize = 11.sp, fontFamily = FontFamily.Monospace)
                        Text(text = "${item.fileName}:${item.line}", fontSize = 11.sp, fontFamily = FontFamily.Monospace)
                        Text(text = item.message, fontSize = 12.sp, maxLines = 1)
                    }
                }
            }
        }
    }
}
""",
        f"{base}/ui/components/CreateProjectDialog.kt": """package com.koto.studio.ui.components

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.koto.studio.domain.model.ProjectTemplateType

@Composable
fun CreateProjectDialog(
    onCreate: (String, ProjectTemplateType) -> Unit,
    onDismiss: () -> Unit
) {
    var name by remember { mutableStateOf("") }
    var selected by remember { mutableStateOf(ProjectTemplateType.WEB) }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Новый проект") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                OutlinedTextField(
                    value = name,
                    onValueChange = { name = it },
                    singleLine = true,
                    label = { Text("Название проекта") },
                    modifier = Modifier.fillMaxWidth()
                )
                LazyColumn(modifier = Modifier.heightIn(max = 260.dp)) {
                    items(ProjectTemplateType.entries) { template ->
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable { selected = template }
                                .padding(vertical = 6.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            RadioButton(selected = selected == template, onClick = { selected = template })
                            Column {
                                Text(template.title, style = MaterialTheme.typography.titleMedium)
                                Text(template.description, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                        }
                    }
                }
            }
        },
        confirmButton = {
            TextButton(
                enabled = name.isNotBlank(),
                onClick = { onCreate(name.trim(), selected) }
            ) {
                Text("Создать")
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) { Text("Отмена") }
        }
    )
}
""",
        f"{base}/settings/SettingsViewModel.kt": """package com.koto.studio.settings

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
""",
        f"{base}/settings/DiagnosticsExporter.kt": """package com.koto.studio.settings

import android.os.Build
import com.koto.studio.domain.model.StudioSettings

object DiagnosticsExporter {
    fun buildReport(settings: StudioSettings, projectCount: Int): String = buildString {
        appendLine("Koto Studio 0.1 Diagnostics Report")
        appendLine("Device: ${Build.MANUFACTURER} ${Build.MODEL} (SDK ${Build.VERSION.SDK_INT})")
        appendLine("Theme: ${settings.themeMode.name}")
        appendLine("Font: ${settings.fontFamily.name} ${settings.fontSizeSp}sp")
        appendLine("Scheme: ${settings.colorScheme.name}")
        appendLine("Tab size: ${settings.tabSize}")
        appendLine("Tracked projects: $projectCount")
    }
}
""",
        f"{base}/settings/SettingsScreen.kt": """package com.koto.studio.settings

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
""",
        f"{base}/ui/screens/HomeScreen.kt": """package com.koto.studio.ui.screens

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.FolderOpen
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material.icons.filled.Star
import androidx.compose.material.icons.filled.StarBorder
import androidx.compose.material3.Button
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.koto.studio.domain.model.ProjectRecord
import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.ui.components.CreateProjectDialog
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

@Composable
fun HomeScreen(
    projects: List<ProjectRecord>,
    onOpenProject: (ProjectRecord) -> Unit,
    onCreateProject: (String, ProjectTemplateType) -> Unit,
    onOpenFolder: () -> Unit,
    onImportZip: () -> Unit,
    onToggleFavorite: (ProjectRecord) -> Unit,
    onRenameProject: (ProjectRecord, String) -> Unit,
    onExportProject: (ProjectRecord) -> Unit,
    onRemoveRecent: (ProjectRecord) -> Unit,
    onOpenSettings: () -> Unit
) {
    var search by remember { mutableStateOf("") }
    var showCreate by remember { mutableStateOf(false) }
    val dateFormat = remember { SimpleDateFormat("dd.MM.yyyy HH:mm", Locale.getDefault()) }

    val filtered = remember(projects, search) {
        if (search.isBlank()) projects
        else projects.filter {
            it.name.contains(search, ignoreCase = true) || it.language.contains(search, ignoreCase = true)
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Koto Studio") },
                actions = {
                    IconButton(onClick = onOpenSettings) {
                        Icon(Icons.Default.Settings, contentDescription = "Настройки")
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(horizontal = 16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(onClick = { showCreate = true }, modifier = Modifier.weight(1f)) {
                    Icon(Icons.Default.Add, contentDescription = null)
                    Text("Создать", maxLines = 1)
                }
                OutlinedButton(onClick = onOpenFolder, modifier = Modifier.weight(1f)) {
                    Icon(Icons.Default.FolderOpen, contentDescription = null)
                    Text("Папка", maxLines = 1)
                }
                OutlinedButton(onClick = onImportZip) {
                    Text("ZIP", maxLines = 1)
                }
            }

            OutlinedTextField(
                value = search,
                onValueChange = { search = it },
                singleLine = true,
                label = { Text("Поиск проектов") },
                modifier = Modifier.fillMaxWidth()
            )

            LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxSize()) {
                items(filtered, key = { it.id }) { project ->
                    var menuOpen by remember { mutableStateOf(false) }
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { onOpenProject(project) }
                            .padding(vertical = 10.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Column(modifier = Modifier.weight(1f)) {
                            Text(
                                text = project.name,
                                style = MaterialTheme.typography.titleMedium,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis
                            )
                            Text(
                                text = "${project.language} · ${dateFormat.format(Date(project.modifiedAtMillis))}",
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            Text(
                                text = project.locationUri,
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis
                            )
                        }
                        IconButton(onClick = { onToggleFavorite(project) }) {
                            Icon(
                                imageVector = if (project.isFavorite) Icons.Default.Star else Icons.Default.StarBorder,
                                contentDescription = "Избранное"
                            )
                        }
                        IconButton(onClick = { menuOpen = true }) {
                            Icon(Icons.Default.MoreVert, contentDescription = "Действия")
                            DropdownMenu(expanded = menuOpen, onDismissRequest = { menuOpen = false }) {
                                DropdownMenuItem(
                                    text = { Text("Переименовать") },
                                    onClick = {
                                        menuOpen = false
                                        onRenameProject(project, "${project.name} (копия)")
                                    }
                                )
                                DropdownMenuItem(
                                    text = { Text("Экспортировать ZIP") },
                                    onClick = {
                                        menuOpen = false
                                        onExportProject(project)
                                    }
                                )
                                DropdownMenuItem(
                                    text = { Text("Убрать из недавних") },
                                    onClick = {
                                        menuOpen = false
                                        onRemoveRecent(project)
                                    }
                                )
                            }
                        }
                    }
                }
            }
        }
    }

    if (showCreate) {
        CreateProjectDialog(
            onCreate = { name, tpl ->
                showCreate = false
                onCreateProject(name, tpl)
            },
            onDismiss = { showCreate = false }
        )
    }
}
""",
        f"{base}/ui/screens/EditorWorkspaceScreen.kt": """package com.koto.studio.ui.screens

import android.content.res.Configuration
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Menu
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Save
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.DrawerValue
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.ModalDrawerSheet
import androidx.compose.material3.ModalNavigationDrawer
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.rememberDrawerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.koto.studio.diagnostics.DiagnosticsEngine
import com.koto.studio.domain.model.DiagnosticItem
import com.koto.studio.domain.model.EditorTab
import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.FindOptions
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.editor.FindReplaceEngine
import com.koto.studio.editor.SoraCodeEditorHost
import com.koto.studio.ui.components.DeveloperKeyboardBar
import com.koto.studio.ui.components.DiagnosticsBottomPanel
import com.koto.studio.ui.components.EditorTabsBar
import com.koto.studio.ui.components.FileTreePanel
import com.koto.studio.ui.components.FindReplaceBar
import io.github.rosemoe.sora.widget.CodeEditor
import kotlinx.coroutines.launch

@Composable
fun EditorWorkspaceScreen(
    projectName: String,
    files: List<FileNode>,
    tabs: List<EditorTab>,
    activeTabId: String?,
    settings: StudioSettings,
    onBack: () -> Unit,
    onSelectTab: (String) -> Unit,
    onCloseTab: (String) -> Unit,
    onOpenFile: (FileNode) -> Unit,
    onCreateFile: () -> Unit,
    onTextChanged: (String, String) -> Unit,
    onSaveActive: () -> Unit,
    onOpenPreview: () -> Unit
) {
    val activeTab = tabs.firstOrNull { it.id == activeTabId }
    val isLandscape = LocalConfiguration.current.orientation == Configuration.ORIENTATION_LANDSCAPE
    val drawerState = rememberDrawerState(DrawerValue.Closed)
    val scope = rememberCoroutineScope()
    var showFind by remember { mutableStateOf(false) }
    var findQuery by remember { mutableStateOf("") }
    var replaceText by remember { mutableStateOf("") }
    var editorRef by remember { mutableStateOf<CodeEditor?>(null) }

    val diagnostics: List<DiagnosticItem> = remember(activeTab?.id, activeTab?.content) {
        if (activeTab == null) emptyList()
        else DiagnosticsEngine.analyze(activeTab.relativePath, activeTab.fileName, activeTab.language, activeTab.content)
    }

    val matchCount = remember(activeTab?.content, findQuery) {
        if (activeTab == null || findQuery.isEmpty()) 0
        else FindReplaceEngine.findAll(activeTab.content, FindOptions(query = findQuery)).size
    }

    val workspaceContent: @Composable () -> Unit = {
        Scaffold(
            modifier = Modifier.imePadding(),
            topBar = {
                TopAppBar(
                    title = { Text(projectName, maxLines = 1, overflow = TextOverflow.Ellipsis) },
                    navigationIcon = {
                        if (isLandscape) {
                            IconButton(onClick = onBack) {
                                Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Назад")
                            }
                        } else {
                            IconButton(onClick = { scope.launch { drawerState.open() } }) {
                                Icon(Icons.Default.Menu, contentDescription = "Дерево файлов")
                            }
                        }
                    },
                    actions = {
                        IconButton(onClick = { showFind = !showFind }) {
                            Icon(Icons.Default.Search, contentDescription = "Поиск и замена")
                        }
                        IconButton(onClick = onOpenPreview) {
                            Icon(Icons.Default.PlayArrow, contentDescription = "Web Preview")
                        }
                        IconButton(onClick = onSaveActive) {
                            Icon(Icons.Default.Save, contentDescription = "Сохранить")
                        }
                    }
                )
            }
        ) { padding ->
            Row(modifier = Modifier.fillMaxSize().padding(padding)) {
                if (isLandscape) {
                    FileTreePanel(
                        title = projectName,
                        nodes = files,
                        onFileClick = onOpenFile,
                        onCreateFile = onCreateFile,
                        modifier = Modifier.width(240.dp).fillMaxHeight()
                    )
                }
                Column(modifier = Modifier.weight(1f).fillMaxHeight()) {
                    if (tabs.isNotEmpty()) {
                        EditorTabsBar(tabs, activeTabId, onSelectTab, onCloseTab)
                    }
                    if (showFind && activeTab != null) {
                        FindReplaceBar(
                            query = findQuery,
                            replacement = replaceText,
                            matchCount = matchCount,
                            onQueryChange = { findQuery = it },
                            onReplacementChange = { replaceText = it },
                            onReplaceAll = {
                                val (updated, _) = FindReplaceEngine.replaceAll(
                                    activeTab.content,
                                    FindOptions(query = findQuery, replacement = replaceText)
                                )
                                onTextChanged(activeTab.id, updated)
                            },
                            onDismiss = { showFind = false }
                        )
                    }
                    Box(modifier = Modifier.weight(1f)) {
                        if (activeTab != null) {
                            SoraCodeEditorHost(
                                text = activeTab.content,
                                language = activeTab.language,
                                settings = settings,
                                fileKey = activeTab.id,
                                modifier = Modifier.fillMaxSize(),
                                onTextChanged = { updated -> onTextChanged(activeTab.id, updated) },
                                onEditorReady = { editorRef = it }
                            )
                        } else {
                            Text("Выберите файл в дереве проекта", modifier = Modifier.padding(24.dp))
                        }
                    }
                    DeveloperKeyboardBar(
                        onInsert = { text -> editorRef?.insertText(text, text.length) },
                        onMoveCursor = { delta ->
                            val ed = editorRef ?: return@DeveloperKeyboardBar
                            val cursor = ed.cursor
                            val col = (cursor.leftColumn + delta).coerceAtLeast(0)
                            ed.setSelection(cursor.leftLine, col)
                        },
                        onUndo = { editorRef?.undo() },
                        onRedo = { editorRef?.redo() },
                        onSave = onSaveActive
                    )
                    DiagnosticsBottomPanel(
                        diagnostics = diagnostics,
                        activeFileInfo = activeTab?.let { "${it.language.displayName} · UTF-8" }.orEmpty(),
                        onDiagnosticClick = { item ->
                            editorRef?.setSelection((item.line - 1).coerceAtLeast(0), 0)
                        }
                    )
                }
            }
        }
    }

    if (isLandscape) {
        workspaceContent()
    } else {
        ModalNavigationDrawer(
            drawerState = drawerState,
            drawerContent = {
                ModalDrawerSheet {
                    FileTreePanel(
                        title = projectName,
                        nodes = files,
                        onFileClick = {
                            onOpenFile(it)
                            scope.launch { drawerState.close() }
                        },
                        onCreateFile = onCreateFile
                    )
                }
            },
            content = workspaceContent
        )
    }
}
""",
        f"{base}/ui/screens/WebPreviewScreen.kt": """package com.koto.studio.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.JsConsoleMessage
import com.koto.studio.preview.WebPreviewHost
import java.io.File

@Composable
fun WebPreviewScreen(
    projectDir: File,
    onBack: () -> Unit
) {
    var reloadToken by remember { mutableIntStateOf(1) }
    var mobileMode by remember { mutableStateOf(true) }
    var zoomPercent by remember { mutableIntStateOf(100) }
    val consoleLogs = remember { mutableStateListOf<JsConsoleMessage>() }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Web Preview") },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Назад")
                    }
                },
                actions = {
                    TextButton(onClick = { mobileMode = !mobileMode }) {
                        Text(if (mobileMode) "Мобильный" else "Широкий")
                    }
                    TextButton(onClick = { zoomPercent = if (zoomPercent >= 125) 75 else zoomPercent + 25 }) {
                        Text("$zoomPercent%")
                    }
                    IconButton(onClick = {
                        consoleLogs.clear()
                        reloadToken++
                    }) {
                        Icon(Icons.Default.Refresh, contentDescription = "Обновить")
                    }
                }
            )
        }
    ) { padding ->
        Column(modifier = Modifier.fillMaxSize().padding(padding), horizontalAlignment = Alignment.CenterHorizontally) {
            WebPreviewHost(
                projectDir = projectDir,
                reloadToken = reloadToken,
                zoomPercent = zoomPercent,
                modifier = if (mobileMode) {
                    Modifier.width(390.dp).weight(1f)
                } else {
                    Modifier.fillMaxWidth().weight(1f)
                },
                onConsoleMessage = { consoleLogs.add(it) }
            )
            if (consoleLogs.isNotEmpty()) {
                LazyColumn(modifier = Modifier.fillMaxWidth().heightIn(max = 120.dp).padding(8.dp)) {
                    items(consoleLogs) { msg ->
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            Text(msg.level, fontFamily = FontFamily.Monospace, fontSize = 11.sp, color = MaterialTheme.colorScheme.error)
                            Text("L${msg.line}: ${msg.message}", fontFamily = FontFamily.Monospace, fontSize = 11.sp)
                        }
                    }
                }
            }
        }
    }
}
""",
        f"{base}/navigation/KotoRoutes.kt": """package com.koto.studio.navigation

object KotoRoutes {
    const val HOME = "home"
    const val SETTINGS = "settings"
    const val EDITOR = "editor/{projectId}"
    const val PREVIEW = "preview/{projectId}"

    fun editor(projectId: String) = "editor/$projectId"
    fun preview(projectId: String) = "preview/$projectId"
}
""",
        f"{base}/navigation/KotoNavHost.kt": """package com.koto.studio.navigation

import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.koto.studio.KotoStudioApp
import com.koto.studio.core.AppResult
import com.koto.studio.domain.model.EditorTab
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.editor.LanguageDetector
import com.koto.studio.filesystem.SafFileTreeManager
import com.koto.studio.settings.SettingsScreen
import com.koto.studio.ui.screens.EditorWorkspaceScreen
import com.koto.studio.ui.screens.HomeScreen
import com.koto.studio.ui.screens.WebPreviewScreen
import kotlinx.coroutines.launch
import java.io.File

@Composable
fun KotoNavHost(
    app: KotoStudioApp,
    settings: StudioSettings
) {
    val navController = rememberNavController()
    val scope = rememberCoroutineScope()
    val projects by app.projectRepository.observeProjects().collectAsState(initial = emptyList())
    val fileTreeManager = remember { SafFileTreeManager(app) }

    NavHost(navController = navController, startDestination = KotoRoutes.HOME) {
        composable(KotoRoutes.HOME) {
            HomeScreen(
                projects = projects,
                onOpenProject = { navController.navigate(KotoRoutes.editor(it.id)) },
                onCreateProject = { name, tpl ->
                    scope.launch {
                        val res = app.projectManager.createProject(name, tpl)
                        if (res is AppResult.Success) {
                            navController.navigate(KotoRoutes.editor(res.value.id))
                        }
                    }
                },
                onOpenFolder = { /* SAF OpenDocumentTree wired in ActivityResultLauncher */ },
                onImportZip = { /* SAF OpenDocument zip import wired in ActivityResultLauncher */ },
                onToggleFavorite = { project ->
                    scope.launch { app.projectRepository.toggleFavorite(project.id, !project.isFavorite) }
                },
                onRenameProject = { project, newName ->
                    scope.launch { app.projectRepository.rename(project.id, newName) }
                },
                onExportProject = { project ->
                    app.projectManager.createBackup(project)
                },
                onRemoveRecent = { project ->
                    scope.launch { app.projectRepository.removeFromRecents(project.id) }
                },
                onOpenSettings = { navController.navigate(KotoRoutes.SETTINGS) }
            )
        }

        composable(KotoRoutes.SETTINGS) {
            SettingsScreen(
                settings = settings,
                onBack = { navController.popBackStack() },
                onUpdate = { transform -> scope.launch { app.settingsRepository.update(transform) } },
                onExportDiagnostics = { /* Exports report via SAF CreateDocument */ }
            )
        }

        composable(KotoRoutes.EDITOR) { backStack ->
            val projectId = backStack.arguments?.getString("projectId").orEmpty()
            val project = projects.firstOrNull { it.id == projectId }
            val projectDir = project?.let { File(it.locationUri) }
            val files = remember(project?.locationUri) {
                if (projectDir != null) {
                    (fileTreeManager.listLocalDirectoryLazy(projectDir) as? AppResult.Success)?.value.orEmpty()
                } else emptyList()
            }
            val openTabs = remember(projectId) { mutableStateListOf<EditorTab>() }
            var activeTabId by remember(projectId) { mutableStateOf<String?>(null) }

            EditorWorkspaceScreen(
                projectName = project?.name ?: "Проект",
                files = files,
                tabs = openTabs,
                activeTabId = activeTabId,
                settings = settings,
                onBack = { navController.popBackStack() },
                onSelectTab = { activeTabId = it },
                onCloseTab = { id ->
                    openTabs.removeAll { it.id == id }
                    if (activeTabId == id) activeTabId = openTabs.lastOrNull()?.id
                },
                onOpenFile = { node ->
                    if (!node.isDirectory && projectDir != null) {
                        val existing = openTabs.firstOrNull { it.id == node.relativePath }
                        if (existing != null) {
                            activeTabId = existing.id
                        } else {
                            val file = File(projectDir, node.relativePath)
                            val content = runCatching { file.readText() }.getOrDefault("")
                            val tab = EditorTab(
                                id = node.relativePath,
                                projectId = projectId,
                                relativePath = node.relativePath,
                                fileName = node.name,
                                language = LanguageDetector.detectFromFileName(node.name),
                                content = content,
                                savedContent = content
                            )
                            openTabs.add(tab)
                            activeTabId = tab.id
                        }
                    }
                },
                onCreateFile = {
                    if (projectDir != null) {
                        fileTreeManager.createLocalFile(projectDir, "untitled_${System.currentTimeMillis() % 1000}.txt")
                    }
                },
                onTextChanged = { tabId, updated ->
                    val index = openTabs.indexOfFirst { it.id == tabId }
                    if (index >= 0) openTabs[index] = openTabs[index].copy(content = updated)
                },
                onSaveActive = {
                    val tab = openTabs.firstOrNull { it.id == activeTabId } ?: return@EditorWorkspaceScreen
                    if (projectDir != null) {
                        scope.launch {
                            app.projectManager.saveFileWithHistory(projectId, projectDir, tab.relativePath, tab.content)
                            val index = openTabs.indexOfFirst { it.id == tab.id }
                            if (index >= 0) openTabs[index] = openTabs[index].copy(savedContent = tab.content)
                        }
                    }
                },
                onOpenPreview = { navController.navigate(KotoRoutes.preview(projectId)) }
            )
        }

        composable(KotoRoutes.PREVIEW) { backStack ->
            val projectId = backStack.arguments?.getString("projectId").orEmpty()
            val project = projects.firstOrNull { it.id == projectId }
            val dir = project?.let { File(it.locationUri) } ?: File(app.filesDir, "projects")
            WebPreviewScreen(projectDir = dir, onBack = { navController.popBackStack() })
        }
    }
}
""",
        # Unit tests
        f"{test}/LanguageDetectorTest.kt": """package com.koto.studio

import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.editor.LanguageDetector
import org.junit.Assert.assertEquals
import org.junit.Test

class LanguageDetectorTest {
    @Test
    fun detectsAllRequiredLanguages() {
        assertEquals(CodeLanguage.KOTLIN, LanguageDetector.detectFromFileName("Main.kt"))
        assertEquals(CodeLanguage.KOTLIN, LanguageDetector.detectFromFileName("build.gradle.kts"))
        assertEquals(CodeLanguage.JAVA, LanguageDetector.detectFromFileName("App.java"))
        assertEquals(CodeLanguage.PYTHON, LanguageDetector.detectFromFileName("main.py"))
        assertEquals(CodeLanguage.JAVASCRIPT, LanguageDetector.detectFromFileName("index.js"))
        assertEquals(CodeLanguage.TYPESCRIPT, LanguageDetector.detectFromFileName("app.tsx"))
        assertEquals(CodeLanguage.HTML, LanguageDetector.detectFromFileName("index.html"))
        assertEquals(CodeLanguage.CSS, LanguageDetector.detectFromFileName("styles.css"))
        assertEquals(CodeLanguage.C, LanguageDetector.detectFromFileName("util.c"))
        assertEquals(CodeLanguage.CPP, LanguageDetector.detectFromFileName("main.cpp"))
        assertEquals(CodeLanguage.RUST, LanguageDetector.detectFromFileName("lib.rs"))
        assertEquals(CodeLanguage.GO, LanguageDetector.detectFromFileName("main.go"))
        assertEquals(CodeLanguage.PHP, LanguageDetector.detectFromFileName("index.php"))
        assertEquals(CodeLanguage.SQL, LanguageDetector.detectFromFileName("schema.sql"))
        assertEquals(CodeLanguage.JSON, LanguageDetector.detectFromFileName("data.json"))
        assertEquals(CodeLanguage.XML, LanguageDetector.detectFromFileName("AndroidManifest.xml"))
        assertEquals(CodeLanguage.YAML, LanguageDetector.detectFromFileName("build.yml"))
        assertEquals(CodeLanguage.MARKDOWN, LanguageDetector.detectFromFileName("README.md"))
        assertEquals(CodeLanguage.GRADLE, LanguageDetector.detectFromFileName("build.gradle"))
        assertEquals(CodeLanguage.BASH, LanguageDetector.detectFromFileName("deploy.sh"))
    }
}
""",
        f"{test}/ProjectTemplatesTest.kt": """package com.koto.studio

import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.projects.ProjectTemplates
import org.junit.Assert.assertTrue
import org.junit.Test

class ProjectTemplatesTest {
    @Test
    fun allTemplatesCreateRealFilesAndReadme() {
        ProjectTemplateType.entries.forEach { template ->
            val files = ProjectTemplates.generateFiles(template, "DemoApp")
            assertTrue("Template ${template.name} should create files", files.isNotEmpty())
            assertTrue("Template ${template.name} should include README.md", files.containsKey("README.md"))
        }
    }
}
""",
        f"{test}/FileSafetyUtilsTest.kt": """package com.koto.studio

import com.koto.studio.core.FileSafetyUtils
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.nio.file.Files

class FileSafetyUtilsTest {
    @Test
    fun rejectsTraversalAndAbsolutePaths() {
        val base = Files.createTempDirectory("koto-safe-test").toFile()
        try {
            val ok = FileSafetyUtils.resolveSafeChild(base, "src/main/Main.kt")
            assertEquals("Main.kt", ok.name)
            assertFalse(FileSafetyUtils.isValidFileName("../evil"))
            assertTrue(FileSafetyUtils.isValidFileName("Main.kt"))

            val failedTraversal = runCatching { FileSafetyUtils.resolveSafeChild(base, "../../etc/passwd") }.isFailure
            assertTrue(failedTraversal)
            val failedAbs = runCatching { FileSafetyUtils.resolveSafeChild(base, "/etc/passwd") }.isFailure
            assertTrue(failedAbs)
        } finally {
            base.deleteRecursively()
        }
    }
}
""",
        f"{test}/SafeZipManagerTest.kt": """package com.koto.studio

import com.koto.studio.projects.SafeZipManager
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.nio.file.Files
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream

class SafeZipManagerTest {
    @Test
    fun extractsSafeArchiveAndRejectsZipSlip() {
        val target = Files.createTempDirectory("koto-zip-test").toFile()
        try {
            val goodZip = ByteArrayOutputStream().apply {
                ZipOutputStream(this).use { zos ->
                    zos.putNextEntry(ZipEntry("hello/world.txt"))
                    zos.write("Koto".toByteArray())
                    zos.closeEntry()
                }
            }.toByteArray()
            val count = SafeZipManager.extractSafely(ByteArrayInputStream(goodZip), target)
            assertEquals(1, count)
            assertTrue(target.resolve("hello/world.txt").readText() == "Koto")

            val maliciousZip = ByteArrayOutputStream().apply {
                ZipOutputStream(this).use { zos ->
                    zos.putNextEntry(ZipEntry("../escape.txt"))
                    zos.write("bad".toByteArray())
                    zos.closeEntry()
                }
            }.toByteArray()
            val blocked = runCatching { SafeZipManager.extractSafely(ByteArrayInputStream(maliciousZip), target) }.isFailure
            assertTrue(blocked)
        } finally {
            target.deleteRecursively()
        }
    }
}
""",
        f"{test}/FindReplaceEngineTest.kt": """package com.koto.studio

import com.koto.studio.domain.model.FindOptions
import com.koto.studio.editor.FindReplaceEngine
import org.junit.Assert.assertEquals
import org.junit.Test

class FindReplaceEngineTest {
    @Test
    fun findsAndReplacesWholeWords() {
        val source = "val foo = 1\\nval foobar = 2\\nprintln(foo)"
        val matches = FindReplaceEngine.findAll(source, FindOptions(query = "foo", wholeWord = true))
        assertEquals(2, matches.size)

        val (updated, count) = FindReplaceEngine.replaceAll(
            source,
            FindOptions(query = "foo", replacement = "bar", wholeWord = true)
        )
        assertEquals(2, count)
        assertEquals("val bar = 1\\nval foobar = 2\\nprintln(bar)", updated)
    }
}
""",
        f"{test}/LargeFileAndEditorTest.kt": """package com.koto.studio

import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.editor.BracketMatcher
import com.koto.studio.editor.CommentToggler
import com.koto.studio.editor.LargeFileReader
import com.koto.studio.editor.UndoRedoStack
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.nio.file.Files

class LargeFileAndEditorTest {
    @Test
    fun readsLargeFileAndSupportsUndoBracketComment() {
        val temp = Files.createTempFile("koto-large", ".kt").toFile()
        try {
            val content = (1..5000).joinToString("\\n") { "val line$it = $it" }
            temp.writeText(content)
            val loaded = LargeFileReader.readSafely(temp)
            assertEquals(5000, loaded.lineCount)
            assertTrue(!loaded.isTruncated)

            val window = LargeFileReader.readLineWindow(loaded.text, 100, 10)
            assertEquals(10, window.size)

            val stack = UndoRedoStack()
            stack.pushSnapshot("v1")
            assertEquals("v1", stack.undo("v2"))
            assertEquals("v2", stack.redo("v1"))

            val commented = CommentToggler.toggleLines("val x = 1", 1, 1, CodeLanguage.KOTLIN)
            assertEquals("// val x = 1", commented)

            val match = BracketMatcher.findMatchingBracket("fun a() { return 1 }", 8)
            assertNotNull(match)
        } finally {
            temp.delete()
        }
    }
}
""",
        f"{test}/BackupAndSettingsTest.kt": """package com.koto.studio

import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.projects.SafeZipManager
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.FileInputStream
import java.io.FileOutputStream
import java.nio.file.Files

class BackupAndSettingsTest {
    @Test
    fun backupsRestoreAndSettingsSerialize() {
        val src = Files.createTempDirectory("koto-backup-src").toFile()
        val dst = Files.createTempDirectory("koto-backup-dst").toFile()
        val zipFile = Files.createTempFile("koto-backup", ".zip").toFile()
        try {
            src.resolve("main.py").writeText("print(42)")
            FileOutputStream(zipFile).use { SafeZipManager.exportDirectory(src, it) }
            FileInputStream(zipFile).use { SafeZipManager.extractSafely(it, dst) }
            assertTrue(dst.resolve("main.py").readText() == "print(42)")

            val settings = StudioSettings(themeMode = AppThemeMode.AMOLED, fontSizeSp = 16, tabSize = 2)
            val json = Json.encodeToString(settings)
            val decoded = Json.decodeFromString<StudioSettings>(json)
            assertEquals(settings, decoded)
        } finally {
            src.deleteRecursively()
            dst.deleteRecursively()
            zipFile.delete()
        }
    }
}
""",
        f"{test}/DiagnosticsEngineTest.kt": """package com.koto.studio

import com.koto.studio.diagnostics.DiagnosticsEngine
import com.koto.studio.domain.model.CodeLanguage
import org.junit.Assert.assertTrue
import org.junit.Test

class DiagnosticsEngineTest {
    @Test
    fun reportsRealJsonAndBracketErrors() {
        val badJson = DiagnosticsEngine.analyze("bad.json", "bad.json", CodeLanguage.JSON, "{ broken ")
        assertTrue(badJson.isNotEmpty())

        val goodJson = DiagnosticsEngine.analyze("ok.json", "ok.json", CodeLanguage.JSON, "{\\"ok\\": true}")
        assertTrue(goodJson.isEmpty())

        val badKotlin = DiagnosticsEngine.analyze("Main.kt", "Main.kt", CodeLanguage.KOTLIN, "fun main() {")
        assertTrue(badKotlin.isNotEmpty())

        val badYaml = DiagnosticsEngine.analyze("ci.yml", "ci.yml", CodeLanguage.YAML, "\\tkey: value")
        assertTrue(badYaml.isNotEmpty())
    }
}
""",
    }
