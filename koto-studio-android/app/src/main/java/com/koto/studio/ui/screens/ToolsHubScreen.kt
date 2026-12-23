package com.koto.studio.ui.screens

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
