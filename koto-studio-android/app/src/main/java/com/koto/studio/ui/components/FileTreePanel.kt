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
import androidx.compose.material.icons.automirrored.filled.Sort
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.CreateNewFolder
import androidx.compose.material.icons.filled.Folder
import androidx.compose.material.icons.filled.FolderOpen
import androidx.compose.material.icons.filled.KeyboardArrowDown
import androidx.compose.material.icons.filled.KeyboardArrowRight
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.AlertDialog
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

private data class FlatTreeRow(val node: FileNode, val depth: Int, val expanded: Boolean)

@OptIn(ExperimentalFoundationApi::class)
@Composable
fun FileTreePanel(
    title: String,
    nodes: List<FileNode>,
    activeRelativePath: String? = null,
    dirtyRelativePaths: Set<String> = emptySet(),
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
    var sortMenuOpen by remember { mutableStateOf(false) }
    var showCreateFileDialog by remember { mutableStateOf(false) }
    var showCreateFolderDialog by remember { mutableStateOf(false) }
    var targetParentPath by remember { mutableStateOf("") }
    var renameTarget by remember { mutableStateOf<FileNode?>(null) }
    var copyTarget by remember { mutableStateOf<FileNode?>(null) }
    var moveTarget by remember { mutableStateOf<FileNode?>(null) }
    var deleteTarget by remember { mutableStateOf<FileNode?>(null) }

    val flatRows = remember(nodes, expandedPaths, searchQuery, sortMode) {
        val q = searchQuery.trim().lowercase()
        val cmp = when (sortMode) {
            FileSortMode.NAME_ASC -> compareBy<FileNode> { !it.isDirectory }.thenBy { it.name.lowercase() }
            FileSortMode.NAME_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.name.lowercase() }
            FileSortMode.MODIFIED_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.lastModifiedMillis }
            FileSortMode.SIZE_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.sizeBytes }
        }
        buildList {
            fun walk(items: List<FileNode>, depth: Int) {
                items.sortedWith(cmp).forEach { item ->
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
                    text = "ФАЙЛЫ ПРОЕКТА",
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
            IconButton(
                onClick = {
                    targetParentPath = ""
                    showCreateFileDialog = true
                },
                modifier = Modifier.size(34.dp)
            ) {
                Icon(Icons.Default.Add, contentDescription = "Новый пустой файл", modifier = Modifier.size(19.dp))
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
            Box {
                IconButton(onClick = { sortMenuOpen = true }, modifier = Modifier.size(34.dp)) {
                    Icon(Icons.AutoMirrored.Filled.Sort, contentDescription = "Сортировка", modifier = Modifier.size(18.dp))
                }
                DropdownMenu(expanded = sortMenuOpen, onDismissRequest = { sortMenuOpen = false }) {
                    DropdownMenuItem(text = { Text("Имя (A–Z)") }, onClick = { sortMode = FileSortMode.NAME_ASC; sortMenuOpen = false })
                    DropdownMenuItem(text = { Text("Имя (Z–A)") }, onClick = { sortMode = FileSortMode.NAME_DESC; sortMenuOpen = false })
                    DropdownMenuItem(text = { Text("Сначала новые") }, onClick = { sortMode = FileSortMode.MODIFIED_DESC; sortMenuOpen = false })
                    DropdownMenuItem(text = { Text("По размеру") }, onClick = { sortMode = FileSortMode.SIZE_DESC; sortMenuOpen = false })
                }
            }
            IconButton(onClick = onRefreshTree, modifier = Modifier.size(34.dp)) {
                Icon(Icons.Default.Refresh, contentDescription = "Обновить дерево", modifier = Modifier.size(17.dp))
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
        HorizontalDivider(thickness = 1.dp, color = MaterialTheme.colorScheme.outline)
        Spacer(Modifier.height(4.dp))

        if (flatRows.isEmpty()) {
            Text(
                text = if (searchQuery.isNotBlank()) "Ничего не найдено." else "Папка проекта пуста. Создайте первый пустой файл.",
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

                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clip(RoundedCornerShape(6.dp))
                            .background(
                                if (isActive) MaterialTheme.colorScheme.primary.copy(alpha = 0.14f)
                                else Color.Transparent
                            )
                            .combinedClickable(
                                onClick = {
                                    if (node.isDirectory) {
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
                            DropdownMenu(expanded = menuOpen, onDismissRequest = { menuOpen = false }) {
                                if (!node.isDirectory) {
                                    DropdownMenuItem(
                                        text = { Text("Открыть") },
                                        onClick = { menuOpen = false; onFileClick(node) }
                                    )
                                } else {
                                    DropdownMenuItem(
                                        text = { Text("Создать пустой файл") },
                                        onClick = {
                                            menuOpen = false
                                            targetParentPath = node.relativePath
                                            showCreateFileDialog = true
                                        }
                                    )
                                    DropdownMenuItem(
                                        text = { Text("Создать папку") },
                                        onClick = {
                                            menuOpen = false
                                            targetParentPath = node.relativePath
                                            showCreateFolderDialog = true
                                        }
                                    )
                                }
                                DropdownMenuItem(
                                    text = { Text("Переименовать") },
                                    onClick = { menuOpen = false; renameTarget = node }
                                )
                                DropdownMenuItem(
                                    text = { Text("Копировать") },
                                    onClick = { menuOpen = false; copyTarget = node }
                                )
                                DropdownMenuItem(
                                    text = { Text("Переместить") },
                                    onClick = { menuOpen = false; moveTarget = node }
                                )
                                DropdownMenuItem(
                                    text = { Text("Дублировать") },
                                    onClick = { menuOpen = false; onDuplicateNode(node) }
                                )
                                if (!node.isDirectory) {
                                    DropdownMenuItem(
                                        text = { Text("Поделиться") },
                                        onClick = { menuOpen = false; onShareNode(node) }
                                    )
                                }
                                DropdownMenuItem(
                                    text = { Text("Удалить в корзину", color = MaterialTheme.colorScheme.error) },
                                    onClick = { menuOpen = false; deleteTarget = node }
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
            title = "Новый пустой файл",
            label = "Имя и расширение (0 байт, без кода)",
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
        AlertDialog(
            onDismissRequest = { deleteTarget = null },
            title = { Text("Удалить ${node.name}?") },
            text = {
                Text(
                    if (node.isDirectory) "Папка и всё её содержимое будут перемещены в корзину (можно восстановить)."
                    else "Файл «${node.relativePath}» (${StandaloneFilesManager.formatSize(node.sizeBytes)}) будет перемещён в корзину."
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    deleteTarget = null
                    onDeleteNode(node)
                }) { Text("В корзину", color = MaterialTheme.colorScheme.error) }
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
