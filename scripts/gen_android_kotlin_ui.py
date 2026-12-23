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
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.CreateNewFolder
import androidx.compose.material.icons.filled.Description
import androidx.compose.material.icons.filled.Folder
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.FileNode

private data class FlatTreeRow(val node: FileNode, val depth: Int)

@Composable
fun FileTreePanel(
    title: String,
    nodes: List<FileNode>,
    activeRelativePath: String? = null,
    onFileClick: (FileNode) -> Unit,
    onCreateFile: (String) -> Unit,
    onCreateFolder: (String) -> Unit = {},
    onRenameNode: (FileNode, String) -> Unit = { _, _ -> },
    onCopyNode: (FileNode, String) -> Unit = { _, _ -> },
    onMoveNode: (FileNode, String) -> Unit = { _, _ -> },
    onDeleteNode: (FileNode) -> Unit = {},
    modifier: Modifier = Modifier
) {
    var expandedPaths by remember { mutableStateOf(setOf<String>()) }
    var showCreateFileDialog by remember { mutableStateOf(false) }
    var showCreateFolderDialog by remember { mutableStateOf(false) }
    var targetParentPath by remember { mutableStateOf("") }
    var renameTarget by remember { mutableStateOf<FileNode?>(null) }
    var copyTarget by remember { mutableStateOf<FileNode?>(null) }
    var moveTarget by remember { mutableStateOf<FileNode?>(null) }
    var deleteTarget by remember { mutableStateOf<FileNode?>(null) }

    val flatRows = remember(nodes, expandedPaths) {
        buildList {
            fun walk(items: List<FileNode>, depth: Int) {
                items.sortedWith(compareBy<FileNode> { !it.isDirectory }.thenBy { it.name.lowercase() })
                    .forEach { item ->
                        add(FlatTreeRow(item, depth))
                        if (item.isDirectory && (item.relativePath in expandedPaths || depth == 0)) {
                            walk(item.children, depth + 1)
                        }
                    }
            }
            walk(nodes, 0)
        }
    }

    Column(modifier = modifier.padding(10.dp)) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = title,
                style = MaterialTheme.typography.titleMedium,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.weight(1f)
            )
            IconButton(onClick = {
                targetParentPath = ""
                showCreateFileDialog = true
            }) {
                Icon(Icons.Default.Add, contentDescription = "Создать файл")
            }
            IconButton(onClick = {
                targetParentPath = ""
                showCreateFolderDialog = true
            }) {
                Icon(Icons.Default.CreateNewFolder, contentDescription = "Создать папку")
            }
        }

        if (flatRows.isEmpty()) {
            Text(
                text = "Папка проекта пуста. Создайте первый файл.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(8.dp)
            )
        } else {
            LazyColumn(modifier = Modifier.fillMaxWidth()) {
                items(flatRows, key = { it.node.id }) { row ->
                    val node = row.node
                    var menuOpen by remember { mutableStateOf(false) }
                    val isActive = node.relativePath == activeRelativePath

                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable {
                                if (node.isDirectory) {
                                    expandedPaths = if (node.relativePath in expandedPaths) {
                                        expandedPaths - node.relativePath
                                    } else {
                                        expandedPaths + node.relativePath
                                    }
                                } else {
                                    onFileClick(node)
                                }
                            }
                            .padding(vertical = 6.dp, horizontal = 4.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Spacer(Modifier.width((row.depth * 14).dp))
                        Icon(
                            imageVector = if (node.isDirectory) Icons.Default.Folder else Icons.Default.Description,
                            contentDescription = null,
                            modifier = Modifier.size(18.dp),
                            tint = if (isActive) MaterialTheme.colorScheme.primary
                            else MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Spacer(Modifier.width(8.dp))
                        Text(
                            text = node.name,
                            modifier = Modifier.weight(1f),
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            fontSize = 13.sp,
                            color = if (isActive) MaterialTheme.colorScheme.primary
                            else MaterialTheme.colorScheme.onSurface
                        )
                        IconButton(
                            onClick = { menuOpen = true },
                            modifier = Modifier.size(28.dp)
                        ) {
                            Icon(
                                Icons.Default.MoreVert,
                                contentDescription = "Действия с ${node.name}",
                                modifier = Modifier.size(16.dp)
                            )
                            DropdownMenu(expanded = menuOpen, onDismissRequest = { menuOpen = false }) {
                                if (node.isDirectory) {
                                    DropdownMenuItem(
                                        text = { Text("Создать файл здесь") },
                                        onClick = {
                                            menuOpen = false
                                            targetParentPath = node.relativePath
                                            showCreateFileDialog = true
                                        }
                                    )
                                    DropdownMenuItem(
                                        text = { Text("Создать папку здесь") },
                                        onClick = {
                                            menuOpen = false
                                            targetParentPath = node.relativePath
                                            showCreateFolderDialog = true
                                        }
                                    )
                                }
                                DropdownMenuItem(
                                    text = { Text("Переименовать") },
                                    onClick = {
                                        menuOpen = false
                                        renameTarget = node
                                    }
                                )
                                DropdownMenuItem(
                                    text = { Text("Копировать") },
                                    onClick = {
                                        menuOpen = false
                                        copyTarget = node
                                    }
                                )
                                DropdownMenuItem(
                                    text = { Text("Переместить") },
                                    onClick = {
                                        menuOpen = false
                                        moveTarget = node
                                    }
                                )
                                DropdownMenuItem(
                                    text = { Text("Удалить") },
                                    onClick = {
                                        menuOpen = false
                                        deleteTarget = node
                                    }
                                )
                            }
                        }
                    }
                }
            }
        }
    }

    if (showCreateFileDialog) {
        TextInputDialog(
            title = "Новый файл",
            label = "Имя и расширение (напр. utils.py)",
            initial = if (targetParentPath.isEmpty()) "script.py" else "$targetParentPath/script.py",
            confirmLabel = "Создать",
            onConfirm = { value ->
                showCreateFileDialog = false
                if (value.isNotBlank()) onCreateFile(value.trim())
            },
            onDismiss = { showCreateFileDialog = false }
        )
    }

    if (showCreateFolderDialog) {
        TextInputDialog(
            title = "Новая папка",
            label = "Путь папки (напр. src/utils)",
            initial = if (targetParentPath.isEmpty()) "utils" else "$targetParentPath/utils",
            confirmLabel = "Создать",
            onConfirm = { value ->
                showCreateFolderDialog = false
                if (value.isNotBlank()) onCreateFolder(value.trim())
            },
            onDismiss = { showCreateFolderDialog = false }
        )
    }

    renameTarget?.let { node ->
        TextInputDialog(
            title = "Переименовать",
            label = "Новое имя",
            initial = node.name,
            confirmLabel = "Сохранить",
            onConfirm = { value ->
                renameTarget = null
                if (value.isNotBlank()) onRenameNode(node, value.trim())
            },
            onDismiss = { renameTarget = null }
        )
    }

    copyTarget?.let { node ->
        val defaultCopy = node.relativePath + ".copy"
        TextInputDialog(
            title = "Копировать",
            label = "Относительный путь копии",
            initial = defaultCopy,
            confirmLabel = "Копировать",
            onConfirm = { value ->
                copyTarget = null
                if (value.isNotBlank()) onCopyNode(node, value.trim())
            },
            onDismiss = { copyTarget = null }
        )
    }

    moveTarget?.let { node ->
        TextInputDialog(
            title = "Переместить",
            label = "Целевая папка (пусто = корень)",
            initial = "",
            confirmLabel = "Переместить",
            onConfirm = { value ->
                moveTarget = null
                onMoveNode(node, value.trim())
            },
            onDismiss = { moveTarget = null }
        )
    }

    deleteTarget?.let { node ->
        AlertDialog(
            onDismissRequest = { deleteTarget = null },
            title = { Text("Удалить ${node.name}?") },
            text = {
                Text(
                    if (node.isDirectory) "Папка и всё её содержимое будут удалены с устройства."
                    else "Файл «${node.relativePath}» будет удалён."
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    deleteTarget = null
                    onDeleteNode(node)
                }) { Text("Удалить", color = MaterialTheme.colorScheme.error) }
            },
            dismissButton = {
                TextButton(onClick = { deleteTarget = null }) { Text("Отмена") }
            }
        )
    }
}

