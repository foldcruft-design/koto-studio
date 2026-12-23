"""Generates RuntimesScreen, ToolsHubScreen, GitScreen, and CompanionScreen for Koto Studio 2.0."""

from typing import Dict


def get_ui_studio_tools_files() -> Dict[str, str]:
    base = "app/src/main/java/com/koto/studio/ui/screens"
    return {
        f"{base}/RuntimesScreen.kt": """package com.koto.studio.ui.screens

import androidx.compose.foundation.background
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
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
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
import com.koto.studio.runtime.LanguageProviderRegistry
import com.koto.studio.ui.components.LanguageBadge
import com.koto.studio.ui.components.badgeForLanguage
import com.koto.studio.ui.glass.GlassIconButton
import com.koto.studio.ui.glass.GlassStatusBadge
import com.koto.studio.ui.glass.GlassSurface
import com.koto.studio.ui.theme.KotoPalette
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

@Composable
fun RuntimesScreen(
    onCheckPythonVersion: () -> String,
    onBack: () -> Unit
) {
    val scope = rememberCoroutineScope()
    var pythonVersion by remember { mutableStateOf("Нажмите обновить для проверки CPython 3.12") }
    var checking by remember { mutableStateOf(false) }
    val capabilities = remember { LanguageProviderRegistry.all() }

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
                    Text("Среды выполнения", fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
                    Text(
                        "Редактирование, анализ и запуск разделены",
                        fontSize = 11.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
                GlassIconButton(
                    Icons.Default.Refresh,
                    "Проверить Python",
                    onClick = {
                        if (!checking) {
                            checking = true
                            scope.launch {
                                pythonVersion = withContext(Dispatchers.IO) { onCheckPythonVersion() }
                                checking = false
                            }
                        }
                    }
                )
            }
        }

        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(horizontal = 12.dp, vertical = 6.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            item {
                GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(18.dp)) {
                    Column(
                        modifier = Modifier.padding(14.dp),
                        verticalArrangement = Arrangement.spacedBy(6.dp)
                    ) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Text("Встроенный Python", fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
                            GlassStatusBadge("Активен", KotoPalette.RunGreen)
                        }
                        Text(
                            text = if (checking) "Проверка среды…" else pythonVersion,
                            fontSize = 12.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Text(
                            text = "Поддерживается выполнение .py, интерактивный input(), переменные окружения, изолированные pure-Python пакеты и встроенный Turtle Canvas.",
                            fontSize = 12.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }

            items(capabilities, key = { it.language.name }) { cap ->
                GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
                    Column(
                        modifier = Modifier.padding(14.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(10.dp)
                        ) {
                            LanguageBadge(spec = badgeForLanguage(cap.language), size = 24.dp)
                            Column(modifier = Modifier.weight(1f)) {
                                Text(cap.displayName, fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
                                Text(
                                    cap.runtimeVersionLabel,
                                    fontSize = 11.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                        }
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            GlassStatusBadge(
                                label = "Редактор",
                                color = if (cap.editingSupported) KotoPalette.CalmBlue else MaterialTheme.colorScheme.outline
                            )
                            GlassStatusBadge(
                                label = if (cap.analysisSupported) "Анализ" else "Без анализа",
                                color = if (cap.analysisSupported) KotoPalette.WarningAmber else MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            GlassStatusBadge(
                                label = if (cap.executionSupported) "Запуск" else "Только код",
                                color = if (cap.executionSupported) KotoPalette.RunGreen else MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                        Text(
                            text = cap.limitationNote,
                            fontSize = 12.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }
        }
    }
}
""",
        f"{base}/ToolsHubScreen.kt": """package com.koto.studio.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material.icons.filled.Build
import androidx.compose.material.icons.filled.Code
import androidx.compose.material.icons.filled.DeleteOutline
import androidx.compose.material.icons.filled.Draw
import androidx.compose.material.icons.filled.Folder
import androidx.compose.material.icons.filled.Hub
import androidx.compose.material.icons.filled.Inventory2
import androidx.compose.material.icons.filled.Memory
import androidx.compose.material.icons.filled.Preview
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material.icons.filled.Source
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.ui.glass.GlassNavDestination
import com.koto.studio.ui.glass.GlassNavigationBar
import com.koto.studio.ui.glass.GlassSurface

private data class ToolHubEntry(
    val id: String,
    val title: String,
    val subtitle: String,
    val icon: ImageVector,
    val onClick: () -> Unit
)

@Composable
fun ToolsHubScreen(
    activeProjectName: String?,
    turtleCount: Int,
    onNavigateTab: (String) -> Unit,
    onOpenMyFiles: () -> Unit,
    onOpenTrash: () -> Unit,
    onOpenRuntimes: () -> Unit,
    onOpenPackages: () -> Unit,
    onOpenGit: () -> Unit,
    onOpenPreview: () -> Unit,
    onOpenTurtle: () -> Unit,
    onOpenCompanion: () -> Unit
) {
    val entries = listOf(
        ToolHubEntry("runtimes", "Среды выполнения", "CPython 3.12, Web Preview и матрица языков", Icons.Default.Memory, onOpenRuntimes),
        ToolHubEntry("packages", "Пакеты Python", "PyPI, pure-Python колёса, stdlib и история", Icons.Default.Inventory2, onOpenPackages),
        ToolHubEntry("git", "Git", "Ветки, статус изменений, коммиты и клонирование", Icons.Default.Source, onOpenGit),
        ToolHubEntry("preview", "Предпросмотр", "HTML/CSS/JS, Markdown, изображения и SVG", Icons.Default.Preview, onOpenPreview),
        ToolHubEntry("turtle", "Turtle Canvas", if (turtleCount > 0) "Команд на холсте: $turtleCount" else "Android-холст для графики turtle", Icons.Default.Draw, onOpenTurtle),
        ToolHubEntry("companion", "Koto Companion Bridge", "Структура проекта, diff-патчи и откат (без LLM)", Icons.Default.Hub, onOpenCompanion),
        ToolHubEntry("files", "Мои файлы", "Отдельные скрипты вне проектов", Icons.Default.Folder, onOpenMyFiles),
        ToolHubEntry("trash", "Корзина", "Восстановление и очистка удалённых файлов", Icons.Default.DeleteOutline, onOpenTrash)
    )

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
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 16.dp, vertical = 14.dp),
            verticalArrangement = Arrangement.spacedBy(2.dp)
        ) {
            Text(
                text = "Инструменты",
                style = MaterialTheme.typography.headlineMedium,
                fontWeight = FontWeight.SemiBold
            )
            Text(
                text = if (!activeProjectName.isNullOrBlank()) "Активный проект: $activeProjectName"
                else "Общие инструменты Koto Studio 2.0",
                fontSize = 12.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }

        LazyColumn(
            modifier = Modifier.weight(1f),
            contentPadding = PaddingValues(horizontal = 14.dp, vertical = 4.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            items(entries, key = { it.id }) { item ->
                GlassSurface(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable { item.onClick() },
                    shape = RoundedCornerShape(18.dp)
                ) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 14.dp, vertical = 14.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        Icon(
                            imageVector = item.icon,
                            contentDescription = null,
                            tint = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.size(22.dp)
                        )
                        Column(modifier = Modifier.weight(1f)) {
                            Text(item.title, fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
                            Text(
                                item.subtitle,
                                fontSize = 12.sp,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                maxLines = 1
                            )
                        }
                        Icon(
                            Icons.AutoMirrored.Filled.KeyboardArrowRight,
                            contentDescription = null,
                            tint = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
            }
        }

        GlassNavigationBar(
            destinations = navDestinations,
            selectedId = "tools",
            onSelect = onNavigateTab
        )
    }
}
""",
        f"{base}/GitScreen.kt": """package com.koto.studio.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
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
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.CheckBox
import androidx.compose.material.icons.filled.CheckBoxOutlineBlank
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.core.AppResult
import com.koto.studio.git.GitRepoStatus
import com.koto.studio.git.GitWorkspaceManager
import com.koto.studio.ui.glass.GlassButton
import com.koto.studio.ui.glass.GlassDialog
import com.koto.studio.ui.glass.GlassIconButton
import com.koto.studio.ui.glass.GlassStatusBadge
import com.koto.studio.ui.glass.GlassSurface
import com.koto.studio.ui.theme.KotoPalette
import java.io.File

@Composable
fun GitScreen(
    projectName: String,
    projectDir: File,
    authorName: String,
    gitManager: GitWorkspaceManager,
    onBack: () -> Unit
) {
    var status by remember { mutableStateOf(gitManager.getStatus(projectDir)) }
    var commitMessage by remember { mutableStateOf("") }
    var feedback by remember { mutableStateOf<String?>(null) }
    var showBranchDialog by remember { mutableStateOf(false) }

    fun refresh() {
        status = gitManager.getStatus(projectDir)
    }

    LaunchedEffect(projectDir.absolutePath) { refresh() }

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
                    Text("Git • $projectName", fontWeight = FontWeight.SemiBold, fontSize = 16.sp, maxLines = 1)
                    Text(
                        if (status.isInitialized) "Ветка: ${status.branch}" else "Репозиторий не инициализирован",
                        fontSize = 11.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
                if (status.isInitialized) {
                    GlassIconButton(Icons.Default.Add, "Новая ветка", { showBranchDialog = true }, size = 34.dp, iconSize = 18.dp)
                }
                GlassIconButton(Icons.Default.Refresh, "Обновить статус", { refresh() }, size = 34.dp, iconSize = 17.dp)
            }
        }

        if (!feedback.isNullOrBlank()) {
            Text(
                text = feedback.orEmpty(),
                fontSize = 12.sp,
                color = MaterialTheme.colorScheme.primary,
                modifier = Modifier.padding(horizontal = 16.dp, vertical = 4.dp)
            )
        }

        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(12.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            if (!status.isInitialized) {
                item {
                    GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(18.dp)) {
                        Column(
                            modifier = Modifier.padding(18.dp),
                            verticalArrangement = Arrangement.spacedBy(10.dp)
                        ) {
                            Text("Локальный Git не настроен", fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
                            Text(
                                "Инициализация создаст структуру .git/ и .gitignore. Вы сможете отслеживать изменения, создавать ветки и локальные коммиты. Удалённая отправка push/pull требует внешнего Git-клиента или SSH.",
                                fontSize = 12.sp,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            GlassButton(
                                onClick = {
                                    when (val r = gitManager.initRepository(projectDir)) {
                                        is AppResult.Success -> {
                                            feedback = "Репозиторий инициализирован (main)"
                                            refresh()
                                        }
                                        is AppResult.Failure -> feedback = r.message
                                    }
                                },
                                accent = true
                            ) {
                                Text("Инициализировать Git")
                            }
                        }
                    }
                }
            } else {
                item {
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
                                Text("Ветки", fontWeight = FontWeight.SemiBold, fontSize = 14.sp)
                                if (!status.hasRemoteHint.isNullOrBlank()) {
                                    GlassStatusBadge("origin", KotoPalette.CalmBlue)
                                }
                            }
                            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                status.branches.forEach { branch ->
                                    val active = branch == status.branch
                                    GlassButton(
                                        onClick = {
                                            gitManager.switchBranch(projectDir, branch)
                                            refresh()
                                        },
                                        accent = active,
                                        contentPadding = PaddingValues(horizontal = 12.dp, vertical = 6.dp)
                                    ) {
                                        Text(branch, fontSize = 12.sp)
                                    }
                                }
                            }
                        }
                    }
                }

                item {
                    GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(18.dp)) {
                        Column(
                            modifier = Modifier.padding(14.dp),
                            verticalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            OutlinedTextField(
                                value = commitMessage,
                                onValueChange = { commitMessage = it },
                                singleLine = true,
                                label = { Text("Сообщение коммита") },
                                modifier = Modifier.fillMaxWidth()
                            )
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                GlassButton(onClick = {
                                    gitManager.stageAll(projectDir)
                                    refresh()
                                }) {
                                    Text("Индексировать всё", fontSize = 12.sp)
                                }
                                GlassButton(
                                    onClick = {
                                        when (val r = gitManager.commit(projectDir, commitMessage, authorName)) {
                                            is AppResult.Success -> {
                                                commitMessage = ""
                                                feedback = "Коммит ${r.value.id} сохранён"
                                                refresh()
                                            }
                                            is AppResult.Failure -> feedback = r.message
                                        }
                                    },
                                    enabled = status.changes.isNotEmpty(),
                                    accent = true
                                ) {
                                    Text("Коммит", fontSize = 12.sp)
                                }
                            }
                        }
                    }
                }

                item {
                    Text(
                        "Изменения (${status.changes.size})",
                        fontWeight = FontWeight.SemiBold,
                        fontSize = 14.sp,
                        modifier = Modifier.padding(horizontal = 4.dp)
                    )
                }

                if (status.changes.isEmpty()) {
                    item {
                        Text(
                            "Рабочее дерево чисто.",
                            fontSize = 12.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.padding(horizontal = 4.dp)
                        )
                    }
                } else {
                    items(status.changes, key = { it.relativePath }) { change ->
                        GlassSurface(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    gitManager.toggleStage(projectDir, change.relativePath)
                                    refresh()
                                },
                            shape = RoundedCornerShape(14.dp)
                        ) {
                            Row(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(horizontal = 12.dp, vertical = 10.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(10.dp)
                            ) {
                                Icon(
                                    if (change.staged) Icons.Default.CheckBox else Icons.Default.CheckBoxOutlineBlank,
                                    contentDescription = null,
                                    tint = if (change.staged) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                Text(
                                    text = change.relativePath,
                                    fontFamily = FontFamily.Monospace,
                                    fontSize = 12.sp,
                                    modifier = Modifier.weight(1f),
                                    maxLines = 1
                                )
                                GlassStatusBadge(
                                    label = change.kind.shortLabel,
                                    color = when (change.kind.shortLabel) {
                                        "D" -> KotoPalette.StopRed
                                        "M" -> KotoPalette.WarningAmber
                                        else -> KotoPalette.RunGreen
                                    }
                                )
                            }
                        }
                    }
                }

                item {
                    Text(
                        "История (${status.commits.size})",
                        fontWeight = FontWeight.SemiBold,
                        fontSize = 14.sp,
                        modifier = Modifier.padding(horizontal = 4.dp, vertical = 4.dp)
                    )
                }

                items(status.commits, key = { it.id }) { commit ->
                    GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(14.dp)) {
                        Column(
                            modifier = Modifier.padding(12.dp),
                            verticalArrangement = Arrangement.spacedBy(4.dp)
                        ) {
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween
                            ) {
                                Text(commit.message, fontWeight = FontWeight.Medium, fontSize = 13.sp, modifier = Modifier.weight(1f))
                                Text(commit.id, fontFamily = FontFamily.Monospace, fontSize = 11.sp, color = MaterialTheme.colorScheme.primary)
                            }
                            Text(
                                "${commit.branch} • ${commit.author} • файлов: ${commit.changedFiles.size}",
                                fontSize = 11.sp,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                    }
                }
            }
        }
    }

    if (showBranchDialog) {
        var name by remember { mutableStateOf("") }
        GlassDialog(
            title = "Новая ветка",
            onDismiss = { showBranchDialog = false },
            content = {
                OutlinedTextField(
                    value = name,
                    onValueChange = { name = it },
                    singleLine = true,
                    label = { Text("Название ветки") },
                    modifier = Modifier.fillMaxWidth()
                )
            },
            actions = {
                TextButton(onClick = { showBranchDialog = false }) { Text("Отмена") }
                GlassButton(
                    enabled = name.isNotBlank(),
                    accent = true,
                    onClick = {
                        when (val r = gitManager.createBranch(projectDir, name)) {
                            is AppResult.Success -> {
                                feedback = "Переключено на ветку $name"
                                showBranchDialog = false
                                refresh()
                            }
                            is AppResult.Failure -> feedback = r.message
                        }
                    }
                ) { Text("Создать") }
            }
        )
    }
}
""",
        f"{base}/CompanionScreen.kt": """package com.koto.studio.ui.screens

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
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Undo
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.core.AppResult
import com.koto.studio.integration.companion.CompanionWorkspaceService
import com.koto.studio.integration.companion.TestRunSummary
import com.koto.studio.ui.glass.GlassButton
import com.koto.studio.ui.glass.GlassIconButton
import com.koto.studio.ui.glass.GlassStatusBadge
import com.koto.studio.ui.glass.GlassSurface
import com.koto.studio.ui.theme.KotoPalette
import java.io.File

/**
 * Deterministic workspace inspector & patch-rollback bridge reserved for future
 * Koto Companion integration. Contains zero chatbots or LLM network calls.
 */
@Composable
fun CompanionScreen(
    projectName: String,
    projectDir: File,
    service: CompanionWorkspaceService,
    onBack: () -> Unit
) {
    var structure by remember(projectDir.absolutePath) { mutableStateOf(service.analyzeStructure(projectName, projectDir)) }
    var testSummary by remember { mutableStateOf<TestRunSummary?>(null) }
    var feedback by remember { mutableStateOf<String?>(null) }
    var rollbackCount by remember { mutableStateOf(service.rollbackHistory().size) }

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
                    Text("Koto Companion Bridge", fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
                    Text(
                        "Архитектурный контракт интеграции (без ИИ-чата)",
                        fontSize = 11.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
                GlassIconButton(
                    Icons.Default.Refresh,
                    "Пересканировать",
                    onClick = {
                        structure = service.analyzeStructure(projectName, projectDir)
                        rollbackCount = service.rollbackHistory().size
                    }
                )
            }
        }

        if (!feedback.isNullOrBlank()) {
            Text(
                text = feedback.orEmpty(),
                fontSize = 12.sp,
                color = MaterialTheme.colorScheme.primary,
                modifier = Modifier.padding(horizontal = 16.dp, vertical = 4.dp)
            )
        }

        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(12.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            item {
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
                            Text("Сводка проекта", fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
                            GlassStatusBadge("Готов к связке", KotoPalette.CalmBlue)
                        }
                        Text(
                            "Файлов: ${structure.totalFiles} • Папок: ${structure.totalDirectories} • Git: ${if (structure.hasGitRepo) "да" else "нет"} • requirements.txt: ${if (structure.hasRequirementsTxt) "да" else "нет"}",
                            fontSize = 12.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        if (structure.languagesBreakdown.isNotEmpty()) {
                            Text(
                                "Языки: " + structure.languagesBreakdown.entries.joinToString(", ") { "${it.key} (${it.value})" },
                                fontSize = 12.sp
                            )
                        }
                        if (structure.keyEntryFiles.isNotEmpty()) {
                            Text(
                                "Ключевые файлы: " + structure.keyEntryFiles.joinToString(", "),
                                fontFamily = FontFamily.Monospace,
                                fontSize = 11.sp,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                    }
                }
            }

            item {
                GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(18.dp)) {
                    Column(
                        modifier = Modifier.padding(14.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Text("Проверки и откат патчей", fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
                        Text(
                            "Любой внешний патч проходит через unified diff, требует явного подтверждения пользователя и сохраняет снимок для мгновенного отката.",
                            fontSize = 12.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            GlassButton(
                                onClick = {
                                    testSummary = service.runSupportedChecks(projectDir)
                                },
                                accent = true
                            ) {
                                Text("Запустить проверки", fontSize = 12.sp)
                            }
                            GlassButton(
                                onClick = {
                                    when (val r = service.undoLastPatch(projectDir)) {
                                        is AppResult.Success -> {
                                            feedback = "Откат выполнен: ${r.value}"
                                            rollbackCount = service.rollbackHistory().size
                                        }
                                        is AppResult.Failure -> feedback = r.message
                                    }
                                },
                                enabled = rollbackCount > 0
                            ) {
                                Icon(Icons.Default.Undo, null)
                                Text("Откат ($rollbackCount)", fontSize = 12.sp)
                            }
                        }
                        testSummary?.let { summary ->
                            Surface(
                                color = Color(0xFF0E1117),
                                shape = RoundedCornerShape(10.dp),
                                modifier = Modifier.fillMaxWidth()
                            ) {
                                Column(
                                    modifier = Modifier
                                        .horizontalScroll(rememberScrollState())
                                        .padding(10.dp),
                                    verticalArrangement = Arrangement.spacedBy(3.dp)
                                ) {
                                    Text(
                                        "Проверено файлов: ${summary.checkedFiles} | Ошибок: ${summary.errorCount} | Предупреждений: ${summary.warningCount}",
                                        fontFamily = FontFamily.Monospace,
                                        fontSize = 11.sp,
                                        color = Color(0xFFD6E0EC)
                                    )
                                    summary.details.forEach { line ->
                                        Text(
                                            line,
                                            fontFamily = FontFamily.Monospace,
                                            fontSize = 11.sp,
                                            color = if (line.startsWith("ERROR")) KotoPalette.StopRed else KotoPalette.WarningAmber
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
}
""",
    }
