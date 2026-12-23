package com.koto.studio.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ContentCopy
import androidx.compose.material.icons.filled.DeleteOutline
import androidx.compose.material.icons.filled.ExpandLess
import androidx.compose.material.icons.filled.ExpandMore
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Send
import androidx.compose.material.icons.filled.Stop
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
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
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.ConsoleEntry
import com.koto.studio.domain.model.ConsoleStreamType
import com.koto.studio.domain.model.DiagnosticItem
import com.koto.studio.domain.model.DiagnosticSeverity
import com.koto.studio.domain.model.InstalledPackageRecord
import com.koto.studio.domain.model.PackageCompatibility
import com.koto.studio.domain.model.PackageOperationState
import com.koto.studio.domain.model.PyPiPackageInfo
import com.koto.studio.domain.model.RunState
import com.koto.studio.ui.theme.KotoPalette

enum class BottomPanelTab(val label: String) {
    OUTPUT("Output"),
    PYTHON("Python Console"),
    PROBLEMS("Problems"),
    BUILD("Build"),
    PACKAGES("Packages")
}

@Composable
fun IdeBottomPanel(
    selectedTab: BottomPanelTab,
    expanded: Boolean,
    consoleEntries: List<ConsoleEntry>,
    runState: RunState,
    pendingPrompt: String?,
    diagnostics: List<DiagnosticItem>,
    runtimeStatusLine: String,
    installedPackages: List<InstalledPackageRecord>,
    searchedPackage: PyPiPackageInfo?,
    packageOp: PackageOperationState,
    onSelectTab: (BottomPanelTab) -> Unit,
    onToggleExpanded: () -> Unit,
    onSubmitInput: (String) -> Unit,
    onStopRun: () -> Unit,
    onRestartRun: () -> Unit,
    onClearConsole: () -> Unit,
    onDiagnosticClick: (DiagnosticItem) -> Unit,
    onSearchPackage: (String) -> Unit,
    onInstallPackage: (String, String?) -> Unit,
    onUninstallPackage: (String) -> Unit,
    onInstallRequirements: () -> Unit,
    modifier: Modifier = Modifier
) {
    val clipboard = LocalClipboardManager.current

    Column(
        modifier = modifier
            .fillMaxWidth()
            .background(MaterialTheme.colorScheme.surface)
    ) {
        // Tab bar header
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState())
                .padding(horizontal = 6.dp, vertical = 2.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            BottomPanelTab.entries.forEach { tab ->
                val active = tab == selectedTab && expanded
                val badge = when (tab) {
                    BottomPanelTab.PROBLEMS -> if (diagnostics.isNotEmpty()) " (${diagnostics.size})" else ""
                    BottomPanelTab.PACKAGES -> " (${installedPackages.size})"
                    else -> ""
                }
                Text(
                    text = tab.label + badge,
                    fontSize = 12.sp,
                    fontWeight = if (active) FontWeight.SemiBold else FontWeight.Normal,
                    color = if (active) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier
                        .clickable {
                            if (selectedTab == tab) onToggleExpanded()
                            else {
                                onSelectTab(tab)
                                if (!expanded) onToggleExpanded()
                            }
                        }
                        .padding(horizontal = 10.dp, vertical = 8.dp)
                )
            }
            Spacer(Modifier.weight(1f))
            IconButton(onClick = onToggleExpanded) {
                Icon(
                    imageVector = if (expanded) Icons.Default.ExpandMore else Icons.Default.ExpandLess,
                    contentDescription = "Свернуть/развернуть панель"
                )
            }
        }

        if (expanded) {
            when (selectedTab) {
                BottomPanelTab.OUTPUT, BottomPanelTab.PYTHON, BottomPanelTab.BUILD -> {
                    val filtered = when (selectedTab) {
                        BottomPanelTab.BUILD -> consoleEntries.filter {
                            it.stream == ConsoleStreamType.BUILD || it.stream == ConsoleStreamType.SYSTEM
                        }
                        else -> consoleEntries
                    }
                    ConsoleBody(
                        entries = filtered,
                        runState = runState,
                        pendingPrompt = pendingPrompt,
                        showInput = selectedTab == BottomPanelTab.PYTHON || runState == RunState.WAITING_FOR_INPUT,
                        onCopyAll = {
                            clipboard.setText(AnnotatedString(filtered.joinToString("") { it.text }))
                        },
                        onClear = onClearConsole,
                        onStop = onStopRun,
                        onRestart = onRestartRun,
                        onSubmitInput = onSubmitInput
                    )
                }
                BottomPanelTab.PROBLEMS -> {
                    if (diagnostics.isEmpty()) {
                        Text(
                            text = "Проблем не обнаружено.",
                            fontSize = 12.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.padding(12.dp)
                        )
                    } else {
                        LazyColumn(
                            modifier = Modifier
                                .fillMaxWidth()
                                .heightIn(min = 96.dp, max = 190.dp)
                                .padding(horizontal = 12.dp, vertical = 6.dp)
                        ) {
                            items(diagnostics, key = { it.id }) { item ->
                                Row(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .clickable { onDiagnosticClick(item) }
                                        .padding(vertical = 5.dp),
                                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                                ) {
                                    val c = when (item.severity) {
                                        DiagnosticSeverity.ERROR -> MaterialTheme.colorScheme.error
                                        DiagnosticSeverity.WARNING -> KotoPalette.WarningAmber
                                        DiagnosticSeverity.INFO -> MaterialTheme.colorScheme.onSurfaceVariant
                                    }
                                    Text(item.severity.name, color = c, fontSize = 11.sp, fontFamily = FontFamily.Monospace)
                                    Text("${item.fileName}:${item.line}", fontSize = 11.sp, fontFamily = FontFamily.Monospace)
                                    Text(item.message, fontSize = 12.sp, maxLines = 2, overflow = TextOverflow.Ellipsis)
                                }
                            }
                        }
                    }
                }
                BottomPanelTab.PACKAGES -> {
                    PackagesBody(
                        installed = installedPackages,
                        searched = searchedPackage,
                        op = packageOp,
                        onSearch = onSearchPackage,
                        onInstall = onInstallPackage,
                        onUninstall = onUninstallPackage,
                        onInstallRequirements = onInstallRequirements
                    )
                }
            }
        }

        // Compact status bar
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 12.dp, vertical = 4.dp),
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = runtimeStatusLine,
                fontFamily = FontFamily.Monospace,
                fontSize = 11.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis
            )
            Text(
                text = when (runState) {
                    RunState.RUNNING -> "Выполняется"
                    RunState.WAITING_FOR_INPUT -> "Ожидание input()"
                    RunState.STOPPING -> "Остановка…"
                    RunState.FAILED -> "Ошибка"
                    RunState.FINISHED -> "Завершено"
                    else -> "Готово"
                },
                fontSize = 11.sp,
                color = when (runState) {
                    RunState.WAITING_FOR_INPUT -> KotoPalette.WarningAmber
                    RunState.FAILED -> MaterialTheme.colorScheme.error
                    RunState.FINISHED -> KotoPalette.SuccessGreen
                    else -> MaterialTheme.colorScheme.onSurfaceVariant
                }
            )
        }
    }
}

