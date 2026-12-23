package com.koto.studio.ui.components

import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.background
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.OpenInNew
import androidx.compose.material.icons.automirrored.filled.Sort
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.CheckBox
import androidx.compose.material.icons.filled.CheckBoxOutlineBlank
import androidx.compose.material.icons.filled.ContentCopy
import androidx.compose.material.icons.filled.CreateNewFolder
import androidx.compose.material.icons.filled.DeleteOutline
import androidx.compose.material.icons.filled.DriveFileMove
import androidx.compose.material.icons.filled.DriveFileRenameOutline
import androidx.compose.material.icons.filled.FileCopy
import androidx.compose.material.icons.filled.Folder
import androidx.compose.material.icons.filled.FolderOpen
import androidx.compose.material.icons.filled.KeyboardArrowDown
import androidx.compose.material.icons.filled.KeyboardArrowRight
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Share
import androidx.compose.material.icons.filled.Source
import androidx.compose.material.icons.filled.Visibility
import androidx.compose.material.icons.filled.VisibilityOff
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.HorizontalDivider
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
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.FileSortMode
import com.koto.studio.filesystem.StandaloneFilesManager
import com.koto.studio.ui.glass.GlassContextMenu
import com.koto.studio.ui.glass.GlassDialog
import com.koto.studio.ui.glass.GlassMenuItem

private data class FlatTreeRow(val node: FileNode, val depth: Int, val expanded: Boolean)

