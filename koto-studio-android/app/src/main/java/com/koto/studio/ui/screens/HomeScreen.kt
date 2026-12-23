package com.koto.studio.ui.screens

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