@Composable
private fun ConsoleBody(
    entries: List<ConsoleEntry>,
    runState: RunState,
    pendingPrompt: String?,
    showInput: Boolean,
    onCopyAll: () -> Unit,
    onClear: () -> Unit,
    onStop: () -> Unit,
    onRestart: () -> Unit,
    onSubmitInput: (String) -> Unit
) {
    var inputText by remember { mutableStateOf("") }
    val listState = rememberLazyListState()

    LaunchedEffect(entries.size) {
        if (entries.isNotEmpty()) listState.animateScrollToItem(entries.lastIndex)
    }

    Column(modifier = Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 4.dp)) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.End
        ) {
            if (runState == RunState.RUNNING || runState == RunState.WAITING_FOR_INPUT) {
                IconButton(onClick = onStop) {
                    Icon(Icons.Default.Stop, contentDescription = "Остановить")
                }
            }
            IconButton(onClick = onRestart) {
                Icon(Icons.Default.Refresh, contentDescription = "Перезапустить")
            }
            IconButton(onClick = onCopyAll) {
                Icon(Icons.Default.ContentCopy, contentDescription = "Копировать вывод")
            }
            IconButton(onClick = onClear) {
                Icon(Icons.Default.DeleteOutline, contentDescription = "Очистить консоль")
            }
        }

        LazyColumn(
            state = listState,
            modifier = Modifier
                .fillMaxWidth()
                .heightIn(min = 90.dp, max = 180.dp)
                .background(Color(0xFF0A0C0F))
                .padding(8.dp)
        ) {
            if (entries.isEmpty()) {
                item {
                    Text(
                        text = "Вывод программы появится здесь.",
                        fontFamily = FontFamily.Monospace,
                        fontSize = 12.sp,
                        color = Color(0xFF7B8798)
                    )
                }
            } else {
                items(entries, key = { it.id }) { entry ->
                    val color = when (entry.stream) {
                        ConsoleStreamType.STDERR -> KotoPalette.ErrorRed
                        ConsoleStreamType.STDIN_ECHO -> Color(0xFF9EC5F8)
                        ConsoleStreamType.SYSTEM -> KotoPalette.WarningAmber
                        ConsoleStreamType.BUILD -> KotoPalette.SuccessGreen
                        ConsoleStreamType.STDOUT -> Color(0xFFEEF1F5)
                    }
                    Text(
                        text = entry.text.trimEnd('\n'),
                        color = color,
                        fontFamily = FontFamily.Monospace,
                        fontSize = 12.sp,
                        lineHeight = 16.sp
                    )
                }
            }
        }

        if (showInput) {
            Spacer(Modifier.height(6.dp))
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(6.dp)
            ) {
                OutlinedTextField(
                    value = inputText,
                    onValueChange = { inputText = it },
                    singleLine = true,
                    placeholder = {
                        Text(
                            text = if (pendingPrompt != null) "Ответ на input(): $pendingPrompt" else "Введите строку для stdin…",
                            fontSize = 12.sp
                        )
                    },
                    modifier = Modifier.weight(1f)
                )
                IconButton(onClick = {
                    onSubmitInput(inputText)
                    inputText = ""
                }) {
                    Icon(Icons.Default.Send, contentDescription = "Отправить ввод")
                }
            }
        }
    }
}

