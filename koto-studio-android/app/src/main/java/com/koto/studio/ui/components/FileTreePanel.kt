package com.koto.studio.ui.components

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
