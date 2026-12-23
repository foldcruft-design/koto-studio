package com.koto.studio.ui.screens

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