@Composable
private fun TextInputDialog(
    title: String,
    label: String,
    initial: String,
    confirmLabel: String,
    onConfirm: (String) -> Unit,
    onDismiss: () -> Unit
) {
    var value by remember { mutableStateOf(initial) }
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(title) },
        text = {
            OutlinedTextField(
                value = value,
                onValueChange = { value = it },
                singleLine = true,
                label = { Text(label) },
                modifier = Modifier.fillMaxWidth()
            )
        },
        confirmButton = {
            TextButton(onClick = { onConfirm(value) }) { Text(confirmLabel) }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) { Text("Отмена") }
        }
    )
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
    fun buildReport(
        settings: StudioSettings,
        projectCount: Int,
        pythonInfo: String = "Python 3.12 (Chaquopy 17.2)"
    ): String = buildString {
        appendLine("Koto Studio 0.2 Diagnostics Report")
        appendLine("Device: ${Build.MANUFACTURER} ${Build.MODEL} (SDK ${Build.VERSION.SDK_INT})")
        appendLine("Runtime: $pythonInfo")
        appendLine("Theme: ${settings.themeMode.name}")
        appendLine("Font: ${settings.fontFamily.name} ${settings.fontSizeSp}sp")
        appendLine("Scheme: ${settings.colorScheme.name}")
        appendLine("Tab size: ${settings.tabSize}")
        appendLine("Restore tabs: ${settings.restoreTabsOnLaunch}")
        appendLine("Auto-close pairs: ${settings.autoClosePairs}")
        appendLine("Tracked projects: $projectCount")
    }
}
""",
        f"{base}/settings/SettingsScreen.kt": """package com.koto.studio.settings

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Slider
import androidx.compose.material3.Surface
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.EditorFontFamily
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.domain.model.SyntaxColorScheme