@OptIn(ExperimentalFoundationApi::class)
@Composable
fun FileTreePanel(
    title: String,
    nodes: List<FileNode>,
    activeRelativePath: String? = null,
    dirtyRelativePaths: Set<String> = emptySet(),
    showHiddenFiles: Boolean = false,
    isExternalSaf: Boolean = false,
    onToggleHiddenFiles: () -> Unit = {},
    onOpenGit: () -> Unit = {},
    onFileClick: (FileNode) -> Unit,
    onCreateFile: (String) -> Unit,
    onCreateFolder: (String) -> Unit = {},
    onRefreshTree: () -> Unit = {},
    onRenameNode: (FileNode, String) -> Unit = { _, _ -> },
    onCopyNode: (FileNode, String) -> Unit = { _, _ -> },
    onMoveNode: (FileNode, String) -> Unit = { _, _ -> },
    onDuplicateNode: (FileNode) -> Unit = {},
    onShareNode: (FileNode) -> Unit = {},
    onDeleteNode: (FileNode) -> Unit = {},
    modifier: Modifier = Modifier
) {
    var expandedPaths by remember { mutableStateOf(setOf<String>()) }
    var searchQuery by remember { mutableStateOf("") }
    var sortMode by remember { mutableStateOf(FileSortMode.NAME_ASC) }
    var moreMenuOpen by remember { mutableStateOf(false) }
    var multiSelectMode by remember { mutableStateOf(false) }
    var selectedPaths by remember { mutableStateOf(setOf<String>()) }
    var showCreateFileDialog by remember { mutableStateOf(false) }
    var showCreateFolderDialog by remember { mutableStateOf(false) }
    var targetParentPath by remember { mutableStateOf("") }
    var renameTarget by remember { mutableStateOf<FileNode?>(null) }
    var copyTarget by remember { mutableStateOf<FileNode?>(null) }
    var moveTarget by remember { mutableStateOf<FileNode?>(null) }
    var deleteTarget by remember { mutableStateOf<FileNode?>(null) }

    val flatRows = remember(nodes, expandedPaths, searchQuery, sortMode, showHiddenFiles) {
        val q = searchQuery.trim().lowercase()
        val cmp = when (sortMode) {
            FileSortMode.NAME_ASC -> compareBy<FileNode> { !it.isDirectory }.thenBy { it.name.lowercase() }
            FileSortMode.NAME_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.name.lowercase() }
            FileSortMode.MODIFIED_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.lastModifiedMillis }
            FileSortMode.SIZE_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.sizeBytes }
        }
        buildList {
            fun walk(items: List<FileNode>, depth: Int) {
                items
                    .filter { showHiddenFiles || !it.name.startsWith(".") }
                    .sortedWith(cmp)
                    .forEach { item ->
                        if (q.isNotEmpty()) {
                            if (item.name.lowercase().contains(q)) {
                                add(FlatTreeRow(item, 0, false))
                            }
                            if (item.isDirectory) walk(item.children, 0)
                        } else {
                            val isExp = item.relativePath in expandedPaths || depth == 0
                            add(FlatTreeRow(item, depth, isExp))
                            if (item.isDirectory && isExp) {
                                walk(item.children, depth + 1)
                            }
                        }
                    }
            }
            walk(nodes, 0)
        }
    }

    Column(
        modifier = modifier
            .background(MaterialTheme.colorScheme.surface)
            .padding(horizontal = 8.dp, vertical = 6.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth().padding(horizontal = 4.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = if (multiSelectMode) "ВЫБРАНО: ${selectedPaths.size}" else "ПРОВОДНИК ПРОЕКТА",
                    fontSize = 10.sp,
                    letterSpacing = 0.8.sp,
                    fontWeight = FontWeight.SemiBold,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1
                )
                Text(
                    text = title,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis
                )
            }
            if (multiSelectMode) {
                IconButton(
                    onClick = {
                        val toDelete = flatRows.map { it.node }.filter { it.relativePath in selectedPaths }
                        toDelete.forEach(onDeleteNode)
                        selectedPaths = emptySet()
                        multiSelectMode = false
                    },
                    enabled = selectedPaths.isNotEmpty(),
                    modifier = Modifier.size(34.dp)
                ) {
                    Icon(
                        Icons.Default.DeleteOutline,
                        contentDescription = "Удалить выбранные",
                        tint = MaterialTheme.colorScheme.error,
                        modifier = Modifier.size(19.dp)
                    )
                }
                TextButton(onClick = {
                    multiSelectMode = false
                    selectedPaths = emptySet()
                }) {
                    Text("Готово", fontSize = 12.sp)
                }
            } else {
                IconButton(
                    onClick = {
                        targetParentPath = ""
                        showCreateFileDialog = true
                    },
                    modifier = Modifier.size(34.dp)
                ) {
                    Icon(Icons.Default.Add, contentDescription = "Новый файл", modifier = Modifier.size(19.dp))
                }
                IconButton(
                    onClick = {
                        targetParentPath = ""
                        showCreateFolderDialog = true
                    },
                    modifier = Modifier.size(34.dp)
                ) {
                    Icon(Icons.Default.CreateNewFolder, contentDescription = "Новая папка", modifier = Modifier.size(18.dp))
                }
                IconButton(onClick = onOpenGit, modifier = Modifier.size(34.dp)) {
                    Icon(Icons.Default.Source, contentDescription = "Git", modifier = Modifier.size(17.dp))
                }
                Box {
                    IconButton(onClick = { moreMenuOpen = true }, modifier = Modifier.size(34.dp)) {
                        Icon(Icons.Default.MoreVert, contentDescription = "Ещё", modifier = Modifier.size(18.dp))
                    }
                    DropdownMenu(expanded = moreMenuOpen, onDismissRequest = { moreMenuOpen = false }) {
                        DropdownMenuItem(
                            text = { Text("Обновить дерево") },
                            leadingIcon = { Icon(Icons.Default.Refresh, null, modifier = Modifier.size(18.dp)) },
                            onClick = { moreMenuOpen = false; onRefreshTree() }
                        )
                        DropdownMenuItem(
                            text = { Text(if (showHiddenFiles) "Скрыть скрытые файлы" else "Показать скрытые файлы") },
                            leadingIcon = {
                                Icon(
                                    if (showHiddenFiles) Icons.Default.VisibilityOff else Icons.Default.Visibility,
                                    null,
                                    modifier = Modifier.size(18.dp)
                                )
                            },
                            onClick = { moreMenuOpen = false; onToggleHiddenFiles() }
                        )
                        DropdownMenuItem(
                            text = { Text("Множественный выбор") },
                            leadingIcon = { Icon(Icons.Default.CheckBox, null, modifier = Modifier.size(18.dp)) },
                            onClick = { moreMenuOpen = false; multiSelectMode = true }
                        )
                        HorizontalDivider()
                        DropdownMenuItem(
                            text = { Text("Сортировка: Имя (A–Z)") },
                            leadingIcon = { Icon(Icons.AutoMirrored.Filled.Sort, null, modifier = Modifier.size(18.dp)) },
                            onClick = { sortMode = FileSortMode.NAME_ASC; moreMenuOpen = false }
                        )
                        DropdownMenuItem(
                            text = { Text("Сортировка: Имя (Z–A)") },
                            onClick = { sortMode = FileSortMode.NAME_DESC; moreMenuOpen = false }
                        )
                        DropdownMenuItem(
                            text = { Text("Сортировка: Сначала новые") },
                            onClick = { sortMode = FileSortMode.MODIFIED_DESC; moreMenuOpen = false }
                        )
                        DropdownMenuItem(
                            text = { Text("Сортировка: По размеру") },
                            onClick = { sortMode = FileSortMode.SIZE_DESC; moreMenuOpen = false }
                        )
                    }
                }
            }
        }

        Spacer(Modifier.height(6.dp))
        OutlinedTextField(
            value = searchQuery,
            onValueChange = { searchQuery = it },
            singleLine = true,
            placeholder = { Text("Поиск файла…", fontSize = 12.sp) },
            modifier = Modifier.fillMaxWidth().padding(horizontal = 2.dp)
        )
        Spacer(Modifier.height(6.dp))
        HorizontalDivider(thickness = 1.dp, color = MaterialTheme.colorScheme.outline.copy(alpha = 0.65f))
        Spacer(Modifier.height(4.dp))

        if (flatRows.isEmpty()) {
            Text(
                text = if (searchQuery.isNotBlank()) "Ничего не найдено." else "Папка проекта пуста. Создайте файл или папку.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(10.dp)
            )
        } else {
            LazyColumn(modifier = Modifier.fillMaxWidth().weight(1f)) {
                items(flatRows, key = { it.node.id }) { row ->
                    val node = row.node
                    var menuOpen by remember { mutableStateOf(false) }
                    val isActive = node.relativePath == activeRelativePath
                    val isDirty = node.relativePath in dirtyRelativePaths
                    val isSelected = node.relativePath in selectedPaths

                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clip(RoundedCornerShape(8.dp))
                            .background(
                                when {
                                    isSelected -> MaterialTheme.colorScheme.primary.copy(alpha = 0.22f)
                                    isActive -> MaterialTheme.colorScheme.primary.copy(alpha = 0.14f)
                                    else -> Color.Transparent
                                }
                            )
                            .combinedClickable(
                                onClick = {
                                    if (multiSelectMode) {
                                        selectedPaths = if (isSelected) selectedPaths - node.relativePath else selectedPaths + node.relativePath
                                    } else if (node.isDirectory) {
                                        expandedPaths = if (node.relativePath in expandedPaths) {
                                            expandedPaths - node.relativePath
                                        } else {
                                            expandedPaths + node.relativePath
                                        }
                                    } else {
                                        onFileClick(node)
                                    }
                                },
                                onLongClick = { menuOpen = true }
                            )
                            .padding(vertical = 8.dp, horizontal = 6.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Spacer(Modifier.width((row.depth * 14).dp))
                        if (multiSelectMode) {
                            Icon(
                                imageVector = if (isSelected) Icons.Default.CheckBox else Icons.Default.CheckBoxOutlineBlank,
                                contentDescription = null,
                                modifier = Modifier.size(18.dp),
                                tint = if (isSelected) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            Spacer(Modifier.width(6.dp))
                        }
                        if (node.isDirectory) {
                            Icon(
                                imageVector = if (row.expanded) Icons.Default.KeyboardArrowDown else Icons.Default.KeyboardArrowRight,
                                contentDescription = null,
                                modifier = Modifier.size(16.dp),
                                tint = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            Icon(
                                imageVector = if (row.expanded) Icons.Default.FolderOpen else Icons.Default.Folder,
                                contentDescription = null,
                                modifier = Modifier.size(17.dp),
                                tint = MaterialTheme.colorScheme.primary.copy(alpha = 0.85f)
                            )
                        } else {
                            Spacer(Modifier.width(4.dp))
                            LanguageBadge(spec = badgeForFileName(node.name), size = 18.dp)
                        }
                        Spacer(Modifier.width(8.dp))
                        Column(modifier = Modifier.weight(1f)) {
                            Text(
                                text = node.name,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                                fontSize = 13.sp,
                                fontWeight = if (isActive) FontWeight.SemiBold else FontWeight.Normal,
                                color = if (isActive) MaterialTheme.colorScheme.primary
                                else MaterialTheme.colorScheme.onSurface
                            )
                            if (!node.isDirectory) {
                                Text(
                                    text = StandaloneFilesManager.formatSize(node.sizeBytes),
                                    fontSize = 10.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    maxLines = 1
                                )
                            }
                        }
                        if (isDirty) {
                            Box(
                                modifier = Modifier
                                    .padding(horizontal = 4.dp)
                                    .size(7.dp)
                                    .clip(CircleShape)
                                    .background(MaterialTheme.colorScheme.primary)
                            )
                        }
                        Box {
                            IconButton(
                                onClick = { menuOpen = true },
                                modifier = Modifier.size(30.dp)
                            ) {
                                Icon(
                                    Icons.Default.MoreVert,
                                    contentDescription = "Действия с ${node.name}",
                                    modifier = Modifier.size(16.dp)
                                )
                            }
                            val menuItems = buildList {
                                if (!node.isDirectory) {
                                    add(GlassMenuItem("Открыть", Icons.AutoMirrored.Filled.OpenInNew) { onFileClick(node) })
                                } else {
                                    add(GlassMenuItem("Новый файл", Icons.Default.Add) {
                                        targetParentPath = node.relativePath
                                        showCreateFileDialog = true
                                    })
                                    add(GlassMenuItem("Новая папка", Icons.Default.CreateNewFolder) {
                                        targetParentPath = node.relativePath
                                        showCreateFolderDialog = true
                                    })
                                }
                                add(GlassMenuItem("Переименовать", Icons.Default.DriveFileRenameOutline) { renameTarget = node })
                                add(GlassMenuItem("Копировать", Icons.Default.ContentCopy) { copyTarget = node })
                                add(GlassMenuItem("Переместить", Icons.Default.DriveFileMove) { moveTarget = node })
                                add(GlassMenuItem("Дублировать", Icons.Default.FileCopy) { onDuplicateNode(node) })
                                if (!node.isDirectory) {
                                    add(GlassMenuItem("Поделиться", Icons.Default.Share) { onShareNode(node) })
                                }
                                add(
                                    GlassMenuItem(
                                        label = if (isExternalSaf) "Удалить навсегда" else "Удалить",
                                        icon = Icons.Default.DeleteOutline,
                                        destructive = true
                                    ) { deleteTarget = node }
                                )
                            }
                            GlassContextMenu(
                                expanded = menuOpen,
                                onDismiss = { menuOpen = false },
                                items = menuItems
                            )
                        }
                    }
                }
            }
        }
    }

    if (showCreateFileDialog) {
        TextInputDialog(
            title = "Новый пустой файл",
            label = "Имя и расширение (0 байт, без шаблона)",
            initial = if (targetParentPath.isEmpty()) "" else "$targetParentPath/",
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
            initial = if (targetParentPath.isEmpty()) "" else "$targetParentPath/",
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
        TextInputDialog(
            title = "Копировать",
            label = "Относительный путь копии",
            initial = node.relativePath + ".copy",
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
        GlassDialog(
            title = "Удалить ${node.name}?",
            onDismiss = { deleteTarget = null },
            content = {
                Text(
                    text = when {
                        isExternalSaf -> "Внимание: для внешней SAF-папки файл будет удалён без возможности восстановления из корзины Koto Studio."
                        node.isDirectory -> "Папка и её содержимое будут перемещены в корзину (.koto-trash) с возможностью восстановления."
                        else -> "Файл «${node.relativePath}» (${StandaloneFilesManager.formatSize(node.sizeBytes)}) будет перемещён в корзину с возможностью восстановления."
                    },
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            },
            actions = {
                TextButton(onClick = { deleteTarget = null }) { Text("Отмена") }
                TextButton(onClick = {
                    deleteTarget = null
                    onDeleteNode(node)
                }) {
                    Text(
                        if (isExternalSaf) "Удалить навсегда" else "В корзину",
                        color = MaterialTheme.colorScheme.error
                    )
                }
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
    GlassDialog(
        title = title,
        onDismiss = onDismiss,
        content = {
            OutlinedTextField(
                value = value,
                onValueChange = { value = it },
                singleLine = true,
                label = { Text(label) },
                modifier = Modifier.fillMaxWidth()
            )
        },
        actions = {
            TextButton(onClick = onDismiss) { Text("Отмена") }
            TextButton(onClick = { onConfirm(value) }) { Text(confirmLabel) }
        }
    )
}
