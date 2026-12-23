"""Redesigned Koto Studio Mobile IDE screens: Home, Packages, Settings."""

from typing import Dict


def get_ui_screen_files() -> Dict[str, str]:
    base = "app/src/main/java/com/koto/studio"
    return {
        f"{base}/ui/screens/HomeScreen.kt": """package com.koto.studio.ui.screens

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.clickable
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
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.NoteAdd
import androidx.compose.material.icons.filled.Archive
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.CreateNewFolder
import androidx.compose.material.icons.filled.FolderOpen
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material.icons.filled.Star
import androidx.compose.material.icons.outlined.Code
import androidx.compose.material.icons.outlined.StarBorder
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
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
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.ProjectRecord
import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.ui.components.CreateProjectDialog
import com.koto.studio.ui.components.CreateQuickFileDialog
import com.koto.studio.ui.components.LanguageBadge
import com.koto.studio.ui.components.badgeForProjectLabel
import com.koto.studio.ui.theme.KotoPalette
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

@Composable
fun HomeScreen(
    projects: List<ProjectRecord>,
    fileCounts: Map<String, Int> = emptyMap(),
    onOpenProject: (ProjectRecord) -> Unit,
    onCreateQuickFile: (fileName: String, language: CodeLanguage, targetProjectId: String?) -> Unit,
    onCreateProject: (String, ProjectTemplateType) -> Unit,
    onOpenFolder: () -> Unit,
    onImportZip: () -> Unit,
    onToggleFavorite: (ProjectRecord) -> Unit,
    onRenameProject: (ProjectRecord, String) -> Unit,
    onExportProject: (ProjectRecord) -> Unit,
    onRemoveRecent: (ProjectRecord) -> Unit,
    onOpenSettings: () -> Unit
) {
    var searchVisible by remember { mutableStateOf(false) }
    var searchQuery by remember { mutableStateOf("") }
    var showCreateProject by remember { mutableStateOf(false) }
    var showCreateQuickFile by remember { mutableStateOf(false) }
    var renameTarget by remember { mutableStateOf<ProjectRecord?>(null) }
    var detailsTarget by remember { mutableStateOf<ProjectRecord?>(null) }

    val filtered = remember(projects, searchQuery) {
        val sorted = projects.sortedWith(
            compareByDescending<ProjectRecord> { it.isFavorite }
                .thenByDescending { it.modifiedAtMillis }
        )
        if (searchQuery.isBlank()) sorted
        else sorted.filter {
            it.name.contains(searchQuery, ignoreCase = true) ||
                it.language.contains(searchQuery, ignoreCase = true)
        }
    }

    val dateFormatter = remember { SimpleDateFormat("dd.MM.yyyy HH:mm", Locale.getDefault()) }

    Scaffold(
        containerColor = MaterialTheme.colorScheme.background,
        contentWindowInsets = WindowInsets(0, 0, 0, 0),
        topBar = {
            Column {
                TopAppBar(
                    colors = TopAppBarDefaults.topAppBarColors(
                        containerColor = MaterialTheme.colorScheme.background,
                        titleContentColor = MaterialTheme.colorScheme.onBackground
                    ),
                    title = {
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(10.dp)
                        ) {
                            Surface(
                                shape = RoundedCornerShape(7.dp),
                                color = MaterialTheme.colorScheme.primary.copy(alpha = 0.16f),
                                border = BorderStroke(1.dp, MaterialTheme.colorScheme.primary.copy(alpha = 0.4f))
                            ) {
                                Icon(
                                    imageVector = Icons.Outlined.Code,
                                    contentDescription = null,
                                    tint = MaterialTheme.colorScheme.primary,
                                    modifier = Modifier.padding(5.dp).size(18.dp)
                                )
                            }
                            Text(
                                text = "Koto Studio",
                                fontWeight = FontWeight.SemiBold,
                                fontSize = 18.sp,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis
                            )
                        }
                    },
                    actions = {
                        IconButton(onClick = {
                            searchVisible = !searchVisible
                            if (!searchVisible) searchQuery = ""
                        }) {
                            Icon(
                                imageVector = if (searchVisible) Icons.Default.Close else Icons.Default.Search,
                                contentDescription = "Поиск проектов"
                            )
                        }
                        IconButton(onClick = onOpenSettings) {
                            Icon(Icons.Default.Settings, contentDescription = "Настройки")
                        }
                    }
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
            contentPadding = PaddingValues(horizontal = 14.dp, vertical = 12.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            item {
                AnimatedVisibility(visible = searchVisible) {
                    OutlinedTextField(
                        value = searchQuery,
                        onValueChange = { searchQuery = it },
                        singleLine = true,
                        leadingIcon = { Icon(Icons.Default.Search, contentDescription = null) },
                        placeholder = { Text("Поиск по проектам…") },
                        modifier = Modifier.fillMaxWidth().padding(bottom = 4.dp)
                    )
                }
            }

            // Adaptive 2x2 Quick Action Grid
            item {
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        QuickActionTile(
                            icon = Icons.AutoMirrored.Filled.NoteAdd,
                            title = "Новый файл",
                            subtitle = "Быстрый скрипт",
                            accent = KotoPalette.CalmBlue,
                            onClick = { showCreateQuickFile = true },
                            modifier = Modifier.weight(1f)
                        )
                        QuickActionTile(
                            icon = Icons.Default.CreateNewFolder,
                            title = "Новый проект",
                            subtitle = "Из шаблона",
                            accent = KotoPalette.RunGreen,
                            onClick = { showCreateProject = true },
                            modifier = Modifier.weight(1f)
                        )
                    }
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        QuickActionTile(
                            icon = Icons.Default.FolderOpen,
                            title = "Открыть папку",
                            subtitle = "Через SAF",
                            accent = MaterialTheme.colorScheme.primary,
                            onClick = onOpenFolder,
                            modifier = Modifier.weight(1f)
                        )
                        QuickActionTile(
                            icon = Icons.Default.Archive,
                            title = "Импорт ZIP",
                            subtitle = "Распаковать проект",
                            accent = KotoPalette.WarningAmber,
                            onClick = onImportZip,
                            modifier = Modifier.weight(1f)
                        )
                    }
                }
            }

            item {
                Row(
                    modifier = Modifier.fillMaxWidth().padding(top = 6.dp),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(
                        text = "Недавние проекты",
                        fontSize = 13.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                    Text(
                        text = "${filtered.size}",
                        fontSize = 12.sp,
                        fontFamily = FontFamily.Monospace,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }

            if (filtered.isEmpty()) {
                item {
                    Surface(
                        shape = RoundedCornerShape(12.dp),
                        color = MaterialTheme.colorScheme.surface,
                        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Column(
                            modifier = Modifier.padding(24.dp),
                            horizontalAlignment = Alignment.CenterHorizontally,
                            verticalArrangement = Arrangement.spacedBy(6.dp)
                        ) {
                            Text(
                                text = if (searchQuery.isBlank()) "Проектов пока нет" else "Ничего не найдено",
                                fontSize = 15.sp,
                                fontWeight = FontWeight.Medium
                            )
                            Text(
                                text = if (searchQuery.isBlank()) {
                                    "Создайте новый файл или проект, чтобы начать работу."
                                } else {
                                    "Попробуйте другой поисковый запрос."
                                },
                                fontSize = 12.sp,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                    }
                }
            } else {
                items(filtered, key = { it.id }) { project ->
                    val count = fileCounts[project.id]
                    val dateLabel = remember(project.modifiedAtMillis) {
                        dateFormatter.format(Date(project.modifiedAtMillis))
                    }
                    ProjectCard(
                        project = project,
                        fileCount = count,
                        modifiedLabel = dateLabel,
                        onOpen = { onOpenProject(project) },
                        onToggleFavorite = { onToggleFavorite(project) },
                        onShowDetails = { detailsTarget = project },
                        onRename = { renameTarget = project },
                        onExport = { onExportProject(project) },
                        onRemove = { onRemoveRecent(project) }
                    )
                }
            }
        }
    }

    if (showCreateProject) {
        CreateProjectDialog(
            onCreate = { name, tpl ->
                showCreateProject = false
                onCreateProject(name, tpl)
            },
            onDismiss = { showCreateProject = false }
        )
    }

    if (showCreateQuickFile) {
        CreateQuickFileDialog(
            existingProjects = projects,
            onCreate = { fileName, language, targetProjectId ->
                showCreateQuickFile = false
                onCreateQuickFile(fileName, language, targetProjectId)
            },
            onDismiss = { showCreateQuickFile = false }
        )
    }

    renameTarget?.let { target ->
        var newName by remember(target.id) { mutableStateOf(target.name) }
        AlertDialog(
            onDismissRequest = { renameTarget = null },
            title = { Text("Переименовать проект") },
            text = {
                OutlinedTextField(
                    value = newName,
                    onValueChange = { newName = it },
                    singleLine = true,
                    label = { Text("Название") },
                    modifier = Modifier.fillMaxWidth()
                )
            },
            confirmButton = {
                TextButton(
                    enabled = newName.isNotBlank(),
                    onClick = {
                        onRenameProject(target, newName.trim())
                        renameTarget = null
                    }
                ) { Text("Сохранить") }
            },
            dismissButton = {
                TextButton(onClick = { renameTarget = null }) { Text("Отмена") }
            }
        )
    }

    detailsTarget?.let { target ->
        val count = fileCounts[target.id] ?: 0
        AlertDialog(
            onDismissRequest = { detailsTarget = null },
            title = { Text(target.name, maxLines = 2, overflow = TextOverflow.Ellipsis) },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    DetailLine("Язык", target.language)
                    DetailLine("Шаблон", target.templateType.title)
                    DetailLine("Файлов", count.toString())
                    DetailLine("Изменён", dateFormatter.format(Date(target.modifiedAtMillis)))
                    Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        Text(
                            text = "Расположение",
                            fontSize = 11.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Text(
                            text = target.locationUri,
                            fontSize = 11.sp,
                            fontFamily = FontFamily.Monospace,
                            color = MaterialTheme.colorScheme.onSurface
                        )
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = { detailsTarget = null }) { Text("Закрыть") }
            }
        )
    }
}

@Composable
private fun QuickActionTile(
    icon: ImageVector,
    title: String,
    subtitle: String,
    accent: Color,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Surface(
        modifier = modifier
            .height(82.dp)
            .clickable(onClick = onClick),
        shape = RoundedCornerShape(12.dp),
        color = MaterialTheme.colorScheme.surface,
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline)
    ) {
        Column(
            modifier = Modifier.fillMaxSize().padding(12.dp),
            verticalArrangement = Arrangement.SpaceBetween
        ) {
            Icon(
                imageVector = icon,
                contentDescription = null,
                tint = accent,
                modifier = Modifier.size(20.dp)
            )
            Column(verticalArrangement = Arrangement.spacedBy(1.dp)) {
                Text(
                    text = title,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis
                )
                Text(
                    text = subtitle,
                    fontSize = 11.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis
                )
            }
        }
    }
}

@Composable
private fun ProjectCard(
    project: ProjectRecord,
    fileCount: Int?,
    modifiedLabel: String,
    onOpen: () -> Unit,
    onToggleFavorite: () -> Unit,
    onShowDetails: () -> Unit,
    onRename: () -> Unit,
    onExport: () -> Unit,
    onRemove: () -> Unit
) {
    var menuExpanded by remember { mutableStateOf(false) }

    Surface(
        modifier = Modifier.fillMaxWidth().clickable(onClick = onOpen),
        shape = RoundedCornerShape(12.dp),
        color = MaterialTheme.colorScheme.surface,
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth().padding(start = 12.dp, top = 10.dp, bottom = 10.dp, end = 4.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            LanguageBadge(spec = badgeForProjectLabel(project.language), size = 34.dp)
            Spacer(Modifier.width(12.dp))
            Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Text(
                    text = project.name,
                    fontSize = 14.sp,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis
                )
                val countPart = if (fileCount != null) "$fileCount файл." else project.language
                Text(
                    text = "$countPart · $modifiedLabel",
                    fontSize = 11.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis
                )
            }
            IconButton(onClick = onToggleFavorite, modifier = Modifier.size(36.dp)) {
                Icon(
                    imageVector = if (project.isFavorite) Icons.Default.Star else Icons.Outlined.StarBorder,
                    contentDescription = "Избранное",
                    tint = if (project.isFavorite) KotoPalette.WarningAmber else MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.size(18.dp)
                )
            }
            Box {
                IconButton(onClick = { menuExpanded = true }, modifier = Modifier.size(36.dp)) {
                    Icon(
                        imageVector = Icons.Default.MoreVert,
                        contentDescription = "Меню проекта",
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.size(18.dp)
                    )
                }
                DropdownMenu(
                    expanded = menuExpanded,
                    onDismissRequest = { menuExpanded = false }
                ) {
                    DropdownMenuItem(text = { Text("Открыть") }, onClick = { menuExpanded = false; onOpen() })
                    DropdownMenuItem(text = { Text("Подробности") }, onClick = { menuExpanded = false; onShowDetails() })
                    DropdownMenuItem(text = { Text("Переименовать") }, onClick = { menuExpanded = false; onRename() })
                    DropdownMenuItem(text = { Text("Экспортировать ZIP") }, onClick = { menuExpanded = false; onExport() })
                    DropdownMenuItem(
                        text = { Text("Убрать из недавних", color = MaterialTheme.colorScheme.error) },
                        onClick = { menuExpanded = false; onRemove() }
                    )
                }
            }
        }
    }
}

@Composable
private fun DetailLine(label: String, value: String) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(label, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
        Spacer(Modifier.width(12.dp))
        Text(
            text = value,
            fontSize = 12.sp,
            fontWeight = FontWeight.Medium,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis
        )
    }
}
""",
        f"{base}/ui/screens/PackagesScreen.kt": """package com.koto.studio.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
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
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Download
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Save
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.ExposedDropdownMenuBox
import androidx.compose.material3.ExposedDropdownMenuDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.MenuAnchorType
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.InstalledPackageRecord
import com.koto.studio.domain.model.PackageCompatibility
import com.koto.studio.domain.model.PackageOperationState
import com.koto.studio.domain.model.PyPiPackageInfo
import com.koto.studio.ui.theme.KotoPalette

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun PackagesScreen(
    projectName: String,
    installedPackages: List<InstalledPackageRecord>,
    searchedPackage: PyPiPackageInfo?,
    operationState: PackageOperationState,
    requirementsText: String,
    onBack: () -> Unit,
    onRefresh: () -> Unit,
    onSearch: (String) -> Unit,
    onInstall: (packageName: String, version: String?) -> Unit,
    onUninstall: (packageName: String) -> Unit,
    onSaveRequirements: (String) -> Unit,
    onInstallRequirements: () -> Unit
) {
    var query by remember { mutableStateOf("") }
    var selectedVersion by remember(searchedPackage?.name) {
        mutableStateOf(searchedPackage?.latestVersion.orEmpty())
    }
    var versionMenuExpanded by remember { mutableStateOf(false) }
    var reqDraft by remember { mutableStateOf(requirementsText) }

    LaunchedEffect(requirementsText) {
        reqDraft = requirementsText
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
                        IconButton(onClick = onBack) {
                            Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Назад")
                        }
                    },
                    title = {
                        Column {
                            Text(
                                text = "Пакеты Python",
                                fontSize = 16.sp,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis
                            )
                            Text(
                                text = projectName,
                                fontSize = 11.sp,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis
                            )
                        }
                    },
                    actions = {
                        IconButton(onClick = onRefresh) {
                            Icon(Icons.Default.Refresh, contentDescription = "Обновить")
                        }
                    }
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
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            // Honest compatibility note
            item {
                Surface(
                    shape = RoundedCornerShape(10.dp),
                    color = MaterialTheme.colorScheme.surface,
                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Column(
                        modifier = Modifier.padding(12.dp),
                        verticalArrangement = Arrangement.spacedBy(4.dp)
                    ) {
                        Text(
                            text = "Изолированное окружение проекта (.koto-venv)",
                            fontSize = 12.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = MaterialTheme.colorScheme.primary
                        )
                        Text(
                            text = "Pure-Python пакеты (.whl py3-none-any) ставятся напрямую с PyPI. Встроены офлайн: requests, rich, sympy. Нативные ARM64-библиотеки (numpy, pillow, matplotlib) добавляются в Gradle (Chaquopy pip).",
                            fontSize = 11.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            lineHeight = 16.sp
                        )
                    }
                }
            }

            // PyPI search bar
            item {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    OutlinedTextField(
                        value = query,
                        onValueChange = { query = it },
                        singleLine = true,
                        label = { Text("Поиск на PyPI") },
                        placeholder = { Text("colorama, click, tabulate…") },
                        modifier = Modifier.weight(1f)
                    )
                    Button(
                        enabled = query.isNotBlank() && !operationState.busy,
                        onClick = { onSearch(query.trim()) },
                        colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primary),
                        modifier = Modifier.height(54.dp)
                    ) {
                        Icon(Icons.Default.Search, contentDescription = "Найти", modifier = Modifier.size(18.dp))
                    }
                }
            }

            // Active operation progress / logs / errors
            if (operationState.busy || operationState.lastError != null || operationState.lastLog != null) {
                item {
                    Surface(
                        shape = RoundedCornerShape(10.dp),
                        color = MaterialTheme.colorScheme.surface,
                        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Column(
                            modifier = Modifier.padding(12.dp),
                            verticalArrangement = Arrangement.spacedBy(6.dp)
                        ) {
                            if (operationState.busy) {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween
                                ) {
                                    Text(
                                        text = "${operationState.packageName}: ${operationState.stage}",
                                        fontSize = 12.sp,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis,
                                        modifier = Modifier.weight(1f)
                                    )
                                    Text(
                                        text = "${operationState.progressPercent}%",
                                        fontSize = 11.sp,
                                        fontFamily = FontFamily.Monospace
                                    )
                                }
                                LinearProgressIndicator(
                                    progress = { (operationState.progressPercent / 100f).coerceIn(0f, 1f) },
                                    modifier = Modifier.fillMaxWidth()
                                )
                            }
                            operationState.lastLog?.let { log ->
                                Text(
                                    text = log,
                                    fontSize = 11.sp,
                                    fontFamily = FontFamily.Monospace,
                                    color = KotoPalette.RunGreen
                                )
                            }
                            operationState.lastError?.let { err ->
                                Text(
                                    text = err,
                                    fontSize = 11.sp,
                                    fontFamily = FontFamily.Monospace,
                                    color = KotoPalette.StopRed
                                )
                            }
                        }
                    }
                }
            }

            // Search result card
            searchedPackage?.let { pkg ->
                item {
                    val installed = installedPackages.firstOrNull {
                        it.name.equals(pkg.name, ignoreCase = true)
                    }
                    val compatColor = when (pkg.compatibility) {
                        PackageCompatibility.PURE_PYTHON_RUNTIME_OK -> KotoPalette.RunGreen
                        PackageCompatibility.BUNDLED_IN_APK -> KotoPalette.CalmBlue
                        PackageCompatibility.NATIVE_BUILD_TIME_ONLY -> KotoPalette.WarningAmber
                        PackageCompatibility.UNKNOWN -> MaterialTheme.colorScheme.onSurfaceVariant
                    }
                    val compatText = when (pkg.compatibility) {
                        PackageCompatibility.PURE_PYTHON_RUNTIME_OK -> "Pure-Python · готов к установке"
                        PackageCompatibility.BUNDLED_IN_APK -> "Встроен в APK (Chaquopy)"
                        PackageCompatibility.NATIVE_BUILD_TIME_ONLY -> "Нативный ARM64 · нужен rebuild APK"
                        PackageCompatibility.UNKNOWN -> "Статус неизвестен"
                    }
                    Surface(
                        shape = RoundedCornerShape(12.dp),
                        color = MaterialTheme.colorScheme.surface,
                        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Column(
                            modifier = Modifier.padding(14.dp),
                            verticalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween,
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Text(
                                    text = pkg.name,
                                    fontSize = 16.sp,
                                    fontWeight = FontWeight.SemiBold,
                                    modifier = Modifier.weight(1f),
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis
                                )
                                Text(
                                    text = "v${pkg.latestVersion}",
                                    fontSize = 12.sp,
                                    fontFamily = FontFamily.Monospace,
                                    color = MaterialTheme.colorScheme.primary
                                )
                            }
                            if (pkg.summary.isNotBlank()) {
                                Text(
                                    text = pkg.summary,
                                    fontSize = 12.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                            Text(
                                text = compatText,
                                fontSize = 11.sp,
                                fontWeight = FontWeight.Medium,
                                color = compatColor
                            )
                            if (installed != null) {
                                Text(
                                    text = "Установлена версия: ${installed.version} (${installed.source})",
                                    fontSize = 11.sp,
                                    fontFamily = FontFamily.Monospace,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                            if (pkg.compatibilityNote.isNotBlank()) {
                                Text(
                                    text = pkg.compatibilityNote,
                                    fontSize = 11.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                            if (pkg.compatibility == PackageCompatibility.PURE_PYTHON_RUNTIME_OK) {
                                if (pkg.availableVersions.isNotEmpty()) {
                                    ExposedDropdownMenuBox(
                                        expanded = versionMenuExpanded,
                                        onExpandedChange = { versionMenuExpanded = it }
                                    ) {
                                        OutlinedTextField(
                                            value = selectedVersion.ifBlank { pkg.latestVersion },
                                            onValueChange = { selectedVersion = it },
                                            singleLine = true,
                                            label = { Text("Версия") },
                                            trailingIcon = {
                                                ExposedDropdownMenuDefaults.TrailingIcon(expanded = versionMenuExpanded)
                                            },
                                            modifier = Modifier
                                                .fillMaxWidth()
                                                .menuAnchor(MenuAnchorType.PrimaryNotEditable)
                                        )
                                        ExposedDropdownMenu(
                                            expanded = versionMenuExpanded,
                                            onDismissRequest = { versionMenuExpanded = false }
                                        ) {
                                            pkg.availableVersions.take(12).forEach { ver ->
                                                DropdownMenuItem(
                                                    text = { Text(ver, fontFamily = FontFamily.Monospace) },
                                                    onClick = {
                                                        selectedVersion = ver
                                                        versionMenuExpanded = false
                                                    }
                                                )
                                            }
                                        }
                                    }
                                }
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                                ) {
                                    Button(
                                        enabled = !operationState.busy,
                                        onClick = {
                                            onInstall(pkg.name, selectedVersion.takeIf { it.isNotBlank() })
                                        },
                                        colors = ButtonDefaults.buttonColors(containerColor = KotoPalette.RunGreen),
                                        modifier = Modifier.weight(1f)
                                    ) {
                                        Icon(Icons.Default.Download, contentDescription = null, modifier = Modifier.size(16.dp), tint = Color(0xFF06150A))
                                        Spacer(Modifier.width(6.dp))
                                        Text(
                                            text = if (installed != null) "Обновить" else "Установить",
                                            color = Color(0xFF06150A),
                                            maxLines = 1
                                        )
                                    }
                                    if (installed != null && installed.source != "bundled-chaquopy") {
                                        OutlinedButton(
                                            enabled = !operationState.busy,
                                            onClick = { onUninstall(installed.name) }
                                        ) {
                                            Text("Удалить", color = KotoPalette.StopRed, maxLines = 1)
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }

            // requirements.txt management
            item {
                Surface(
                    shape = RoundedCornerShape(12.dp),
                    color = MaterialTheme.colorScheme.surface,
                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Column(
                        modifier = Modifier.padding(14.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Text("requirements.txt", fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                        OutlinedTextField(
                            value = reqDraft,
                            onValueChange = { reqDraft = it },
                            minLines = 3,
                            maxLines = 6,
                            placeholder = { Text("colorama==0.4.6\\ntabulate") },
                            textStyle = androidx.compose.ui.text.TextStyle(
                                fontFamily = FontFamily.Monospace,
                                fontSize = 12.sp
                            ),
                            modifier = Modifier.fillMaxWidth()
                        )
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            OutlinedButton(
                                onClick = { onSaveRequirements(reqDraft) },
                                modifier = Modifier.weight(1f)
                            ) {
                                Icon(Icons.Default.Save, contentDescription = null, modifier = Modifier.size(16.dp))
                                Spacer(Modifier.width(6.dp))
                                Text("Сохранить", maxLines = 1, overflow = TextOverflow.Ellipsis)
                            }
                            Button(
                                enabled = !operationState.busy,
                                onClick = {
                                    onSaveRequirements(reqDraft)
                                    onInstallRequirements()
                                },
                                colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primary),
                                modifier = Modifier.weight(1f)
                            ) {
                                Text("Установить всё", maxLines = 1, overflow = TextOverflow.Ellipsis)
                            }
                        }
                    }
                }
            }

            // Installed packages header
            item {
                Row(
                    modifier = Modifier.fillMaxWidth().padding(top = 4.dp),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(
                        text = "Установленные пакеты",
                        fontSize = 13.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                    Text(
                        text = "${installedPackages.size}",
                        fontSize = 12.sp,
                        fontFamily = FontFamily.Monospace,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }

            if (installedPackages.isEmpty()) {
                item {
                    Text(
                        text = "В проекте пока нет установленных runtime-пакетов. Встроенные requests, rich и sympy доступны автоматически.",
                        fontSize = 12.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            } else {
                items(installedPackages, key = { "${it.name}:${it.version}" }) { rec ->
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
                            Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                                Text(
                                    text = "${rec.name}==${rec.version}",
                                    fontSize = 13.sp,
                                    fontFamily = FontFamily.Monospace,
                                    fontWeight = FontWeight.Medium,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis
                                )
                                Text(
                                    text = "${rec.source} · ${rec.files.size} файл.",
                                    fontSize = 11.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                            if (rec.source != "bundled-chaquopy") {
                                IconButton(
                                    enabled = !operationState.busy,
                                    onClick = { onUninstall(rec.name) }
                                ) {
                                    Icon(
                                        imageVector = Icons.Default.Delete,
                                        contentDescription = "Удалить ${rec.name}",
                                        tint = KotoPalette.StopRed,
                                        modifier = Modifier.size(18.dp)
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
""",
        f"{base}/settings/SettingsScreen.kt": """package com.koto.studio.settings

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
""",
    }