@Composable
fun SettingsScreen(
    settings: StudioSettings,
    pythonInfo: String = "Python 3.12 (Chaquopy 17.2.0 ARM64)",
    onBack: () -> Unit,
    onUpdate: ((StudioSettings) -> StudioSettings) -> Unit,
    onExportDiagnostics: () -> Unit
) {
    Scaffold(
        modifier = Modifier.imePadding(),
        topBar = {
            TopAppBar(
                title = { Text("Настройки", maxLines = 1, overflow = TextOverflow.Ellipsis) },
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
                .navigationBarsPadding()
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 16.dp, vertical = 12.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp)
        ) {
            SettingsCard(title = "Внешний вид") {
                Text("Тема интерфейса", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                FlowRow(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    AppThemeMode.entries.forEach { mode ->
                        SelectableOptionTile(
                            label = mode.displayName,
                            selected = settings.themeMode == mode,
                            onClick = { onUpdate { it.copy(themeMode = mode) } }
                        )
                    }
                }

                Spacer(Modifier.height(4.dp))
                Text("Цветовая схема редактора (TextMate)", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                FlowRow(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    SyntaxColorScheme.entries.forEach { scheme ->
                        SelectableOptionTile(
                            label = scheme.displayName,
                            selected = settings.colorScheme == scheme,
                            onClick = { onUpdate { it.copy(colorScheme = scheme) } }
                        )
                    }
                }
            }

            SettingsCard(title = "Редактор кода") {
                Text("Шрифт", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                FlowRow(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    EditorFontFamily.entries.forEach { family ->
                        SelectableOptionTile(
                            label = family.displayName,
                            selected = settings.fontFamily == family,
                            onClick = { onUpdate { it.copy(fontFamily = family) } }
                        )
                    }
                }

                SliderSettingRow(
                    label = "Размер шрифта",
                    valueText = "${settings.fontSizeSp} sp",
                    value = settings.fontSizeSp.toFloat(),
                    range = 10f..26f,
                    steps = 15,
                    onValueChange = { v -> onUpdate { it.copy(fontSizeSp = v.toInt()) } }
                )

                SliderSettingRow(
                    label = "Размер табуляции",
                    valueText = "${settings.tabSize} пробелов",
                    value = settings.tabSize.toFloat(),
                    range = 2f..8f,
                    steps = 5,
                    onValueChange = { v -> onUpdate { it.copy(tabSize = v.toInt()) } }
                )

                SwitchRow("Автоматические отступы", settings.autoIndent) { v -> onUpdate { it.copy(autoIndent = v) } }
                SwitchRow("Автозакрытие скобок и кавычек", settings.autoClosePairs) { v -> onUpdate { it.copy(autoClosePairs = v) } }
                SwitchRow("Автосохранение", settings.autoSave) { v -> onUpdate { it.copy(autoSave = v) } }
                SwitchRow("Перенос длинных строк", settings.wordWrap) { v -> onUpdate { it.copy(wordWrap = v) } }
                SwitchRow("Нумерация строк", settings.showLineNumbers) { v -> onUpdate { it.copy(showLineNumbers = v) } }
                SwitchRow("Подсветка текущей строки", settings.highlightCurrentLine) { v -> onUpdate { it.copy(highlightCurrentLine = v) } }
                SwitchRow("Восстанавливать вкладки при открытии", settings.restoreTabsOnLaunch) { v -> onUpdate { it.copy(restoreTabsOnLaunch = v) } }
            }

            SettingsCard(title = "Среда исполнения Python") {
                Text(
                    text = pythonInfo,
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurface
                )
                Text(
                    text = "Встроенные в APK пакеты (офлайн): requests, rich, sympy. Pure-Python пакеты устанавливаются в реальном времени через вкладку Packages (PyPI) в изолированный .koto-venv проекта. Нативные ARM64 пакеты (numpy, pillow, matplotlib) подключаются на этапе сборки Gradle (Chaquopy).",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }

            Button(
                onClick = onExportDiagnostics,
                modifier = Modifier.fillMaxWidth()
            ) {
                Text("Экспорт отчёта диагностики")
            }
            Spacer(Modifier.height(12.dp))
        }
    }
}

@Composable
private fun SettingsCard(
    title: String,
    content: @Composable () -> Unit
) {
    Surface(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(14.dp),
        color = MaterialTheme.colorScheme.surface,
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline)
    ) {
        Column(
            modifier = Modifier.fillMaxWidth().padding(14.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            Text(
                text = title,
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.SemiBold,
                color = MaterialTheme.colorScheme.onSurface
            )
            content()
        }
    }
}

@Composable
private fun SelectableOptionTile(
    label: String,
    selected: Boolean,
    onClick: () -> Unit
) {
    Surface(
        shape = RoundedCornerShape(10.dp),
        color = if (selected) MaterialTheme.colorScheme.primary.copy(alpha = 0.14f)
        else MaterialTheme.colorScheme.surfaceVariant,
        border = BorderStroke(
            width = if (selected) 1.5.dp else 1.dp,
            color = if (selected) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.outline
        ),
        modifier = Modifier
            .widthIn(min = 96.dp)
            .clickable(onClick = onClick)
    ) {
        Text(
            text = label,
            style = MaterialTheme.typography.bodyMedium,
            fontWeight = if (selected) FontWeight.SemiBold else FontWeight.Normal,
            color = if (selected) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurface,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
            modifier = Modifier.padding(horizontal = 12.dp, vertical = 10.dp)
        )
    }
}

@Composable
private fun SliderSettingRow(
    label: String,
    valueText: String,
    value: Float,
    range: ClosedFloatingPointRange<Float>,
    steps: Int,
    onValueChange: (Float) -> Unit
) {
    Column(modifier = Modifier.fillMaxWidth()) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(label, style = MaterialTheme.typography.bodyMedium, modifier = Modifier.weight(1f))
            Text(valueText, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.primary)
        }
        Slider(value = value, onValueChange = onValueChange, valueRange = range, steps = steps)
    }
}

@Composable
private fun SwitchRow(label: String, checked: Boolean, onCheckedChange: (Boolean) -> Unit) {
    Row(
        modifier = Modifier.fillMaxWidth().padding(vertical = 2.dp),
        horizontalArrangement = Arrangement.spacedBy(12.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(
            text = label,
            style = MaterialTheme.typography.bodyMedium,
            modifier = Modifier.weight(1f),
            maxLines = 2,
            overflow = TextOverflow.Ellipsis
        )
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
    var renameTarget by remember { mutableStateOf<ProjectRecord?>(null) }
    var renameInput by remember { mutableStateOf("") }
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
                                        renameInput = project.name
                                        renameTarget = project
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

    renameTarget?.let { target ->
        androidx.compose.material3.AlertDialog(
            onDismissRequest = { renameTarget = null },
            title = { Text("Переименовать проект") },
            text = {
                OutlinedTextField(
                    value = renameInput,
                    onValueChange = { renameInput = it },
                    singleLine = true,
                    label = { Text("Новое название") },
                    modifier = Modifier.fillMaxWidth()
                )
            },
            confirmButton = {
                androidx.compose.material3.TextButton(
                    enabled = renameInput.isNotBlank(),
                    onClick = {
                        renameTarget = null
                        onRenameProject(target, renameInput.trim())
                    }
                ) { Text("Сохранить") }
            },
            dismissButton = {
                androidx.compose.material3.TextButton(onClick = { renameTarget = null }) { Text("Отмена") }
            }
        )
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
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Menu
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Save
import androidx.compose.material.icons.filled.Stop
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.DrawerValue
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalDrawerSheet
import androidx.compose.material3.ModalNavigationDrawer
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.rememberDrawerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.koto.studio.diagnostics.DiagnosticsEngine
import com.koto.studio.domain.model.ConsoleEntry
import com.koto.studio.domain.model.DiagnosticItem
import com.koto.studio.domain.model.EditorTab
import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.FindOptions
import com.koto.studio.domain.model.InstalledPackageRecord
import com.koto.studio.domain.model.PackageOperationState
import com.koto.studio.domain.model.PyPiPackageInfo
import com.koto.studio.domain.model.RunConfiguration
import com.koto.studio.domain.model.RunState
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.editor.FindReplaceEngine
import com.koto.studio.editor.SoraCodeEditorHost
import com.koto.studio.ui.components.BottomPanelTab
import com.koto.studio.ui.components.DeveloperKeyboardBar
import com.koto.studio.ui.components.EditorTabsBar
import com.koto.studio.ui.components.FileTreePanel
import com.koto.studio.ui.components.FindReplaceBar
import com.koto.studio.ui.components.IdeBottomPanel
import io.github.rosemoe.sora.widget.CodeEditor
import kotlinx.coroutines.launch

@Composable
fun EditorWorkspaceScreen(
    projectName: String,
    files: List<FileNode>,
    tabs: List<EditorTab>,
    activeTabId: String?,
    settings: StudioSettings,
    runConfig: RunConfiguration,
    runState: RunState,
    consoleEntries: List<ConsoleEntry>,
    pendingPrompt: String?,
    selectedBottomTab: BottomPanelTab,
    bottomPanelExpanded: Boolean,
    installedPackages: List<InstalledPackageRecord>,
    searchedPackage: PyPiPackageInfo?,
    packageOp: PackageOperationState,
    errorMessage: String? = null,
    onDismissError: () -> Unit = {},
    onBack: () -> Unit,
    onSelectTab: (String) -> Unit,
    onCloseTab: (String) -> Unit,
    onOpenFile: (FileNode) -> Unit,
    onCreateFile: (String) -> Unit,
    onCreateFolder: (String) -> Unit,
    onRenameNode: (FileNode, String) -> Unit,
    onCopyNode: (FileNode, String) -> Unit,
    onMoveNode: (FileNode, String) -> Unit,
    onDeleteNode: (FileNode) -> Unit,
    onTextChanged: (String, String) -> Unit,
    onCursorChanged: (String, Int, Int) -> Unit,
    onSaveActive: () -> Unit,
    onRun: () -> Unit,
    onStop: () -> Unit,
    onRestart: () -> Unit,
    onUpdateRunConfig: (RunConfiguration) -> Unit,
    onSelectBottomTab: (BottomPanelTab) -> Unit,
    onToggleBottomPanel: () -> Unit,
    onSubmitInput: (String) -> Unit,
    onClearConsole: () -> Unit,
    onSearchPackage: (String) -> Unit,
    onInstallPackage: (String, String?) -> Unit,
    onUninstallPackage: (String) -> Unit,
    onInstallRequirements: () -> Unit
) {
    val activeTab = tabs.firstOrNull { it.id == activeTabId }
    val isLandscape = LocalConfiguration.current.orientation == Configuration.ORIENTATION_LANDSCAPE
    val drawerState = rememberDrawerState(DrawerValue.Closed)
    val scope = rememberCoroutineScope()
    var showFind by remember { mutableStateOf(false) }
    var showGoToLine by remember { mutableStateOf(false) }
    var showRunConfig by remember { mutableStateOf(false) }
    var showOverflow by remember { mutableStateOf(false) }
    var showCreateFirstFile by remember { mutableStateOf(false) }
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

    val isRunning = runState == RunState.RUNNING || runState == RunState.WAITING_FOR_INPUT || runState == RunState.STARTING
    val runtimeStatusLine = remember(activeTab, runConfig) {
        val lang = activeTab?.language?.displayName ?: "Нет файла"
        val cursor = activeTab?.let { "Стр ${it.cursorLine}:${it.cursorColumn}" } ?: ""
        listOf(lang, cursor, "UTF-8", runConfig.entryRelativePath.ifBlank { "" })
            .filter { it.isNotBlank() }
            .joinToString(" · ")
    }

    val workspaceContent: @Composable () -> Unit = {
        Scaffold(
            modifier = Modifier.imePadding(),
            topBar = {
                TopAppBar(
                    title = {
                        Text(projectName, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    },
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
                        if (isRunning) {
                            IconButton(onClick = onStop) {
                                Icon(Icons.Default.Stop, contentDescription = "Остановить")
                            }
                        } else {
                            IconButton(onClick = onRun) {
                                Icon(Icons.Default.PlayArrow, contentDescription = "Запустить")
                            }
                        }
                        IconButton(onClick = onSaveActive) {
                            Icon(Icons.Default.Save, contentDescription = "Сохранить")
                        }
                        IconButton(onClick = { showOverflow = true }) {
                            Icon(Icons.Default.MoreVert, contentDescription = "Ещё")
                            DropdownMenu(expanded = showOverflow, onDismissRequest = { showOverflow = false }) {
                                DropdownMenuItem(
                                    text = { Text("Поиск и замена") },
                                    onClick = {
                                        showOverflow = false
                                        showFind = !showFind
                                    }
                                )
                                DropdownMenuItem(
                                    text = { Text("Перейти к строке…") },
                                    onClick = {
                                        showOverflow = false
                                        showGoToLine = true
                                    }
                                )
                                DropdownMenuItem(
                                    text = { Text("Конфигурация запуска…") },
                                    onClick = {
                                        showOverflow = false
                                        showRunConfig = true
                                    }
                                )
                                DropdownMenuItem(
                                    text = { Text("Пакеты (PyPI)") },
                                    onClick = {
                                        showOverflow = false
                                        onSelectBottomTab(BottomPanelTab.PACKAGES)
                                        if (!bottomPanelExpanded) onToggleBottomPanel()
                                    }
                                )
                                if (!isLandscape) {
                                    DropdownMenuItem(
                                        text = { Text("К проектам") },
                                        onClick = {
                                            showOverflow = false
                                            onBack()
                                        }
                                    )
                                }
                            }
                        }
                    }
                )
            }
        ) { padding ->
            Row(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(padding)
                    .navigationBarsPadding()
            ) {
                if (isLandscape) {
                    FileTreePanel(
                        title = projectName,
                        nodes = files,
                        activeRelativePath = activeTab?.relativePath,
                        onFileClick = onOpenFile,
                        onCreateFile = onCreateFile,
                        onCreateFolder = onCreateFolder,
                        onRenameNode = onRenameNode,
                        onCopyNode = onCopyNode,
                        onMoveNode = onMoveNode,
                        onDeleteNode = onDeleteNode,
                        modifier = Modifier.width(240.dp).fillMaxHeight()
                    )
                }
                Column(modifier = Modifier.weight(1f).fillMaxHeight()) {
                    if (errorMessage != null) {
                        Row(
                            modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.SpaceBetween
                        ) {
                            Text(
                                text = errorMessage,
                                color = MaterialTheme.colorScheme.error,
                                style = MaterialTheme.typography.bodySmall,
                                modifier = Modifier.weight(1f)
                            )
                            TextButton(onClick = onDismissError) { Text("Скрыть") }
                        }
                    }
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
                    Box(modifier = Modifier.weight(1f).fillMaxWidth()) {
                        if (activeTab != null) {
                            SoraCodeEditorHost(
                                text = activeTab.content,
                                language = activeTab.language,
                                settings = settings,
                                fileKey = activeTab.id,
                                initialCursorLine = activeTab.cursorLine,
                                initialCursorColumn = activeTab.cursorColumn,
                                modifier = Modifier.fillMaxSize(),
                                onTextChanged = onTextChanged,
                                onCursorChanged = onCursorChanged,
                                onEditorReady = { editorRef = it }
                            )
                        } else {
                            Column(
                                modifier = Modifier.align(Alignment.Center).padding(24.dp),
                                horizontalAlignment = Alignment.CenterHorizontally,
                                verticalArrangement = Arrangement.spacedBy(10.dp)
                            ) {
                                Text(
                                    text = if (files.isEmpty()) "В проекте пока нет файлов."
                                    else "Выберите файл в дереве проекта.",
                                    style = MaterialTheme.typography.bodyMedium,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                Button(onClick = { showCreateFirstFile = true }) {
                                    Text("Создать файл")
                                }
                            }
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
                    IdeBottomPanel(
                        selectedTab = selectedBottomTab,
                        expanded = bottomPanelExpanded,
                        consoleEntries = consoleEntries,
                        runState = runState,
                        pendingPrompt = pendingPrompt,
                        diagnostics = diagnostics,
                        runtimeStatusLine = runtimeStatusLine,
                        installedPackages = installedPackages,
                        searchedPackage = searchedPackage,
                        packageOp = packageOp,
                        onSelectTab = onSelectBottomTab,
                        onToggleExpanded = onToggleBottomPanel,
                        onSubmitInput = onSubmitInput,
                        onStopRun = onStop,
                        onRestartRun = onRestart,
                        onClearConsole = onClearConsole,
                        onDiagnosticClick = { item ->
                            val ed = editorRef ?: return@IdeBottomPanel
                            val targetLine = (item.line - 1).coerceIn(0, (ed.text.lineCount - 1).coerceAtLeast(0))
                            ed.setSelection(targetLine, 0)
                        },
                        onSearchPackage = onSearchPackage,
                        onInstallPackage = onInstallPackage,
                        onUninstallPackage = onUninstallPackage,
                        onInstallRequirements = onInstallRequirements
                    )
                }
            }
        }
    }

    if (showGoToLine) {
        var lineInput by remember { mutableStateOf("") }
        AlertDialog(
            onDismissRequest = { showGoToLine = false },
            title = { Text("Перейти к строке") },
            text = {
                OutlinedTextField(
                    value = lineInput,
                    onValueChange = { lineInput = it.filter { ch -> ch.isDigit() } },
                    singleLine = true,
                    label = { Text("Номер строки") },
                    modifier = Modifier.fillMaxWidth()
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    showGoToLine = false
                    val ed = editorRef ?: return@TextButton
                    val num = lineInput.toIntOrNull() ?: return@TextButton
                    val target = (num - 1).coerceIn(0, (ed.text.lineCount - 1).coerceAtLeast(0))
                    ed.setSelection(target, 0)
                }) { Text("Перейти") }
            },
            dismissButton = { TextButton(onClick = { showGoToLine = false }) { Text("Отмена") } }
        )
    }

    if (showRunConfig) {
        var entry by remember { mutableStateOf(runConfig.entryRelativePath) }
        var args by remember { mutableStateOf(runConfig.arguments) }
        var cwd by remember { mutableStateOf(runConfig.workingDirectoryRelative) }
        AlertDialog(
            onDismissRequest = { showRunConfig = false },
            title = { Text("Конфигурация запуска") },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(
                        value = entry,
                        onValueChange = { entry = it },
                        singleLine = true,
                        label = { Text("Точка входа (напр. main.py)") },
                        modifier = Modifier.fillMaxWidth()
                    )
                    OutlinedTextField(
                        value = args,
                        onValueChange = { args = it },
                        singleLine = true,
                        label = { Text("Аргументы командной строки") },
                        modifier = Modifier.fillMaxWidth()
                    )
                    OutlinedTextField(
                        value = cwd,
                        onValueChange = { cwd = it },
                        singleLine = true,
                        label = { Text("Рабочая папка (пусто = корень)") },
                        modifier = Modifier.fillMaxWidth()
                    )
                }
            },
            confirmButton = {
                TextButton(onClick = {
                    showRunConfig = false
                    onUpdateRunConfig(
                        runConfig.copy(
                            entryRelativePath = entry.trim(),
                            arguments = args,
                            workingDirectoryRelative = cwd.trim()
                        )
                    )
                }) { Text("Сохранить") }
            },
            dismissButton = { TextButton(onClick = { showRunConfig = false }) { Text("Отмена") } }
        )
    }

    if (showCreateFirstFile) {
        var name by remember { mutableStateOf("main.py") }
        AlertDialog(
            onDismissRequest = { showCreateFirstFile = false },
            title = { Text("Новый файл") },
            text = {
                OutlinedTextField(
                    value = name,
                    onValueChange = { name = it },
                    singleLine = true,
                    label = { Text("Имя файла и расширение") },
                    modifier = Modifier.fillMaxWidth()
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    showCreateFirstFile = false
                    if (name.isNotBlank()) onCreateFile(name.trim())
                }) { Text("Создать") }
            },
            dismissButton = { TextButton(onClick = { showCreateFirstFile = false }) { Text("Отмена") } }
        )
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
                        activeRelativePath = activeTab?.relativePath,
                        onFileClick = {
                            onOpenFile(it)
                            scope.launch { drawerState.close() }
                        },
                        onCreateFile = onCreateFile,
                        onCreateFolder = onCreateFolder,
                        onRenameNode = onRenameNode,
                        onCopyNode = onCopyNode,
                        onMoveNode = onMoveNode,
                        onDeleteNode = onDeleteNode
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
import androidx.compose.foundation.layout.navigationBarsPadding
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
    entryFileName: String = "index.html",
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
        Column(
            modifier = Modifier.fillMaxSize().padding(padding).navigationBarsPadding(),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            WebPreviewHost(
                projectDir = projectDir,
                entryFileName = entryFileName,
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

import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.documentfile.provider.DocumentFile
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.koto.studio.KotoStudioApp
import com.koto.studio.core.AppResult
import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.domain.model.EditorTab
import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.InstalledPackageRecord
import com.koto.studio.domain.model.PackageOperationState
import com.koto.studio.domain.model.ProjectRecord
import com.koto.studio.domain.model.ProjectSessionState
import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.domain.model.PyPiPackageInfo
import com.koto.studio.domain.model.RunConfiguration
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.editor.LanguageDetector
import com.koto.studio.filesystem.ProjectFileOps
import com.koto.studio.filesystem.SafFileTreeManager
import com.koto.studio.packages.WheelInstaller
import com.koto.studio.projects.SafeZipManager
import com.koto.studio.runtime.EntryFileSelector
import com.koto.studio.runtime.RunDispatchResult
import com.koto.studio.settings.DiagnosticsExporter
import com.koto.studio.ui.components.BottomPanelTab
import com.koto.studio.settings.SettingsScreen
import com.koto.studio.ui.screens.EditorWorkspaceScreen
import com.koto.studio.ui.screens.HomeScreen
import com.koto.studio.ui.screens.WebPreviewScreen
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File
import java.util.UUID

@Composable
fun KotoNavHost(
    app: KotoStudioApp,
    settings: StudioSettings
) {
    val navController = rememberNavController()
    val scope = rememberCoroutineScope()
    val projects by app.projectRepository.observeProjects().collectAsState(initial = emptyList())
    val fileTreeManager = remember { SafFileTreeManager(app) }
    var pendingExportProject by remember { mutableStateOf<ProjectRecord?>(null) }

    val openFolderLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.OpenDocumentTree()
    ) { uri: Uri? ->
        if (uri == null) return@rememberLauncherForActivityResult
        fileTreeManager.persistTreePermission(uri)
        scope.launch(Dispatchers.IO) {
            val doc = DocumentFile.fromTreeUri(app, uri)
            val name = doc?.name?.takeIf { it.isNotBlank() } ?: "SAF Folder"
            val id = UUID.randomUUID().toString()
            val localDir = File(app.filesDir, "projects/$id").apply { mkdirs() }
            if (doc != null) {
                copyDocumentTreeToLocal(app, doc, localDir)
            }
            val record = ProjectRecord(
                id = id,
                name = name,
                language = "Mixed",
                locationUri = localDir.absolutePath,
                modifiedAtMillis = System.currentTimeMillis(),
                templateType = ProjectTemplateType.EMPTY
            )
            app.projectRepository.upsert(record)
            withContext(Dispatchers.Main) {
                navController.navigate(KotoRoutes.editor(record.id))
            }
        }
    }

    val importZipLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.OpenDocument()
    ) { uri: Uri? ->
        if (uri == null) return@rememberLauncherForActivityResult
        scope.launch(Dispatchers.IO) {
            val id = UUID.randomUUID().toString()
            val targetDir = File(app.filesDir, "projects/$id").apply { mkdirs() }
            val extracted = runCatching {
                app.contentResolver.openInputStream(uri)?.use { stream ->
                    SafeZipManager.extractSafely(stream, targetDir)
                } ?: 0
            }
            if (extracted.isSuccess) {
                val docName = DocumentFile.fromSingleUri(app, uri)?.name
                    ?.removeSuffix(".zip")
                    ?.takeIf { it.isNotBlank() } ?: "Imported Project"
                val record = ProjectRecord(
                    id = id,
                    name = docName,
                    language = "Imported",
                    locationUri = targetDir.absolutePath,
                    modifiedAtMillis = System.currentTimeMillis(),
                    templateType = ProjectTemplateType.EMPTY
                )
                app.projectRepository.upsert(record)
                withContext(Dispatchers.Main) {
                    navController.navigate(KotoRoutes.editor(record.id))
                }
            }
        }
    }

    val exportProjectZipLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.CreateDocument("application/zip")
    ) { uri: Uri? ->
        val project = pendingExportProject ?: return@rememberLauncherForActivityResult
        pendingExportProject = null
        if (uri == null) return@rememberLauncherForActivityResult
        scope.launch(Dispatchers.IO) {
            val dir = File(project.locationUri)
            if (dir.exists()) {
                runCatching {
                    app.contentResolver.openOutputStream(uri)?.use { out ->
                        SafeZipManager.exportDirectory(dir, out)
                    }
                }
            }
        }
    }

    val exportDiagnosticsLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.CreateDocument("text/plain")
    ) { uri: Uri? ->
        if (uri == null) return@rememberLauncherForActivityResult
        scope.launch(Dispatchers.IO) {
            val report = DiagnosticsExporter.buildReport(
                settings = settings,
                projectCount = projects.size,
                pythonInfo = app.pythonRuntime.getRuntimeVersionInfo()
            )
            runCatching {
                app.contentResolver.openOutputStream(uri)?.use { out ->
                    out.write(report.toByteArray(Charsets.UTF_8))
                }
            }
        }
    }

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
                onOpenFolder = { openFolderLauncher.launch(null) },
                onImportZip = { importZipLauncher.launch(arrayOf("application/zip", "application/x-zip-compressed")) },
                onToggleFavorite = { project ->
                    scope.launch { app.projectRepository.toggleFavorite(project.id, !project.isFavorite) }
                },
                onRenameProject = { project, newName ->
                    scope.launch { app.projectRepository.rename(project.id, newName) }
                },
                onExportProject = { project ->
                    pendingExportProject = project
                    exportProjectZipLauncher.launch("${project.name.replace(' ', '_')}.zip")
                },
                onRemoveRecent = { project ->
                    scope.launch { app.projectRepository.removeFromRecents(project.id) }
                },
                onOpenSettings = { navController.navigate(KotoRoutes.SETTINGS) }
            )
        }

        composable(KotoRoutes.SETTINGS) {
            val pythonInfo = remember { app.pythonRuntime.getRuntimeVersionInfo() }
            SettingsScreen(
                settings = settings,
                pythonInfo = pythonInfo,
                onBack = { navController.popBackStack() },
                onUpdate = { transform -> scope.launch { app.settingsRepository.update(transform) } },
                onExportDiagnostics = { exportDiagnosticsLauncher.launch("koto-studio-diagnostics.txt") }
            )
        }

        composable(KotoRoutes.EDITOR) { backStack ->
            val projectId = backStack.arguments?.getString("projectId").orEmpty()
            val project = projects.firstOrNull { it.id == projectId }
            val projectDir = project?.let { File(it.locationUri) }
            var treeRevision by remember(projectId) { mutableIntStateOf(0) }
            var errorMessage by remember(projectId) { mutableStateOf<String?>(null) }

            val files = remember(project?.locationUri, treeRevision) {
                if (projectDir != null && projectDir.exists()) loadTreeRecursive(projectDir, projectDir)
                else emptyList()
            }

            val openTabs = remember(projectId) { mutableStateListOf<EditorTab>() }
            var activeTabId by remember(projectId) { mutableStateOf<String?>(null) }
            var sessionLoaded by remember(projectId) { mutableStateOf(false) }

            val consoleEntries by app.pythonRuntime.console.collectAsState()
            val runState by app.pythonRuntime.state.collectAsState()
            val pendingPrompt by app.pythonRuntime.pendingPrompt.collectAsState()
            var selectedBottomTab by remember(projectId) { mutableStateOf(BottomPanelTab.OUTPUT) }
            var bottomPanelExpanded by remember(projectId) { mutableStateOf(false) }
            var installedPackages by remember(projectId) { mutableStateOf<List<InstalledPackageRecord>>(emptyList()) }
            var searchedPackage by remember(projectId) { mutableStateOf<PyPiPackageInfo?>(null) }
            var packageOp by remember(projectId) { mutableStateOf(PackageOperationState()) }
            var runConfig by remember(projectId) {
                mutableStateOf(
                    RunConfiguration(
                        projectId = projectId,
                        entryRelativePath = ""
                    )
                )
            }

            fun persistSession() {
                val cursors = openTabs.associate { it.relativePath to "${it.cursorLine}:${it.cursorColumn}" }
                app.sessionStore.save(
                    projectId,
                    ProjectSessionState(
                        openRelativePaths = openTabs.map { it.relativePath },
                        activeRelativePath = activeTabId,
                        cursorByPath = cursors
                    )
                )
            }

            fun openRelativeFile(relativePath: String, line: Int = 1, col: Int = 1) {
                val dir = projectDir ?: return
                val existing = openTabs.firstOrNull { it.id == relativePath }
                if (existing != null) {
                    activeTabId = existing.id
                    persistSession()
                    return
                }
                val fileResult = runCatching {
                    val target = FileSafetyUtils.resolveSafeChild(dir, relativePath)
                    require(target.exists() && target.isFile) { "Файл не найден: $relativePath" }
                    target.name to target.readText(Charsets.UTF_8)
                }
                fileResult.onSuccess { (name, content) ->
                    val tab = EditorTab(
                        id = relativePath,
                        projectId = projectId,
                        relativePath = relativePath,
                        fileName = name,
                        language = LanguageDetector.detectFromFileName(name),
                        content = content,
                        savedContent = content,
                        cursorLine = line,
                        cursorColumn = col
                    )
                    openTabs.add(tab)
                    activeTabId = tab.id
                    errorMessage = null
                    persistSession()
                }.onFailure { ex ->
                    val msg = "Ошибка чтения $relativePath: ${ex.message ?: ex.javaClass.simpleName}"
                    errorMessage = msg
                    app.pythonRuntime.appendBuildMessage("$msg\\n")
                }
            }

            // Initial load: restore session tabs OR auto-open entry file (main.py / index.html / best source)
            LaunchedEffect(projectId, project?.locationUri) {
                if (project == null || projectDir == null || sessionLoaded) return@LaunchedEffect
                sessionLoaded = true
                installedPackages = WheelInstaller.listInstalled(projectDir)
                val restored = if (settings.restoreTabsOnLaunch) app.sessionStore.load(projectId) else ProjectSessionState()
                val validSavedPaths = restored.openRelativePaths.filter {
                    runCatching {
                        val f = FileSafetyUtils.resolveSafeChild(projectDir, it)
                        f.exists() && f.isFile
                    }.getOrDefault(false)
                }
                if (validSavedPaths.isNotEmpty()) {
                    validSavedPaths.forEach { path ->
                        val parts = restored.cursorByPath[path]?.split(":")
                        val line = parts?.getOrNull(0)?.toIntOrNull() ?: 1
                        val col = parts?.getOrNull(1)?.toIntOrNull() ?: 1
                        openRelativeFile(path, line, col)
                    }
                    activeTabId = restored.activeRelativePath?.takeIf { p -> openTabs.any { it.id == p } }
                        ?: openTabs.firstOrNull()?.id
                } else {
                    val entry = EntryFileSelector.selectBestEntry(files, project.templateType)
                    if (entry != null) {
                        openRelativeFile(entry.relativePath)
                    }
                }
                val defaultEntry = activeTabId ?: EntryFileSelector.selectBestEntry(files, project.templateType)?.relativePath.orEmpty()
                runConfig = app.runManager.buildDefaultConfig(projectId, defaultEntry)
            }

            EditorWorkspaceScreen(
                projectName = project?.name ?: "Проект",
                files = files,
                tabs = openTabs,
                activeTabId = activeTabId,
                settings = settings,
                runConfig = runConfig,
                runState = runState,
                consoleEntries = consoleEntries,
                pendingPrompt = pendingPrompt,
                selectedBottomTab = selectedBottomTab,
                bottomPanelExpanded = bottomPanelExpanded,
                installedPackages = installedPackages,
                searchedPackage = searchedPackage,
                packageOp = packageOp,
                errorMessage = errorMessage,
                onDismissError = { errorMessage = null },
                onBack = {
                    persistSession()
                    navController.popBackStack()
                },
                onSelectTab = {
                    activeTabId = it
                    persistSession()
                },
                onCloseTab = { id ->
                    openTabs.removeAll { it.id == id }
                    if (activeTabId == id) activeTabId = openTabs.lastOrNull()?.id
                    persistSession()
                },
                onOpenFile = { node ->
                    if (!node.isDirectory) openRelativeFile(node.relativePath)
                },
                onCreateFile = { relPath ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = fileTreeManager.createLocalFile(dir, relPath, "")) {
                        is AppResult.Success -> {
                            treeRevision++
                            openRelativeFile(relPath)
                        }
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onCreateFolder = { relPath ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = ProjectFileOps.createDirectory(dir, relPath)) {
                        is AppResult.Success -> treeRevision++
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onRenameNode = { node, newName ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = ProjectFileOps.rename(dir, node.relativePath, newName)) {
                        is AppResult.Success -> {
                            val newRel = res.value.canonicalFile.relativeTo(dir.canonicalFile).path.replace('\\\\', '/')
                            val idx = openTabs.indexOfFirst { it.relativePath == node.relativePath }
                            if (idx >= 0) {
                                openTabs[idx] = openTabs[idx].copy(
                                    id = newRel,
                                    relativePath = newRel,
                                    fileName = res.value.name,
                                    language = LanguageDetector.detectFromFileName(res.value.name)
                                )
                                if (activeTabId == node.relativePath) activeTabId = newRel
                            }
                            treeRevision++
                            persistSession()
                        }
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onCopyNode = { node, targetRel ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = ProjectFileOps.copy(dir, node.relativePath, targetRel)) {
                        is AppResult.Success -> treeRevision++
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onMoveNode = { node, targetDirRel ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = ProjectFileOps.move(dir, node.relativePath, targetDirRel)) {
                        is AppResult.Success -> {
                            openTabs.removeAll { it.relativePath == node.relativePath }
                            if (activeTabId == node.relativePath) activeTabId = openTabs.lastOrNull()?.id
                            treeRevision++
                            persistSession()
                        }
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onDeleteNode = { node ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = fileTreeManager.deleteLocalRecursively(dir, node.relativePath)) {
                        is AppResult.Success -> {
                            openTabs.removeAll { it.relativePath == node.relativePath || it.relativePath.startsWith(node.relativePath + "/") }
                            if (openTabs.none { it.id == activeTabId }) activeTabId = openTabs.lastOrNull()?.id
                            treeRevision++
                            persistSession()
                        }
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onTextChanged = { tabId, updated ->
                    val index = openTabs.indexOfFirst { it.id == tabId }
                    if (index >= 0) openTabs[index] = openTabs[index].copy(content = updated)
                },
                onCursorChanged = { tabId, line, col ->
                    val index = openTabs.indexOfFirst { it.id == tabId }
                    if (index >= 0) {
                        val curr = openTabs[index]
                        if (curr.cursorLine != line || curr.cursorColumn != col) {
                            openTabs[index] = curr.copy(cursorLine = line, cursorColumn = col)
                        }
                    }
                },
                onSaveActive = {
                    val tab = openTabs.firstOrNull { it.id == activeTabId } ?: return@EditorWorkspaceScreen
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    scope.launch {
                        when (val res = app.projectManager.saveFileWithHistory(projectId, dir, tab.relativePath, tab.content)) {
                            is AppResult.Success -> {
                                val index = openTabs.indexOfFirst { it.id == tab.id }
                                if (index >= 0) openTabs[index] = openTabs[index].copy(savedContent = tab.content)
                                persistSession()
                            }
                            is AppResult.Failure -> errorMessage = "Ошибка сохранения: ${res.message}"
                        }
                    }
                },
                onRun = {
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    val activeTab = openTabs.firstOrNull { it.id == activeTabId }
                    scope.launch {
                        // Save dirty active file before running
                        if (activeTab != null && activeTab.isDirty) {
                            app.projectManager.saveFileWithHistory(projectId, dir, activeTab.relativePath, activeTab.content)
                            val idx = openTabs.indexOfFirst { it.id == activeTab.id }
                            if (idx >= 0) openTabs[idx] = openTabs[idx].copy(savedContent = activeTab.content)
                        }
                        val targetEntry = when {
                            activeTab != null && (activeTab.language.name == "PYTHON" || activeTab.language.name == "HTML") ->
                                activeTab.relativePath
                            runConfig.entryRelativePath.isNotBlank() -> runConfig.entryRelativePath
                            activeTab != null -> activeTab.relativePath
                            else -> ""
                        }
                        if (targetEntry.isBlank()) {
                            errorMessage = "Нет файла для запуска."
                            return@launch
                        }
                        val cfg = runConfig.copy(entryRelativePath = targetEntry)
                        runConfig = cfg
                        when (val dispatch = app.runManager.execute(dir, cfg)) {
                            is RunDispatchResult.StartedPython -> {
                                selectedBottomTab = BottomPanelTab.PYTHON
                                bottomPanelExpanded = true
                            }
                            is RunDispatchResult.OpenWebPreview -> {
                                navController.navigate(KotoRoutes.preview(projectId))
                            }
                            is RunDispatchResult.MissingRuntime -> {
                                selectedBottomTab = BottomPanelTab.BUILD
                                bottomPanelExpanded = true
                            }
                        }
                    }
                },
                onStop = { app.pythonRuntime.stop() },
                onRestart = { app.pythonRuntime.restart() },
                onUpdateRunConfig = { updated -> runConfig = updated },
                onSelectBottomTab = { selectedBottomTab = it },
                onToggleBottomPanel = { bottomPanelExpanded = !bottomPanelExpanded },
                onSubmitInput = { line -> app.pythonRuntime.submitInput(line) },
                onClearConsole = { app.pythonRuntime.clearConsole() },
                onSearchPackage = { query ->
                    scope.launch {
                        packageOp = PackageOperationState(busy = true, packageName = query, stage = "Поиск в PyPI…", progressPercent = 30)
                        when (val res = app.packageController.search(query)) {
                            is AppResult.Success -> {
                                searchedPackage = res.value
                                packageOp = PackageOperationState()
                            }
                            is AppResult.Failure -> {
                                searchedPackage = null
                                packageOp = PackageOperationState(lastError = res.message)
                            }
                        }
                    }
                },
                onInstallPackage = { pkgName, version ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    scope.launch {
                        app.packageController.install(
                            projectDir = dir,
                            packageName = pkgName,
                            version = version,
                            onProgress = { state -> packageOp = state }
                        )
                        installedPackages = WheelInstaller.listInstalled(dir)
                    }
                },
                onUninstallPackage = { pkgName ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    val removed = WheelInstaller.uninstall(dir, pkgName)
                    installedPackages = WheelInstaller.listInstalled(dir)
                    packageOp = if (removed) {
                        PackageOperationState(lastLog = "Удалён пакет: $pkgName")
                    } else {
                        PackageOperationState(lastError = "Не удалось удалить $pkgName (возможно, встроен в APK)")
                    }
                },
                onInstallRequirements = {
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    scope.launch {
                        val reqFile = File(dir, "requirements.txt")
                        val logs = app.packageController.installFromRequirements(dir, reqFile) { state ->
                            packageOp = state
                        }
                        installedPackages = WheelInstaller.listInstalled(dir)
                        logs.forEach { app.pythonRuntime.appendBuildMessage("[Packages] $it\\n") }
                        packageOp = PackageOperationState(lastLog = "requirements.txt обработан (${logs.size} строк)")
                    }
                }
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

private fun loadTreeRecursive(dir: File, rootDir: File): List<FileNode> {
    val entries = dir.listFiles().orEmpty()
        .filterNot { it.name == ".koto-venv" }
    return entries.map { file ->
        val rel = file.canonicalFile.relativeTo(rootDir.canonicalFile).path.replace('\\\\', '/')
        FileNode(
            id = rel,
            name = file.name,
            relativePath = rel,
            isDirectory = file.isDirectory,
            sizeBytes = if (file.isFile) file.length() else 0L,
            lastModifiedMillis = file.lastModified(),
            children = if (file.isDirectory) loadTreeRecursive(file, rootDir) else emptyList()
        )
    }
}

private fun copyDocumentTreeToLocal(app: KotoStudioApp, doc: DocumentFile, targetDir: File) {
    doc.listFiles().forEach { child ->
        val name = child.name ?: return@forEach
        if (!FileSafetyUtils.isValidFileName(name)) return@forEach
        if (child.isDirectory) {
            val nextDir = File(targetDir, name).apply { mkdirs() }
            copyDocumentTreeToLocal(app, child, nextDir)
        } else {
            val outFile = File(targetDir, name)
            runCatching {
                app.contentResolver.openInputStream(child.uri)?.use { input ->
                    outFile.outputStream().use { output -> input.copyTo(output) }
                }
            }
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
    fun emptyTemplateCreatesZeroFilesAndOptionalTemplatesCreateFiles() {
        ProjectTemplateType.entries.forEach { template ->
            val files = ProjectTemplates.generateFiles(template, "DemoApp")
            if (template == ProjectTemplateType.EMPTY) {
                assertTrue("EMPTY template must not generate boilerplate files", files.isEmpty())
            } else {
                assertTrue("Template ${template.name} should create files", files.isNotEmpty())
                assertTrue("Template ${template.name} should include README.md", files.containsKey("README.md"))
            }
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
        f"{test}/RequirementsParserTest.kt": """package com.koto.studio

import com.koto.studio.packages.RequirementsParser
import org.junit.Assert.assertEquals
import org.junit.Test

class RequirementsParserTest {
    @Test
    fun parsesPinnedAndUnpinnedSpecsIgnoringCommentsAndFlags() {
        val raw = \"\"\"
            # comment line
            --index-url https://pypi.org/simple
            colorama==0.4.6
            click[extra]>=8.0
            humanize ; python_version >= "3.10"
        \"\"\".trimIndent()
        val parsed = RequirementsParser.parse(raw)
        assertEquals(3, parsed.size)
        assertEquals("colorama", parsed[0].name)
        assertEquals("0.4.6", parsed[0].pinnedVersion)
        assertEquals("click", parsed[1].name)
        assertEquals("humanize", parsed[2].name)
        assertEquals("my-pkg-name", RequirementsParser.normalizeName("My_Pkg.Name"))
    }
}
""",
        f"{test}/WheelInstallerTest.kt": """package com.koto.studio

import com.koto.studio.packages.WheelInstaller
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.nio.file.Files
import java.security.MessageDigest
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream

class WheelInstallerTest {
    @Test
    fun installsVerifiesSha256AndUninstallsPureWheel() {
        val projectDir = Files.createTempDirectory("koto-whl-test").toFile()
        try {
            val whlBytes = ByteArrayOutputStream().apply {
                ZipOutputStream(this).use { zos ->
                    zos.putNextEntry(ZipEntry("demo_pkg/__init__.py"))
                    zos.write("VALUE = 42".toByteArray())
                    zos.closeEntry()
                }
            }.toByteArray()
            val sha = MessageDigest.getInstance("SHA-256").digest(whlBytes)
                .joinToString("") { "%02x".format(it) }

            val rec = WheelInstaller.installWheelArchive(
                projectDir = projectDir,
                packageName = "demo-pkg",
                version = "1.0.0",
                dependencies = emptyList(),
                expectedSha256 = sha,
                wheelStream = ByteArrayInputStream(whlBytes)
            )
            assertEquals("1.0.0", rec.version)
            assertTrue(WheelInstaller.sitePackagesDir(projectDir).resolve("demo_pkg/__init__.py").exists())

            val badShaRejected = runCatching {
                WheelInstaller.installWheelArchive(
                    projectDir = projectDir,
                    packageName = "demo-pkg",
                    version = "1.0.1",
                    dependencies = emptyList(),
                    expectedSha256 = "deadbeef",
                    wheelStream = ByteArrayInputStream(whlBytes)
                )
            }.isFailure
            assertTrue(badShaRejected)

            assertTrue(WheelInstaller.uninstall(projectDir, "demo-pkg"))
        } finally {
            projectDir.deleteRecursively()
        }
    }
}
""",
        f"{test}/RunManagerTest.kt": """package com.koto.studio

import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.RuntimeKind
import com.koto.studio.python.PythonRuntimeManager
import com.koto.studio.runtime.RunManager
import io.mockk.mockk
import org.junit.Assert.assertEquals
import org.junit.Test

class RunManagerTest {
    @Test
    fun routesRuntimesAndParsesQuotedArguments() {
        val manager = RunManager(mockk<PythonRuntimeManager>(relaxed = true))
        assertEquals(RuntimeKind.PYTHON_CHAQUOPY, manager.resolveRuntime(CodeLanguage.PYTHON))
        assertEquals(RuntimeKind.WEB_PREVIEW, manager.resolveRuntime(CodeLanguage.HTML))
        assertEquals(RuntimeKind.UNAVAILABLE, manager.resolveRuntime(CodeLanguage.KOTLIN))

        val args = manager.parseArguments("--name \\"Koto Studio\\" 'one two' 42")
        assertEquals(listOf("--name", "Koto Studio", "one two", "42"), args)
    }
}
""",
        f"{test}/EntryFileSelectorTest.kt": """package com.koto.studio

import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.runtime.EntryFileSelector
import org.junit.Assert.assertEquals
import org.junit.Test

class EntryFileSelectorTest {
    @Test
    fun selectsMainPyForPythonAndIndexHtmlForWeb() {
        val pyFiles = listOf(
            FileNode("1", "README.md", "README.md", false, 10, 0),
            FileNode("2", "main.py", "main.py", false, 20, 0)
        )
        assertEquals("main.py", EntryFileSelector.selectBestEntry(pyFiles, ProjectTemplateType.PYTHON)?.name)

        val webFiles = listOf(
            FileNode("1", "styles.css", "styles.css", false, 10, 0),
            FileNode("2", "index.html", "index.html", false, 20, 0)
        )
        assertEquals("index.html", EntryFileSelector.selectBestEntry(webFiles, ProjectTemplateType.WEB)?.name)
    }
}
""",
        f"{test}/ProjectFileOpsTest.kt": """package com.koto.studio

import com.koto.studio.core.AppResult
import com.koto.studio.filesystem.ProjectFileOps
import org.junit.Assert.assertTrue
import org.junit.Test
import java.nio.file.Files

class ProjectFileOpsTest {
    @Test
    fun createsFolderRenamesCopiesAndMovesSafely() {
        val root = Files.createTempDirectory("koto-fops-test").toFile()
        try {
            root.resolve("a.py").writeText("print(1)")
            assertTrue(ProjectFileOps.createDirectory(root, "pkg") is AppResult.Success)
            assertTrue(ProjectFileOps.copy(root, "a.py", "b.py") is AppResult.Success)
            assertTrue(ProjectFileOps.rename(root, "b.py", "c.py") is AppResult.Success)
            assertTrue(ProjectFileOps.move(root, "c.py", "pkg") is AppResult.Success)
            assertTrue(root.resolve("pkg/c.py").readText() == "print(1)")
        } finally {
            root.deleteRecursively()
        }
    }
}
""",
    }