@Composable
private fun PackagesBody(
    installed: List<InstalledPackageRecord>,
    searched: PyPiPackageInfo?,
    op: PackageOperationState,
    onSearch: (String) -> Unit,
    onInstall: (String, String?) -> Unit,
    onUninstall: (String) -> Unit,
    onInstallRequirements: () -> Unit
) {
    var query by remember { mutableStateOf("") }
    var selectedVersion by remember(searched?.name) { mutableStateOf(searched?.latestVersion.orEmpty()) }

    Column(
        modifier = Modifier
            .fillMaxWidth()
            .heightIn(max = 260.dp)
            .padding(horizontal = 12.dp, vertical = 6.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(6.dp)
        ) {
            OutlinedTextField(
                value = query,
                onValueChange = { query = it },
                singleLine = true,
                placeholder = { Text("Пакет на PyPI (напр. colorama)") },
                modifier = Modifier.weight(1f)
            )
            Button(enabled = query.isNotBlank() && !op.busy, onClick = { onSearch(query) }) {
                Text("Найти")
            }
            OutlinedButton(enabled = !op.busy, onClick = onInstallRequirements) {
                Text("req.txt")
            }
        }

        if (op.busy) {
            LinearProgressIndicator(
                progress = { (op.progressPercent / 100f).coerceIn(0f, 1f) },
                modifier = Modifier.fillMaxWidth()
            )
            Text(op.stage, fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        op.lastError?.let {
            Text(it, fontSize = 11.sp, color = MaterialTheme.colorScheme.error)
        }
        op.lastLog?.let {
            Text(it, fontSize = 11.sp, color = KotoPalette.SuccessGreen)
        }

        LazyColumn(modifier = Modifier.fillMaxWidth().heightIn(max = 170.dp)) {
            if (searched != null) {
                item(key = "searched_${searched.name}") {
                    Column(
                        modifier = Modifier
                            .fillMaxWidth()
                            .background(MaterialTheme.colorScheme.surfaceVariant)
                            .padding(10.dp),
                        verticalArrangement = Arrangement.spacedBy(4.dp)
                    ) {
                        Text("${searched.name} · ${searched.latestVersion}", fontWeight = FontWeight.SemiBold, fontSize = 13.sp)
                        if (searched.summary.isNotBlank()) {
                            Text(searched.summary, fontSize = 12.sp, maxLines = 2, overflow = TextOverflow.Ellipsis)
                        }
                        Text(
                            searched.compatibilityNote,
                            fontSize = 11.sp,
                            color = when (searched.compatibility) {
                                PackageCompatibility.PURE_PYTHON_RUNTIME_OK,
                                PackageCompatibility.BUNDLED_IN_APK -> KotoPalette.SuccessGreen
                                else -> KotoPalette.WarningAmber
                            }
                        )
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            OutlinedTextField(
                                value = selectedVersion,
                                onValueChange = { selectedVersion = it },
                                singleLine = true,
                                label = { Text("Версия", fontSize = 11.sp) },
                                modifier = Modifier.width(120.dp)
                            )
                            Button(
                                enabled = !op.busy && searched.compatibility == PackageCompatibility.PURE_PYTHON_RUNTIME_OK,
                                onClick = { onInstall(searched.name, selectedVersion.ifBlank { null }) }
                            ) {
                                Text("Установить")
                            }
                        }
                    }
                    Spacer(Modifier.height(6.dp))
                }
            }

            items(installed, key = { "${it.source}:${it.name}" }) { pkg ->
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 4.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text("${pkg.name} · ${pkg.version}", fontSize = 12.sp, fontFamily = FontFamily.Monospace)
                        Text(
                            if (pkg.source == "bundled-chaquopy") "Встроен в APK (Chaquopy ARM64)" else "Установлен в проект (.koto-venv)",
                            fontSize = 11.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                    if (pkg.source == "runtime-pypi") {
                        TextButton(onClick = { onInstall(pkg.name, null) }) { Text("Обновить", fontSize = 11.sp) }
                        TextButton(onClick = { onUninstall(pkg.name) }) { Text("Удалить", fontSize = 11.sp) }
                    }
                }
            }
        }
    }
}
