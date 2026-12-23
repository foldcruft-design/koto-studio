"""Dedicated 'Мои файлы' (Standalone files) and 'Корзина' (Trash) screen for Koto Studio."""

from typing import Dict


def get_ui_myfiles_files() -> Dict[str, str]:
    base = "app/src/main/java/com/koto/studio"
    return {
        f"{base}/ui/screens/MyFilesScreen.kt": """package com.koto.studio.ui.screens

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.background
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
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
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.automirrored.filled.DriveFileMove
import androidx.compose.material.icons.automirrored.filled.Sort
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.CheckBox
import androidx.compose.material.icons.filled.CheckBoxOutlineBlank
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.CreateNewFolder
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.DeleteForever
import androidx.compose.material.icons.filled.Folder
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.RestoreFromTrash
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.outlined.Inventory2
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Tab
import androidx.compose.material3.TabRow
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.FileSortMode
import com.koto.studio.domain.model.TrashItem
import com.koto.studio.domain.model.TrashItemKind
import com.koto.studio.filesystem.StandaloneFilesManager
import com.koto.studio.ui.components.LanguageBadge
import com.koto.studio.ui.components.badgeForFileName
import com.koto.studio.ui.theme.KotoPalette
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

@OptIn(ExperimentalMaterial3Api::class, ExperimentalFoundationApi::class)
@Composable
fun MyFilesScreen(
    initialTab: Int = 0,
    files: List<FileNode>,
    trashItems: List<TrashItem>,
    onBack: () -> Unit,
    onOpenStandaloneFile: (FileNode) -> Unit,
    onCreateEmptyFile: (String) -> Unit,
    onCreateFolder: (String) -> Unit,
    onRenameNode: (FileNode, String) -> Unit,
    onCopyNode: (FileNode, String) -> Unit,
    onMoveNode: (FileNode, String) -> Unit,
    onDuplicateNode: (FileNode) -> Unit,
    onShareNode: (FileNode) -> Unit,
    onDeleteNodes: (List<FileNode>) -> Unit,
    onBulkMoveNodes: (List<FileNode>, String) -> Unit,
    onRestoreTrashItem: (TrashItem) -> Unit,
    onDeleteTrashPermanently: (TrashItem) -> Unit,
    onEmptyTrash: () -> Unit
) {
    var selectedTab by remember(initialTab) { mutableIntStateOf(initialTab.coerceIn(0, 1)) }
    var searchVisible by remember { mutableStateOf(false) }
    var searchQuery by remember { mutableStateOf("") }
    var sortMode by remember { mutableStateOf(FileSortMode.MODIFIED_DESC) }
    var sortMenuOpen by remember { mutableStateOf(false) }
    var multiSelectMode by remember { mutableStateOf(false) }
    var selectedPaths by remember { mutableStateOf(setOf<String>()) }

    var showCreateFileDialog by remember { mutableStateOf(false) }
    var showCreateFolderDialog by remember { mutableStateOf(false) }
    var renameTarget by remember { mutableStateOf<FileNode?>(null) }
    var copyTarget by remember { mutableStateOf<FileNode?>(null) }
    var moveTarget by remember { mutableStateOf<FileNode?>(null) }
    var deleteConfirmNodes by remember { mutableStateOf<List<FileNode>?>(null) }
    var showBulkMoveDialog by remember { mutableStateOf(false) }
    var permanentDeleteTarget by remember { mutableStateOf<TrashItem?>(null) }
    var showEmptyTrashConfirm by remember { mutableStateOf(false) }

    val dateFormatter = remember { SimpleDateFormat("dd.MM.yyyy HH:mm", Locale.getDefault()) }

    val flatFiles = remember(files, searchQuery, sortMode) {
        val all = mutableListOf<FileNode>()
        fun walk(list: List<FileNode>) {
            list.forEach { node ->
                all.add(node)
                if (node.isDirectory) walk(node.children)
            }
        }
        walk(files)
        val q = searchQuery.trim().lowercase()
        val filtered = if (q.isEmpty()) all else all.filter {
            it.name.lowercase().contains(q) || it.relativePath.lowercase().contains(q)
        }
        val cmp = when (sortMode) {
            FileSortMode.NAME_ASC -> compareBy<FileNode> { !it.isDirectory }.thenBy { it.name.lowercase() }
            FileSortMode.NAME_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.name.lowercase() }
            FileSortMode.MODIFIED_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.lastModifiedMillis }
            FileSortMode.SIZE_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.sizeBytes }
        }
        filtered.sortedWith(cmp)
    }

    val filteredTrash = remember(trashItems, searchQuery) {
        val q = searchQuery.trim().lowercase()
        if (q.isEmpty()) trashItems else trashItems.filter { it.name.lowercase().contains(q) }
    }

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
                        IconButton(onClick = {
                            if (multiSelectMode) {
                                multiSelectMode = false
                                selectedPaths = emptySet()
                            } else onBack()
                        }) {
                            Icon(
                                imageVector = if (multiSelectMode) Icons.Default.Close else Icons.AutoMirrored.Filled.ArrowBack,
                                contentDescription = "Назад"
                            )
                        }
                    },
                    title = {
                        Text(
                            text = if (multiSelectMode) "Выбрано: ${selectedPaths.size}" else "Мои файлы",
                            fontSize = 17.sp,
                            fontWeight = FontWeight.SemiBold,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis
                        )
                    },
                    actions = {
                        if (multiSelectMode && selectedTab == 0) {
                            IconButton(
                                enabled = selectedPaths.isNotEmpty(),
                                onClick = { showBulkMoveDialog = true }
                            ) {
                                Icon(Icons.AutoMirrored.Filled.DriveFileMove, contentDescription = "Переместить выбранные")
                            }
                            IconButton(
                                enabled = selectedPaths.isNotEmpty(),
                                onClick = {
                                    deleteConfirmNodes = flatFiles.filter { it.relativePath in selectedPaths }
                                }
                            ) {
                                Icon(Icons.Default.Delete, contentDescription = "В корзину", tint = KotoPalette.StopRed)
                            }
                        } else {
                            IconButton(onClick = {
                                searchVisible = !searchVisible
                                if (!searchVisible) searchQuery = ""
                            }) {
                                Icon(
                                    imageVector = if (searchVisible) Icons.Default.Close else Icons.Default.Search,
                                    contentDescription = "Поиск"
                                )
                            }
                            if (selectedTab == 0) {
                                IconButton(onClick = { showCreateFileDialog = true }) {
                                    Icon(Icons.Default.Add, contentDescription = "Новый пустой файл")
                                }
                                IconButton(onClick = { showCreateFolderDialog = true }) {
                                    Icon(Icons.Default.CreateNewFolder, contentDescription = "Новая папка")
                                }
                                Box {
                                    IconButton(onClick = { sortMenuOpen = true }) {
                                        Icon(Icons.AutoMirrored.Filled.Sort, contentDescription = "Сортировка")
                                    }
                                    DropdownMenu(expanded = sortMenuOpen, onDismissRequest = { sortMenuOpen = false }) {
                                        DropdownMenuItem(text = { Text("Имя (A–Z)") }, onClick = { sortMode = FileSortMode.NAME_ASC; sortMenuOpen = false })
                                        DropdownMenuItem(text = { Text("Имя (Z–A)") }, onClick = { sortMode = FileSortMode.NAME_DESC; sortMenuOpen = false })
                                        DropdownMenuItem(text = { Text("Сначала новые") }, onClick = { sortMode = FileSortMode.MODIFIED_DESC; sortMenuOpen = false })
                                        DropdownMenuItem(text = { Text("По размеру") }, onClick = { sortMode = FileSortMode.SIZE_DESC; sortMenuOpen = false })
                                    }
                                }
                            } else if (trashItems.isNotEmpty()) {
                                TextButton(onClick = { showEmptyTrashConfirm = true }) {
                                    Text("Очистить", color = KotoPalette.StopRed, maxLines = 1, softWrap = false)
                                }
                            }
                        }
                    }
                )
                TabRow(
                    selectedTabIndex = selectedTab,
                    containerColor = MaterialTheme.colorScheme.surface
                ) {
                    Tab(
                        selected = selectedTab == 0,
                        onClick = { selectedTab = 0 },
                        text = { Text("Файлы (${flatFiles.size})", maxLines = 1, softWrap = false) }
                    )
                    Tab(
                        selected = selectedTab == 1,
                        onClick = {
                            selectedTab = 1
                            multiSelectMode = false
                            selectedPaths = emptySet()
                        },
                        text = { Text("Корзина (${trashItems.size})", maxLines = 1, softWrap = false) }
                    )
                }
                HorizontalDivider(color = MaterialTheme.colorScheme.outline)
            }
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .windowInsetsPadding(WindowInsets.navigationBars.union(WindowInsets.ime))
        ) {
            AnimatedVisibility(visible = searchVisible) {
                OutlinedTextField(
                    value = searchQuery,
                    onValueChange = { searchQuery = it },
                    singleLine = true,
                    leadingIcon = { Icon(Icons.Default.Search, contentDescription = null) },
                    placeholder = { Text(if (selectedTab == 0) "Поиск файлов…" else "Поиск в корзине…") },
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 8.dp)
                )
            }

            if (selectedTab == 0) {
                if (flatFiles.isEmpty()) {
                    EmptyStateBox(
                        title = if (searchQuery.isBlank()) "Нет отдельных файлов" else "Ничего не найдено",
                        subtitle = if (searchQuery.isBlank()) {
                            "Здесь хранятся одиночные скрипты вне проектов. Нажмите «+», чтобы создать пустой файл (0 байт)."
                        } else {
                            "Измените поисковый запрос."
                        }
                    )
                } else {
                    LazyColumn(
                        contentPadding = PaddingValues(14.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp),
                        modifier = Modifier.fillMaxSize()
                    ) {
                        items(flatFiles, key = { it.id }) { node ->
                            val isSelected = node.relativePath in selectedPaths
                            var menuOpen by remember { mutableStateOf(false) }
                            val modified = remember(node.lastModifiedMillis) {
                                dateFormatter.format(Date(node.lastModifiedMillis))
                            }
                            Surface(
                                shape = RoundedCornerShape(10.dp),
                                color = if (isSelected) MaterialTheme.colorScheme.primary.copy(alpha = 0.14f)
                                else MaterialTheme.colorScheme.surface,
                                border = BorderStroke(
                                    1.dp,
                                    if (isSelected) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.outline
                                ),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clip(RoundedCornerShape(10.dp))
                                    .combinedClickable(
                                        onClick = {
                                            if (multiSelectMode) {
                                                selectedPaths = if (isSelected) selectedPaths - node.relativePath
                                                else selectedPaths + node.relativePath
                                            } else if (!node.isDirectory) {
                                                onOpenStandaloneFile(node)
                                            }
                                        },
                                        onLongClick = {
                                            if (multiSelectMode) {
                                                selectedPaths = selectedPaths + node.relativePath
                                            } else {
                                                menuOpen = true
                                            }
                                        }
                                    )
                            ) {
                                Row(
                                    modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 10.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    if (multiSelectMode) {
                                        Icon(
                                            imageVector = if (isSelected) Icons.Default.CheckBox else Icons.Default.CheckBoxOutlineBlank,
                                            contentDescription = null,
                                            tint = if (isSelected) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant,
                                            modifier = Modifier.size(20.dp)
                                        )
                                        Spacer(Modifier.width(10.dp))
                                    }
                                    if (node.isDirectory) {
                                        Icon(
                                            imageVector = Icons.Default.Folder,
                                            contentDescription = null,
                                            tint = MaterialTheme.colorScheme.primary,
                                            modifier = Modifier.size(28.dp)
                                        )
                                    } else {
                                        LanguageBadge(spec = badgeForFileName(node.name), size = 28.dp)
                                    }
                                    Spacer(Modifier.width(12.dp))
                                    Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                                        Text(
                                            text = node.relativePath,
                                            fontSize = 14.sp,
                                            fontWeight = FontWeight.Medium,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis
                                        )
                                        Text(
                                            text = "${StandaloneFilesManager.formatSize(node.sizeBytes)} · $modified",
                                            fontSize = 11.sp,
                                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                                            maxLines = 1
                                        )
                                    }
                                    if (!multiSelectMode) {
                                        Box {
                                            IconButton(onClick = { menuOpen = true }, modifier = Modifier.size(34.dp)) {
                                                Icon(Icons.Default.MoreVert, contentDescription = "Меню", modifier = Modifier.size(18.dp))
                                            }
                                            DropdownMenu(expanded = menuOpen, onDismissRequest = { menuOpen = false }) {
                                                if (!node.isDirectory) {
                                                    DropdownMenuItem(
                                                        text = { Text("Открыть") },
                                                        onClick = { menuOpen = false; onOpenStandaloneFile(node) }
                                                    )
                                                }
                                                DropdownMenuItem(
                                                    text = { Text("Выбрать несколько") },
                                                    onClick = {
                                                        menuOpen = false
                                                        multiSelectMode = true
                                                        selectedPaths = setOf(node.relativePath)
                                                    }
                                                )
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
                                                    text = { Text("В корзину", color = MaterialTheme.colorScheme.error) },
                                                    onClick = { menuOpen = false; deleteConfirmNodes = listOf(node) }
                                                )
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            } else {
                if (filteredTrash.isEmpty()) {
                    EmptyStateBox(
                        title = "Корзина пуста",
                        subtitle = "Удалённые файлы, папки и внутренние проекты сохраняются здесь с возможностью восстановления."
                    )
                } else {
                    LazyColumn(
                        contentPadding = PaddingValues(14.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp),
                        modifier = Modifier.fillMaxSize()
                    ) {
                        items(filteredTrash, key = { it.id }) { item ->
                            val deletedAt = remember(item.deletedAtMillis) {
                                dateFormatter.format(Date(item.deletedAtMillis))
                            }
                            val kindLabel = when (item.kind) {
                                TrashItemKind.FILE -> "Файл"
                                TrashItemKind.DIRECTORY -> "Папка"
                                TrashItemKind.PROJECT -> "Проект"
                            }
                            Surface(
                                shape = RoundedCornerShape(10.dp),
                                color = MaterialTheme.colorScheme.surface,
                                border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline),
                                modifier = Modifier.fillMaxWidth()
                            ) {
                                Row(
                                    modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 10.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Box(
                                        modifier = Modifier
                                            .size(32.dp)
                                            .clip(RoundedCornerShape(6.dp))
                                            .background(MaterialTheme.colorScheme.surfaceVariant),
                                        contentAlignment = Alignment.Center
                                    ) {
                                        Icon(
                                            imageVector = if (item.kind == TrashItemKind.FILE) Icons.Outlined.Inventory2 else Icons.Default.Folder,
                                            contentDescription = null,
                                            tint = MaterialTheme.colorScheme.onSurfaceVariant,
                                            modifier = Modifier.size(18.dp)
                                        )
                                    }
                                    Spacer(Modifier.width(10.dp))
                                    Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                                        Text(
                                            text = item.name,
                                            fontSize = 14.sp,
                                            fontWeight = FontWeight.Medium,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis
                                        )
                                        val countInfo = if (item.kind != TrashItemKind.FILE) " · ${item.fileCount} файл." else ""
                                        Text(
                                            text = "$kindLabel$countInfo · ${StandaloneFilesManager.formatSize(item.sizeBytes)} · $deletedAt",
                                            fontSize = 11.sp,
                                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis
                                        )
                                    }
                                    IconButton(onClick = { onRestoreTrashItem(item) }) {
                                        Icon(
                                            Icons.Default.RestoreFromTrash,
                                            contentDescription = "Восстановить",
                                            tint = KotoPalette.RunGreen
                                        )
                                    }
                                    IconButton(onClick = { permanentDeleteTarget = item }) {
                                        Icon(
                                            Icons.Default.DeleteForever,
                                            contentDescription = "Удалить навсегда",
                                            tint = KotoPalette.StopRed
                                        )
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    if (showCreateFileDialog) {
        SimpleInputDialog(
            title = "Новый пустой файл",
            label = "Имя файла (0 байт, без шаблона)",
            initial = "script.py",
            confirmText = "Создать",
            onConfirm = {
                showCreateFileDialog = false
                if (it.isNotBlank()) onCreateEmptyFile(it.trim())
            },
            onDismiss = { showCreateFileDialog = false }
        )
    }
    if (showCreateFolderDialog) {
        SimpleInputDialog(
            title = "Новая папка",
            label = "Имя или относительный путь",
            initial = "scripts",
            confirmText = "Создать",
            onConfirm = {
                showCreateFolderDialog = false
                if (it.isNotBlank()) onCreateFolder(it.trim())
            },
            onDismiss = { showCreateFolderDialog = false }
        )
    }
    renameTarget?.let { node ->
        SimpleInputDialog(
            title = "Переименовать",
            label = "Новое имя",
            initial = node.name,
            confirmText = "Сохранить",
            onConfirm = {
                renameTarget = null
                if (it.isNotBlank()) onRenameNode(node, it.trim())
            },
            onDismiss = { renameTarget = null }
        )
    }
    copyTarget?.let { node ->
        SimpleInputDialog(
            title = "Копировать",
            label = "Путь копии",
            initial = node.relativePath + ".copy",
            confirmText = "Копировать",
            onConfirm = {
                copyTarget = null
                if (it.isNotBlank()) onCopyNode(node, it.trim())
            },
            onDismiss = { copyTarget = null }
        )
    }
    moveTarget?.let { node ->
        SimpleInputDialog(
            title = "Переместить",
            label = "Целевая папка (пусто = корень)",
            initial = "",
            confirmText = "Переместить",
            onConfirm = {
                moveTarget = null
                onMoveNode(node, it.trim())
            },
            onDismiss = { moveTarget = null }
        )
    }
    if (showBulkMoveDialog) {
        SimpleInputDialog(
            title = "Переместить выбранные (${selectedPaths.size})",
            label = "Целевая папка (пусто = корень)",
            initial = "",
            confirmText = "Переместить",
            onConfirm = { targetDir ->
                showBulkMoveDialog = false
                val nodesToMove = flatFiles.filter { it.relativePath in selectedPaths }
                onBulkMoveNodes(nodesToMove, targetDir.trim())
                multiSelectMode = false
                selectedPaths = emptySet()
            },
            onDismiss = { showBulkMoveDialog = false }
        )
    }
    deleteConfirmNodes?.let { nodes ->
        AlertDialog(
            onDismissRequest = { deleteConfirmNodes = null },
            title = { Text(if (nodes.size == 1) "Переместить в корзину?" else "Переместить ${nodes.size} об. в корзину?") },
            text = {
                val summary = if (nodes.size == 1) nodes.first().name else nodes.take(3).joinToString(", ") { it.name }
                Text("Объекты ($summary) будут перемещены в корзину с возможностью восстановления.")
            },
            confirmButton = {
                TextButton(onClick = {
                    deleteConfirmNodes = null
                    onDeleteNodes(nodes)
                    multiSelectMode = false
                    selectedPaths = emptySet()
                }) { Text("В корзину", color = MaterialTheme.colorScheme.error) }
            },
            dismissButton = {
                TextButton(onClick = { deleteConfirmNodes = null }) { Text("Отмена") }
            }
        )
    }
    permanentDeleteTarget?.let { item ->
        AlertDialog(
            onDismissRequest = { permanentDeleteTarget = null },
            title = { Text("Удалить навсегда?") },
            text = { Text("«${item.name}» будет удалён безвозвратно. Восстановление станет невозможным.") },
            confirmButton = {
                TextButton(onClick = {
                    permanentDeleteTarget = null
                    onDeleteTrashPermanently(item)
                }) { Text("Удалить навсегда", color = MaterialTheme.colorScheme.error) }
            },
            dismissButton = {
                TextButton(onClick = { permanentDeleteTarget = null }) { Text("Отмена") }
            }
        )
    }
    if (showEmptyTrashConfirm) {
        AlertDialog(
            onDismissRequest = { showEmptyTrashConfirm = false },
            title = { Text("Очистить корзину?") },
            text = { Text("Все элементы в корзине (${trashItems.size}) будут удалены навсегда.") },
            confirmButton = {
                TextButton(onClick = {
                    showEmptyTrashConfirm = false
                    onEmptyTrash()
                }) { Text("Очистить", color = MaterialTheme.colorScheme.error) }
            },
            dismissButton = {
                TextButton(onClick = { showEmptyTrashConfirm = false }) { Text("Отмена") }
            }
        )
    }
}

@Composable
private fun EmptyStateBox(title: String, subtitle: String) {
    Box(
        modifier = Modifier.fillMaxSize().padding(28.dp),
        contentAlignment = Alignment.Center
    ) {
        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Text(title, fontSize = 16.sp, fontWeight = FontWeight.SemiBold)
            Text(
                text = subtitle,
                fontSize = 12.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                fontFamily = FontFamily.SansSerif
            )
        }
    }
}

@Composable
private fun SimpleInputDialog(
    title: String,
    label: String,
    initial: String,
    confirmText: String,
    onConfirm: (String) -> Unit,
    onDismiss: () -> Unit
) {
    var value by remember(initial) { mutableStateOf(initial) }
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
            TextButton(onClick = { onConfirm(value) }) { Text(confirmText) }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) { Text("Отмена") }
        }
    )
}
""",
    }
