package com.koto.studio.ui.screens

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
