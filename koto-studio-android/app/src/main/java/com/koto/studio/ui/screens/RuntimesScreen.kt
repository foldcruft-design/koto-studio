package com.koto.studio.ui.screens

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
