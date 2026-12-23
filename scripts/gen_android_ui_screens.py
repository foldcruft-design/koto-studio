"""Koto Studio 2.0 Dashboard (HomeScreen), overhauled 6-tab PackagesScreen, and 11-section SettingsScreen."""

from typing import Dict


def get_ui_screen_files() -> Dict[str, str]:
    base = "app/src/main/java/com/koto/studio/ui/screens"
    return {
        f"{base}/HomeScreen.kt": """package com.koto.studio.ui.screens

import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.background
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Sort
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Archive
import androidx.compose.material.icons.filled.Build
import androidx.compose.material.icons.filled.CloudDownload
import androidx.compose.material.icons.filled.Code
import androidx.compose.material.icons.filled.DeleteOutline
import androidx.compose.material.icons.filled.DriveFileRenameOutline
import androidx.compose.material.icons.filled.Folder
import androidx.compose.material.icons.filled.FolderOpen
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material.icons.filled.Star
import androidx.compose.material.icons.filled.StarBorder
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
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.ProjectRecord
import com.koto.studio.ui.components.LanguageBadge
import com.koto.studio.ui.components.badgeForProjectLabel
import com.koto.studio.ui.glass.GlassButton
import com.koto.studio.ui.glass.GlassContextMenu
import com.koto.studio.ui.glass.GlassDialog
import com.koto.studio.ui.glass.GlassIconButton
import com.koto.studio.ui.glass.GlassMenuItem
import com.koto.studio.ui.glass.GlassNavDestination
import com.koto.studio.ui.glass.GlassNavigationBar
import com.koto.studio.ui.glass.GlassProjectCard
import com.koto.studio.ui.glass.GlassStatusBadge
import com.koto.studio.ui.glass.GlassSurface
import com.koto.studio.ui.theme.KotoPalette
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

private enum class ProjectSort(val label: String) {
    RECENT("Недавние"),
    NAME("По имени"),
    FAVORITES("Избранные")
}

private enum class ProjectFilter(val label: String) {
    ALL("Все"),
    FAVORITES("Избранное"),
    RECENT("За 7 дней")
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
fun HomeScreen(
    projects: List<ProjectRecord>,
    projectLanguagesMap: Map<String, List<String>>,
    lastOpenedProject: ProjectRecord?,
    lastOpenedFilePath: String,
    onCreateProject: () -> Unit,
    onOpenFolder: () -> Unit,
    onImportZip: () -> Unit,
    onCloneGit: () -> Unit,
    onContinueLastFile: () -> Unit,
    onOpenProject: (ProjectRecord) -> Unit,
    onRenameProject: (ProjectRecord, String) -> Unit,
    onToggleFavorite: (ProjectRecord) -> Unit,
    onRemoveProject: (ProjectRecord) -> Unit,
    onNavigateTab: (String) -> Unit
) {
    var searchQuery by remember { mutableStateOf("") }
    var sortMode by remember { mutableStateOf(ProjectSort.RECENT) }
    var filterMode by remember { mutableStateOf(ProjectFilter.ALL) }
    var sortMenuOpen by remember { mutableStateOf(false) }
    var renameTarget by remember { mutableStateOf<ProjectRecord?>(null) }

    val weekAgo = remember { System.currentTimeMillis() - 7L * 24L * 3600L * 1000L }
    val filtered = remember(projects, searchQuery, sortMode, filterMode, projectLanguagesMap) {
        val q = searchQuery.trim().lowercase()
        val base = projects.filter { p ->
            val langs = projectLanguagesMap[p.id].orEmpty().joinToString(" ").lowercase()
            val matchesQuery = q.isEmpty() || p.name.lowercase().contains(q) || langs.contains(q)
            val matchesFilter = when (filterMode) {
                ProjectFilter.ALL -> true
                ProjectFilter.FAVORITES -> p.isFavorite
                ProjectFilter.RECENT -> p.modifiedAtMillis >= weekAgo
            }
            matchesQuery && matchesFilter
        }
        when (sortMode) {
            ProjectSort.RECENT -> base.sortedWith(compareByDescending<ProjectRecord> { it.isFavorite }.thenByDescending { it.modifiedAtMillis })
            ProjectSort.NAME -> base.sortedWith(compareByDescending<ProjectRecord> { it.isFavorite }.thenBy { it.name.lowercase() })
            ProjectSort.FAVORITES -> base.sortedWith(compareByDescending<ProjectRecord> { it.isFavorite }.thenByDescending { it.modifiedAtMillis })
        }
    }

    val navDestinations = listOf(
        GlassNavDestination("projects", "Проекты", Icons.Default.Folder),
        GlassNavDestination("workspace", "Среда", Icons.Default.Code),
        GlassNavDestination("tools", "Инструменты", Icons.Default.Build),
        GlassNavDestination("settings", "Настройки", Icons.Default.Settings)
    )

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(
                Brush.verticalGradient(
                    colors = listOf(
                        MaterialTheme.colorScheme.background,
                        MaterialTheme.colorScheme.background,
                        MaterialTheme.colorScheme.surface.copy(alpha = 0.45f)
                    )
                )
            )
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .statusBarsPadding()
        ) {
            // Minimal brand header
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 16.dp, vertical = 12.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    GlassSurface(
                        modifier = Modifier.size(34.dp),
                        shape = RoundedCornerShape(10.dp),
                        tintColor = MaterialTheme.colorScheme.primary.copy(alpha = 0.22f),
                        elevation = 4.dp
                    ) {
                        Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                            Icon(
                                imageVector = Icons.Default.Code,
                                contentDescription = null,
                                tint = MaterialTheme.colorScheme.primary,
                                modifier = Modifier.size(19.dp)
                            )
                        }
                    }
                    Column {
                        Text(
                            text = "Koto Studio",
                            style = MaterialTheme.typography.titleLarge,
                            fontWeight = FontWeight.SemiBold,
                            letterSpacing = (-0.2).sp
                        )
                        Text(
                            text = "Мобильная полиглотная IDE",
                            fontSize = 11.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
                Box {
                    GlassIconButton(Icons.AutoMirrored.Filled.Sort, "Сортировка", { sortMenuOpen = true }, size = 36.dp, iconSize = 18.dp)
                    DropdownMenu(expanded = sortMenuOpen, onDismissRequest = { sortMenuOpen = false }) {
                        ProjectSort.entries.forEach { s ->
                            DropdownMenuItem(
                                text = { Text(s.label) },
                                onClick = { sortMode = s; sortMenuOpen = false }
                            )
                        }
                    }
                }
            }

            LazyColumn(
                modifier = Modifier.weight(1f),
                contentPadding = PaddingValues(start = 14.dp, end = 14.dp, top = 4.dp, bottom = 14.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                item {
                    OutlinedTextField(
                        value = searchQuery,
                        onValueChange = { searchQuery = it },
                        singleLine = true,
                        leadingIcon = { Icon(Icons.Default.Search, contentDescription = null, modifier = Modifier.size(18.dp)) },
                        placeholder = { Text("Поиск проектов или языков…", fontSize = 13.sp) },
                        shape = RoundedCornerShape(16.dp),
                        modifier = Modifier.fillMaxWidth()
                    )
                }

                // Single primary accent CTA + 3 compact glass actions
                item {
                    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                        GlassButton(
                            onClick = onCreateProject,
                            accent = true,
                            shape = RoundedCornerShape(18.dp),
                            contentPadding = PaddingValues(horizontal = 18.dp, vertical = 15.dp),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Icon(Icons.Default.Add, contentDescription = null, modifier = Modifier.size(20.dp))
                            Text(
                                text = "Создать проект",
                                fontWeight = FontWeight.SemiBold,
                                fontSize = 15.sp,
                                maxLines = 1
                            )
                        }
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            CompactGlassAction(Icons.Default.FolderOpen, "Папка", onOpenFolder, Modifier.weight(1f))
                            CompactGlassAction(Icons.Default.Archive, "ZIP", onImportZip, Modifier.weight(1f))
                            CompactGlassAction(Icons.Default.CloudDownload, "Git", onCloneGit, Modifier.weight(1f))
                        }
                    }
                }

                // Continue last opened file card
                if (lastOpenedProject != null && lastOpenedFilePath.isNotBlank()) {
                    item {
                        GlassProjectCard(onClick = onContinueLastFile) {
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(10.dp)
                            ) {
                                Icon(
                                    Icons.Default.PlayArrow,
                                    contentDescription = null,
                                    tint = KotoPalette.RunGreen,
                                    modifier = Modifier.size(22.dp)
                                )
                                Column(modifier = Modifier.weight(1f)) {
                                    Text(
                                        text = "Продолжить работу",
                                        fontSize = 11.sp,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant
                                    )
                                    Text(
                                        text = "${lastOpenedProject.name} / ${lastOpenedFilePath.substringAfterLast('/')}",
                                        fontSize = 14.sp,
                                        fontWeight = FontWeight.SemiBold,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis
                                    )
                                }
                            }
                        }
                    }
                }

                // Filter chips row
                item {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        ProjectFilter.entries.forEach { f ->
                            val selected = f == filterMode
                            GlassButton(
                                onClick = { filterMode = f },
                                accent = selected,
                                shape = RoundedCornerShape(12.dp),
                                contentPadding = PaddingValues(horizontal = 12.dp, vertical = 7.dp)
                            ) {
                                Text(f.label, fontSize = 12.sp, maxLines = 1)
                            }
                        }
                        Spacer(Modifier.width(4.dp))
                        Text(
                            text = "${filtered.size}",
                            fontSize = 12.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.align(Alignment.CenterVertically)
                        )
                    }
                }

                if (filtered.isEmpty()) {
                    item {
                        GlassSurface(
                            modifier = Modifier.fillMaxWidth(),
                            shape = RoundedCornerShape(18.dp)
                        ) {
                            Column(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(24.dp),
                                horizontalAlignment = Alignment.CenterHorizontally,
                                verticalArrangement = Arrangement.spacedBy(6.dp)
                            ) {
                                Text(
                                    text = if (searchQuery.isNotBlank()) "Проекты не найдены" else "Пока нет проектов",
                                    fontWeight = FontWeight.SemiBold,
                                    fontSize = 15.sp
                                )
                                Text(
                                    text = "Нажмите «Создать проект» выше, откройте папку или импортируйте ZIP.",
                                    fontSize = 12.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                        }
                    }
                } else {
                    items(filtered, key = { it.id }) { project ->
                        val langs = projectLanguagesMap[project.id].orEmpty()
                        var menuOpen by remember { mutableStateOf(false) }

                        GlassSurface(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clip(RoundedCornerShape(18.dp))
                                .combinedClickable(
                                    onClick = { onOpenProject(project) },
                                    onLongClick = { menuOpen = true }
                                ),
                            shape = RoundedCornerShape(18.dp),
                            elevation = 6.dp
                        ) {
                            Column(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(14.dp),
                                verticalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    verticalAlignment = Alignment.CenterVertically,
                                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                                ) {
                                    LanguageBadge(
                                        spec = badgeForProjectLabel(langs.firstOrNull() ?: project.language),
                                        size = 30.dp
                                    )
                                    Column(modifier = Modifier.weight(1f)) {
                                        Text(
                                            text = project.name,
                                            fontWeight = FontWeight.SemiBold,
                                            fontSize = 15.sp,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis
                                        )
                                        Text(
                                            text = formatRelativeDate(project.modifiedAtMillis),
                                            fontSize = 11.sp,
                                            color = MaterialTheme.colorScheme.onSurfaceVariant
                                        )
                                    }
                                    IconButton(
                                        onClick = { onToggleFavorite(project) },
                                        modifier = Modifier.size(34.dp)
                                    ) {
                                        Icon(
                                            imageVector = if (project.isFavorite) Icons.Default.Star else Icons.Default.StarBorder,
                                            contentDescription = "Избранное",
                                            tint = if (project.isFavorite) KotoPalette.WarningAmber else MaterialTheme.colorScheme.onSurfaceVariant,
                                            modifier = Modifier.size(19.dp)
                                        )
                                    }
                                    Box {
                                        IconButton(
                                            onClick = { menuOpen = true },
                                            modifier = Modifier.size(34.dp)
                                        ) {
                                            Icon(Icons.Default.MoreVert, contentDescription = "Меню проекта", modifier = Modifier.size(18.dp))
                                        }
                                        GlassContextMenu(
                                            expanded = menuOpen,
                                            onDismiss = { menuOpen = false },
                                            items = listOf(
                                                GlassMenuItem("Открыть", Icons.Default.FolderOpen) { onOpenProject(project) },
                                                GlassMenuItem("Переименовать", Icons.Default.DriveFileRenameOutline) { renameTarget = project },
                                                GlassMenuItem(
                                                    if (project.isFavorite) "Убрать из избранного" else "В избранное",
                                                    if (project.isFavorite) Icons.Default.StarBorder else Icons.Default.Star
                                                ) { onToggleFavorite(project) },
                                                GlassMenuItem("Удалить из списка", Icons.Default.DeleteOutline, destructive = true) { onRemoveProject(project) }
                                            )
                                        )
                                    }
                                }
                                Row(
                                    modifier = Modifier.horizontalScroll(rememberScrollState()),
                                    horizontalArrangement = Arrangement.spacedBy(6.dp)
                                ) {
                                    if (langs.isEmpty()) {
                                        GlassStatusBadge("Пустой проект", MaterialTheme.colorScheme.onSurfaceVariant)
                                    } else {
                                        langs.take(4).forEach { langLabel ->
                                            GlassStatusBadge(langLabel, MaterialTheme.colorScheme.primary)
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }

            GlassNavigationBar(
                destinations = navDestinations,
                selectedId = "projects",
                onSelect = onNavigateTab
            )
        }
    }

    renameTarget?.let { target ->
        var text by remember(target.id) { mutableStateOf(target.name) }
        GlassDialog(
            title = "Переименовать проект",
            onDismiss = { renameTarget = null },
            content = {
                OutlinedTextField(
                    value = text,
                    onValueChange = { text = it },
                    singleLine = true,
                    label = { Text("Новое название") },
                    modifier = Modifier.fillMaxWidth()
                )
            },
            actions = {
                TextButton(onClick = { renameTarget = null }) { Text("Отмена") }
                GlassButton(
                    enabled = text.isNotBlank(),
                    accent = true,
                    onClick = {
                        renameTarget = null
                        onRenameProject(target, text.trim())
                    }
                ) { Text("Сохранить") }
            }
        )
    }
}

@Composable
private fun CompactGlassAction(
    icon: ImageVector,
    label: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    GlassButton(
        onClick = onClick,
        shape = RoundedCornerShape(14.dp),
        contentPadding = PaddingValues(horizontal = 10.dp, vertical = 11.dp),
        modifier = modifier
    ) {
        Icon(icon, contentDescription = null, modifier = Modifier.size(17.dp))
        Text(label, fontSize = 13.sp, maxLines = 1, softWrap = false)
    }
}

private fun formatRelativeDate(millis: Long): String {
    val diffMin = ((System.currentTimeMillis() - millis) / 60_000L).coerceAtLeast(0L)
    return when {
        diffMin < 1L -> "Только что"
        diffMin < 60L -> "$diffMin мин. назад"
        diffMin < 24L * 60L -> "${diffMin / 60L} ч. назад"
        else -> SimpleDateFormat("dd MMM yyyy", Locale("ru")).format(Date(millis))
    }
}
""",
        f"{base}/PackagesScreen.kt": """package com.koto.studio.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.DeleteOutline
import androidx.compose.material.icons.filled.Download
import androidx.compose.material.icons.filled.HelpOutline
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.Icon
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.core.AppResult
import com.koto.studio.domain.model.InstalledPackageRecord
import com.koto.studio.domain.model.PackageCompatibility
import com.koto.studio.domain.model.PackageOperationState
import com.koto.studio.domain.model.PyPiPackageInfo
import com.koto.studio.packages.InstallHistoryStore
import com.koto.studio.packages.PackageHistoryEntry
import com.koto.studio.packages.PackageManagerController
import com.koto.studio.packages.RequirementsParser
import com.koto.studio.packages.StdlibClassifier
import com.koto.studio.packages.WheelInstaller
import com.koto.studio.ui.glass.GlassButton
import com.koto.studio.ui.glass.GlassDialog
import com.koto.studio.ui.glass.GlassIconButton
import com.koto.studio.ui.glass.GlassStatusBadge
import com.koto.studio.ui.glass.GlassSurface
import com.koto.studio.ui.theme.KotoPalette
import kotlinx.coroutines.launch
import java.io.File

private enum class PackageTab(val label: String) {
    SEARCH("Поиск"),
    INSTALLED("Установленные"),
    UPDATES("Обновления"),
    DEPENDENCIES("Зависимости"),
    BUILT_IN("Встроенные"),
    HISTORY("История")
}

@Composable
fun PackagesScreen(
    projectName: String,
    projectDir: File,
    controller: PackageManagerController,
    historyStore: InstallHistoryStore,
    onOpenTurtleCanvas: () -> Unit = {},
    onBack: () -> Unit
) {
    val scope = rememberCoroutineScope()
    var selectedTab by remember { mutableStateOf(PackageTab.SEARCH) }
    var query by remember { mutableStateOf("") }
    var searchResult by remember { mutableStateOf<PyPiPackageInfo?>(null) }
    var installed by remember { mutableStateOf<List<InstalledPackageRecord>>(emptyList()) }
    var history by remember { mutableStateOf<List<PackageHistoryEntry>>(emptyList()) }
    var opState by remember { mutableStateOf(PackageOperationState()) }
    var showHelp by remember { mutableStateOf(false) }

    val reqFile = remember(projectDir.absolutePath) { File(projectDir, "requirements.txt") }
    val reqSpecs = remember(projectDir.absolutePath, selectedTab) {
        if (reqFile.exists()) RequirementsParser.parse(reqFile.readText()) else emptyList()
    }
    val stdlibModules = remember { StdlibClassifier.allModules() }

    fun refreshLocal() {
        installed = WheelInstaller.listInstalled(projectDir)
        history = historyStore.load(projectDir)
    }

    LaunchedEffect(projectDir.absolutePath) { refreshLocal() }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .statusBarsPadding()
            .navigationBarsPadding()
    ) {
        GlassSurface(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 12.dp, vertical = 8.dp),
            shape = RoundedCornerShape(18.dp)
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 8.dp, vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                GlassIconButton(Icons.AutoMirrored.Filled.ArrowBack, "Назад", onBack)
                Column(modifier = Modifier.weight(1f)) {
                    Text("Пакеты Python", fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
                    Text(
                        projectName,
                        fontSize = 11.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1
                    )
                }
                GlassIconButton(Icons.Default.HelpOutline, "Справка", { showHelp = true }, size = 34.dp, iconSize = 18.dp)
                GlassIconButton(Icons.Default.Refresh, "Обновить", { refreshLocal() }, size = 34.dp, iconSize = 18.dp)
            }
        }

        // Scrollable 6-section glass tab bar (no giant info wall)
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState())
                .padding(horizontal = 12.dp, vertical = 4.dp),
            horizontalArrangement = Arrangement.spacedBy(6.dp)
        ) {
            PackageTab.entries.forEach { tab ->
                GlassButton(
                    onClick = { selectedTab = tab },
                    accent = selectedTab == tab,
                    shape = RoundedCornerShape(12.dp),
                    contentPadding = PaddingValues(horizontal = 12.dp, vertical = 7.dp)
                ) {
                    Text(tab.label, fontSize = 12.sp, maxLines = 1, softWrap = false)
                }
            }
        }

        if (opState.busy || opState.lastError != null || opState.lastLog != null) {
            GlassSurface(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 12.dp, vertical = 4.dp),
                shape = RoundedCornerShape(14.dp)
            ) {
                Column(
                    modifier = Modifier.padding(12.dp),
                    verticalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    if (opState.busy) {
                        Text("${opState.packageName}: ${opState.stage}", fontSize = 12.sp, fontWeight = FontWeight.Medium)
                        LinearProgressIndicator(
                            progress = { opState.progressPercent / 100f },
                            modifier = Modifier.fillMaxWidth()
                        )
                    }
                    opState.lastError?.let {
                        Text(it, fontSize = 12.sp, color = MaterialTheme.colorScheme.error)
                    }
                    opState.lastLog?.let {
                        Text(it, fontSize = 12.sp, color = KotoPalette.RunGreen)
                    }
                }
            }
        }

        LazyColumn(
            modifier = Modifier.weight(1f),
            contentPadding = PaddingValues(12.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            when (selectedTab) {
                PackageTab.SEARCH -> {
                    item {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            OutlinedTextField(
                                value = query,
                                onValueChange = { query = it },
                                singleLine = true,
                                label = { Text("Пакет PyPI (напр. colorama, turtle)") },
                                modifier = Modifier.weight(1f)
                            )
                            GlassButton(
                                onClick = {
                                    if (query.isNotBlank() && !opState.busy) {
                                        opState = PackageOperationState(true, query.trim(), "Поиск…", 20)
                                        scope.launch {
                                            when (val r = controller.search(query)) {
                                                is AppResult.Success -> {
                                                    searchResult = r.value
                                                    opState = PackageOperationState()
                                                }
                                                is AppResult.Failure -> {
                                                    searchResult = null
                                                    opState = PackageOperationState(lastError = r.message)
                                                }
                                            }
                                        }
                                    }
                                },
                                accent = true,
                                contentPadding = PaddingValues(horizontal = 14.dp, vertical = 14.dp)
                            ) {
                                Icon(Icons.Default.Search, contentDescription = "Найти")
                            }
                        }
                    }

                    searchResult?.let { pkg ->
                        item {
                            val badgeColor = when (pkg.compatibility) {
                                PackageCompatibility.PURE_PYTHON_RUNTIME_OK -> KotoPalette.RunGreen
                                PackageCompatibility.BUNDLED_IN_APK -> KotoPalette.CalmBlue
                                else -> KotoPalette.WarningAmber
                            }
                            val badgeLabel = when (pkg.compatibility) {
                                PackageCompatibility.PURE_PYTHON_RUNTIME_OK -> "Совместим (pure-Python)"
                                PackageCompatibility.BUNDLED_IN_APK -> "Встроен / stdlib"
                                else -> "Требуется ARM64"
                            }
                            GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(18.dp)) {
                                Column(
                                    modifier = Modifier.padding(14.dp),
                                    verticalArrangement = Arrangement.spacedBy(8.dp)
                                ) {
                                    Row(
                                        modifier = Modifier.fillMaxWidth(),
                                        horizontalArrangement = Arrangement.SpaceBetween,
                                        verticalAlignment = Alignment.CenterVertically
                                    ) {
                                        Column(modifier = Modifier.weight(1f)) {
                                            Text(pkg.name, fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
                                            Text("Версия: ${pkg.latestVersion}", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                        }
                                        GlassStatusBadge(badgeLabel, badgeColor)
                                    }
                                    if (pkg.summary.isNotBlank()) {
                                        Text(pkg.summary, fontSize = 13.sp)
                                    }
                                    Text(pkg.compatibilityNote, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                        if (pkg.compatibility == PackageCompatibility.PURE_PYTHON_RUNTIME_OK) {
                                            GlassButton(
                                                onClick = {
                                                    scope.launch {
                                                        controller.install(projectDir, pkg.name, pkg.latestVersion, { opState = it })
                                                        refreshLocal()
                                                    }
                                                },
                                                enabled = !opState.busy,
                                                accent = true
                                            ) {
                                                Icon(Icons.Default.Download, null)
                                                Text("Установить", maxLines = 1)
                                            }
                                        }
                                        if (pkg.name.equals("turtle", ignoreCase = true)) {
                                            GlassButton(onClick = onOpenTurtleCanvas, accent = true) {
                                                Text("Открыть Turtle Canvas", maxLines = 1)
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }

                PackageTab.INSTALLED -> {
                    val runtimeOnly = installed.filter { it.source == "runtime-pypi" }
                    if (runtimeOnly.isEmpty()) {
                        item {
                            Text("В проект пока не установлены внешние pure-Python пакеты.", fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    } else {
                        items(runtimeOnly, key = { it.name }) { rec ->
                            GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
                                Row(
                                    modifier = Modifier.fillMaxWidth().padding(14.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Column(modifier = Modifier.weight(1f)) {
                                        Text(rec.name, fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
                                        Text("v${rec.version} • файлов: ${rec.files.size}", fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                    }
                                    GlassIconButton(
                                        Icons.Default.DeleteOutline,
                                        "Удалить пакет",
                                        tint = MaterialTheme.colorScheme.error,
                                        onClick = {
                                            WheelInstaller.uninstall(projectDir, rec.name)
                                            refreshLocal()
                                        }
                                    )
                                }
                            }
                        }
                    }
                }

                PackageTab.UPDATES -> {
                    val runtimeOnly = installed.filter { it.source == "runtime-pypi" }
                    item {
                        Text(
                            if (runtimeOnly.isEmpty()) "Нет установленных пакетов для проверки обновлений."
                            else "Нажмите «Проверить» рядом с пакетом для сверки с последней версией на PyPI.",
                            fontSize = 12.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                    items(runtimeOnly, key = { "upd_${it.name}" }) { rec ->
                        GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
                            Row(
                                modifier = Modifier.fillMaxWidth().padding(14.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                Column(modifier = Modifier.weight(1f)) {
                                    Text(rec.name, fontWeight = FontWeight.SemiBold)
                                    Text("Текущая версия: ${rec.version}", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                }
                                GlassButton(
                                    onClick = {
                                        scope.launch {
                                            controller.install(projectDir, rec.name, null, { opState = it })
                                            refreshLocal()
                                        }
                                    },
                                    enabled = !opState.busy
                                ) { Text("Обновить", fontSize = 12.sp) }
                            }
                        }
                    }
                }

                PackageTab.DEPENDENCIES -> {
                    item {
                        GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(18.dp)) {
                            Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                Text("requirements.txt", fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
                                Text(
                                    if (reqFile.exists()) "Найдено записей: ${reqSpecs.size}"
                                    else "Файл requirements.txt отсутствует в корне проекта.",
                                    fontSize = 12.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                if (reqFile.exists() && reqSpecs.isNotEmpty()) {
                                    GlassButton(
                                        onClick = {
                                            scope.launch {
                                                val logs = controller.installFromRequirements(projectDir, reqFile, { opState = it })
                                                opState = PackageOperationState(lastLog = logs.joinToString("\\n"))
                                                refreshLocal()
                                            }
                                        },
                                        enabled = !opState.busy,
                                        accent = true
                                    ) { Text("Установить зависимости") }
                                }
                            }
                        }
                    }
                    items(reqSpecs, key = { it.rawLine }) { spec ->
                        GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(14.dp)) {
                            Row(
                                modifier = Modifier.fillMaxWidth().padding(12.dp),
                                horizontalArrangement = Arrangement.SpaceBetween
                            ) {
                                Text(spec.name, fontWeight = FontWeight.Medium)
                                Text(spec.pinnedVersion ?: "latest", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                        }
                    }
                }

                PackageTab.BUILT_IN -> {
                    items(installed.filter { it.source == "bundled-chaquopy" }, key = { "b_${it.name}" }) { rec ->
                        GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(14.dp)) {
                            Row(
                                modifier = Modifier.fillMaxWidth().padding(12.dp),
                                horizontalArrangement = Arrangement.SpaceBetween,
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Text(rec.name, fontWeight = FontWeight.SemiBold)
                                GlassStatusBadge("Встроен в APK", KotoPalette.CalmBlue)
                            }
                        }
                    }
                    items(stdlibModules, key = { "std_${it.name}" }) { mod ->
                        GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(14.dp)) {
                            Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Text(mod.name, fontWeight = FontWeight.SemiBold)
                                    GlassStatusBadge(
                                        label = when {
                                            mod.hasTurtleCanvasShim -> "Turtle Canvas"
                                            mod.requiresTkGui -> "Нет GUI Tk"
                                            else -> "stdlib"
                                        },
                                        color = if (mod.requiresTkGui && !mod.hasTurtleCanvasShim) KotoPalette.WarningAmber else KotoPalette.RunGreen
                                    )
                                }
                                Text(mod.description, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                if (mod.hasTurtleCanvasShim) {
                                    GlassButton(onClick = onOpenTurtleCanvas, accent = true) {
                                        Text("Открыть Turtle Canvas", fontSize = 12.sp)
                                    }
                                }
                            }
                        }
                    }
                }

                PackageTab.HISTORY -> {
                    if (history.isEmpty()) {
                        item {
                            Text("История установок пуста.", fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    } else {
                        items(history, key = { it.id }) { entry ->
                            GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(14.dp)) {
                                Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                    Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                                        Text("${entry.packageName} ${entry.version}".trim(), fontWeight = FontWeight.Medium)
                                        GlassStatusBadge(entry.action.label, MaterialTheme.colorScheme.primary)
                                    }
                                    Text(entry.message, fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    if (showHelp) {
        GlassDialog(
            title = "Как работают пакеты Python",
            onDismiss = { showHelp = false },
            content = {
                Text(
                    "1. Pure-Python пакеты (wheel *-none-any.whl) скачиваются с PyPI, проверяются по SHA-256 и устанавливаются в изолированную папку проекта.\\n\\n" +
                        "2. Встроенные модули Python (math, json, random и др.) и requests/rich/sympy уже доступны без установки.\\n\\n" +
                        "3. Модуль turtle зависит от Tcl/Tk и не ставится с PyPI, но в Koto Studio работает встроенный Android Turtle Canvas с базовым набором команд.",
                    fontSize = 13.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            },
            actions = {
                GlassButton(onClick = { showHelp = false }, accent = true) { Text("Понятно") }
            }
        )
    }
}
""",
        f"{base}/SettingsScreen.kt": """package com.koto.studio.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Build
import androidx.compose.material.icons.filled.Code
import androidx.compose.material.icons.filled.Folder
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Slider
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.AccentColorOption
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.domain.model.TerminalColorScheme
import com.koto.studio.domain.model.UiDensityOption
import com.koto.studio.ui.glass.GlassButton
import com.koto.studio.ui.glass.GlassIconButton
import com.koto.studio.ui.glass.GlassNavDestination
import com.koto.studio.ui.glass.GlassNavigationBar
import com.koto.studio.ui.glass.GlassSurface

@Composable
fun SettingsScreen(
    settings: StudioSettings,
    onUpdateSettings: ((StudioSettings) -> StudioSettings) -> Unit,
    onOpenRuntimes: () -> Unit = {},
    onOpenTrash: () -> Unit = {},
    onNavigateTab: (String) -> Unit = {},
    onBack: () -> Unit
) {
    val navDestinations = listOf(
        GlassNavDestination("projects", "Проекты", Icons.Default.Folder),
        GlassNavDestination("workspace", "Среда", Icons.Default.Code),
        GlassNavDestination("tools", "Инструменты", Icons.Default.Build),
        GlassNavDestination("settings", "Настройки", Icons.Default.Settings)
    )

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .statusBarsPadding()
    ) {
        GlassSurface(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 12.dp, vertical = 8.dp),
            shape = RoundedCornerShape(18.dp)
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 8.dp, vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                GlassIconButton(Icons.AutoMirrored.Filled.ArrowBack, "Назад", onBack)
                Column(modifier = Modifier.weight(1f)) {
                    Text("Настройки", fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
                    Text("Koto Studio 2.0 • Koto Glass", fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
        }

        LazyColumn(
            modifier = Modifier.weight(1f),
            contentPadding = PaddingValues(horizontal = 12.dp, vertical = 6.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            // 1. Внешний вид & Koto Glass
            item {
                SettingsSection("Внешний вид и Koto Glass") {
                    Text("Тема оформления", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    AppThemeMode.entries.forEach { mode ->
                        SettingsChoiceRow(
                            title = mode.displayName,
                            selected = settings.themeMode == mode,
                            onClick = { onUpdateSettings { it.copy(themeMode = mode) } }
                        )
                    }
                    HorizontalDivider(color = MaterialTheme.colorScheme.outline.copy(alpha = 0.4f))
                    Text("Акцентный цвет", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        AccentColorOption.entries.forEach { accent ->
                            GlassButton(
                                onClick = { onUpdateSettings { it.copy(accentColor = accent) } },
                                accent = settings.accentColor == accent,
                                contentPadding = PaddingValues(horizontal = 9.dp, vertical = 6.dp)
                            ) {
                                Text(accent.displayName, fontSize = 11.sp, maxLines = 1)
                            }
                        }
                    }
                    HorizontalDivider(color = MaterialTheme.colorScheme.outline.copy(alpha = 0.4f))
                    SettingsSlider(
                        label = "Прозрачность стекла: ${(settings.glassOpacity * 100).toInt()}%",
                        value = settings.glassOpacity,
                        range = 0.45f..0.96f,
                        onChange = { v -> onUpdateSettings { it.copy(glassOpacity = v) } }
                    )
                    SettingsSlider(
                        label = "Радиус размытия: ${settings.glassBlurDp.toInt()} dp",
                        value = settings.glassBlurDp,
                        range = 0f..30f,
                        onChange = { v -> onUpdateSettings { it.copy(glassBlurDp = v) } }
                    )
                    SettingsSlider(
                        label = "Интенсивность преломления: ${(settings.glassRefractionIntensity * 100).toInt()}%",
                        value = settings.glassRefractionIntensity,
                        range = 0f..1f,
                        onChange = { v -> onUpdateSettings { it.copy(glassRefractionIntensity = v) } }
                    )
                    SettingsSwitchRow(
                        title = "Упрощённые эффекты стекла",
                        subtitle = "Повышает плавность на слабых GPU",
                        checked = settings.reducedGlassEffects,
                        onCheckedChange = { c -> onUpdateSettings { it.copy(reducedGlassEffects = c) } }
                    )
                    SettingsSwitchRow(
                        title = "Анимации интерфейса",
                        subtitle = "Плавные переходы и отклик кнопок",
                        checked = settings.animationsEnabled,
                        onCheckedChange = { c -> onUpdateSettings { it.copy(animationsEnabled = c) } }
                    )
                    UiDensityOption.entries.forEach { d ->
                        SettingsChoiceRow(
                            title = "Масштаб интерфейса: ${d.displayName}",
                            selected = settings.uiDensity == d,
                            onClick = { onUpdateSettings { it.copy(uiDensity = d) } }
                        )
                    }
                }
            }

            // 2. Редактор
            item {
                SettingsSection("Редактор") {
                    SettingsSlider(
                        label = "Размер шрифта кода: ${settings.fontSizeSp} sp",
                        value = settings.fontSizeSp.toFloat(),
                        range = 10f..28f,
                        onChange = { v -> onUpdateSettings { it.copy(fontSizeSp = v.toInt()) } }
                    )
                    SettingsSlider(
                        label = "Размер табуляции: ${settings.tabSize} пробелов",
                        value = settings.tabSize.toFloat(),
                        range = 2f..8f,
                        onChange = { v -> onUpdateSettings { it.copy(tabSize = v.toInt()) } }
                    )
                    SettingsSwitchRow("Подсветка синтаксиса", "TextMate по расширению файла", settings.syntaxHighlightingEnabled) { c ->
                        onUpdateSettings { it.copy(syntaxHighlightingEnabled = c) }
                    }
                    SettingsSwitchRow("Номера строк", "Отображать колонку номеров слева", settings.showLineNumbers) { c ->
                        onUpdateSettings { it.copy(showLineNumbers = c) }
                    }
                    SettingsSwitchRow("Перенос строк", "Переносить длинные строки по ширине", settings.wordWrap) { c ->
                        onUpdateSettings { it.copy(wordWrap = c) }
                    }
                    SettingsSwitchRow("Автодополнение", "Подсказки символов из грамматики", settings.autocompleteEnabled) { c ->
                        onUpdateSettings { it.copy(autocompleteEnabled = c) }
                    }
                    SettingsSwitchRow("Автосохранение", "Сохранять изменённые файлы автоматически", settings.autoSave) { c ->
                        onUpdateSettings { it.copy(autoSave = c) }
                    }
                    SettingsSwitchRow("Направляющие отступов", "Вертикальные линии вложенности", settings.showIndentGuides) { c ->
                        onUpdateSettings { it.copy(showIndentGuides = c) }
                    }
                    SettingsSwitchRow("Масштабирование жестом", "Pinch-to-zoom двумя пальцами", settings.pinchZoomEnabled) { c ->
                        onUpdateSettings { it.copy(pinchZoomEnabled = c) }
                    }
                }
            }

            // 3. Рабочие пространства
            item {
                SettingsSection("Рабочие пространства") {
                    SettingsSwitchRow("Восстанавливать вкладки", "Открывать прошлые файлы при входе", settings.restoreTabsOnLaunch) { c ->
                        onUpdateSettings { it.copy(restoreTabsOnLaunch = c) }
                    }
                    SettingsSwitchRow("Сохранять перед запуском", "Автосохранение всех файлов перед Run", settings.saveBeforeRun) { c ->
                        onUpdateSettings { it.copy(saveBeforeRun = c) }
                    }
                    SettingsSwitchRow("Показывать скрытые файлы", "Отображать dotfiles (.gitignore, .env)", settings.showHiddenFiles) { c ->
                        onUpdateSettings { it.copy(showHiddenFiles = c) }
                    }
                    SettingsSwitchRow("Закрывать проводник при выборе", "Удобнее на небольшом экране", settings.autoCloseDrawerOnSelect) { c ->
                        onUpdateSettings { it.copy(autoCloseDrawerOnSelect = c) }
                    }
                }
            }

            // 4. Среды выполнения
            item {
                SettingsSection("Среды выполнения") {
                    Text(
                        "Встроен CPython 3.12 (Chaquopy), Web Preview и Turtle Canvas. Откройте матрицу для подробного статуса каждого языка.",
                        fontSize = 12.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                    GlassButton(onClick = onOpenRuntimes) {
                        Text("Открыть среды выполнения")
                    }
                }
            }

            // 5. Пакеты
            item {
                SettingsSection("Пакеты") {
                    Text(
                        "Pure-Python пакеты изолируются внутри каждого проекта в .koto-venv/site-packages. Управление доступно в разделе «Инструменты → Пакеты Python».",
                        fontSize = 12.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }

            // 6. Терминал
            item {
                SettingsSection("Терминал") {
                    SettingsSlider(
                        label = "Размер шрифта терминала: ${settings.terminalFontSizeSp} sp",
                        value = settings.terminalFontSizeSp.toFloat(),
                        range = 9f..20f,
                        onChange = { v -> onUpdateSettings { it.copy(terminalFontSizeSp = v.toInt()) } }
                    )
                    TerminalColorScheme.entries.forEach { scheme ->
                        SettingsChoiceRow(
                            title = "Цветовая схема: ${scheme.displayName}",
                            selected = settings.terminalColorScheme == scheme,
                            onClick = { onUpdateSettings { it.copy(terminalColorScheme = scheme) } }
                        )
                    }
                    SettingsSwitchRow("Автооткрытие при запуске", "Показывать панель вывода при Run", settings.terminalAutoOpenOnRun) { c ->
                        onUpdateSettings { it.copy(terminalAutoOpenOnRun = c) }
                    }
                    SettingsSwitchRow("Очищать перед запуском", "Сбрасывать прошлый вывод", settings.terminalClearBeforeRun) { c ->
                        onUpdateSettings { it.copy(terminalClearBeforeRun = c) }
                    }
                    SettingsSwitchRow("Автопрокрутка", "Следовать за новыми строками вывода", settings.terminalAutoScroll) { c ->
                        onUpdateSettings { it.copy(terminalAutoScroll = c) }
                    }
                }
            }

            // 7. Git
            item {
                SettingsSection("Git") {
                    OutlinedTextField(
                        value = settings.gitAuthorName,
                        onValueChange = { v -> onUpdateSettings { it.copy(gitAuthorName = v) } },
                        singleLine = true,
                        label = { Text("Имя автора коммитов") },
                        modifier = Modifier.fillMaxWidth()
                    )
                    OutlinedTextField(
                        value = settings.gitAuthorEmail,
                        onValueChange = { v -> onUpdateSettings { it.copy(gitAuthorEmail = v) } },
                        singleLine = true,
                        label = { Text("Email (опционально)") },
                        modifier = Modifier.fillMaxWidth()
                    )
                }
            }

            // 8. Хранение файлов
            item {
                SettingsSection("Хранение файлов") {
                    SettingsSwitchRow("Подтверждать удаление в корзину", "Защищает от случайного удаления", settings.confirmDeleteToTrash) { c ->
                        onUpdateSettings { it.copy(confirmDeleteToTrash = c) }
                    }
                    GlassButton(onClick = onOpenTrash) {
                        Text("Открыть корзину")
                    }
                }
            }

            // 9. Резервные копии
            item {
                SettingsSection("Резервные копии") {
                    Text(
                        "Резервные ZIP-копии проектов сохраняются локально без передачи во внешние сервисы.",
                        fontSize = 12.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }

            // 10. Производительность
            item {
                SettingsSection("Производительность") {
                    SettingsSwitchRow("Режим 120 Гц", "Плавная прокрутка и жесты на AMOLED 120Hz", settings.highRefreshRateMode) { c ->
                        onUpdateSettings { it.copy(highRefreshRateMode = c) }
                    }
                    SettingsSlider(
                        label = "Порог большого файла: ${settings.largeFileThresholdKb} КБ",
                        value = settings.largeFileThresholdKb.toFloat(),
                        range = 128f..4096f,
                        onChange = { v -> onUpdateSettings { it.copy(largeFileThresholdKb = v.toInt()) } }
                    )
                }
            }

            // 11. О приложении
            item {
                SettingsSection("О приложении") {
                    Text("Koto Studio 2.0", fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
                    Text(
                        "Проектно-ориентированная полиглотная мобильная IDE на базе Sora Editor 0.23.6, Chaquopy 17.2 (Python 3.12) и дизайн-системы Koto Glass.",
                        fontSize = 12.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }
        }

        GlassNavigationBar(
            destinations = navDestinations,
            selectedId = "settings",
            onSelect = onNavigateTab
        )
    }
}

@Composable
private fun SettingsSection(
    title: String,
    content: @Composable () -> Unit
) {
    GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(18.dp)) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(14.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Text(title, fontWeight = FontWeight.SemiBold, fontSize = 15.sp, color = MaterialTheme.colorScheme.primary)
            content()
        }
    }
}

@Composable
private fun SettingsSwitchRow(
    title: String,
    subtitle: String,
    checked: Boolean,
    onCheckedChange: (Boolean) -> Unit
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onCheckedChange(!checked) }
            .padding(vertical = 2.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.SpaceBetween
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text(title, fontSize = 14.sp)
            Text(subtitle, fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        Switch(checked = checked, onCheckedChange = onCheckedChange)
    }
}

@Composable
private fun SettingsChoiceRow(
    title: String,
    selected: Boolean,
    onClick: () -> Unit
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onClick() }
            .padding(vertical = 5.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(
            text = title,
            fontSize = 13.sp,
            fontWeight = if (selected) FontWeight.SemiBold else FontWeight.Normal,
            color = if (selected) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurface
        )
        if (selected) {
            Text("Выбрано", fontSize = 11.sp, color = MaterialTheme.colorScheme.primary)
        }
    }
}

@Composable
private fun SettingsSlider(
    label: String,
    value: Float,
    range: ClosedFloatingPointRange<Float>,
    onChange: (Float) -> Unit
) {
    Column {
        Text(label, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
        Slider(value = value, onValueChange = onChange, valueRange = range)
    }
}
""",
    }
