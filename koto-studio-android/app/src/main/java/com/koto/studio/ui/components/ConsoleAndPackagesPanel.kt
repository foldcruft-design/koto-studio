package com.koto.studio.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectVerticalDragGestures
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material.icons.filled.CloseFullscreen
import androidx.compose.material.icons.filled.ContentCopy
import androidx.compose.material.icons.filled.DeleteOutline
import androidx.compose.material.icons.filled.ExpandLess
import androidx.compose.material.icons.filled.ExpandMore
import androidx.compose.material.icons.filled.OpenInFull
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Stop
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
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
import com.koto.studio.domain.model.RunState
import com.koto.studio.ui.theme.KotoPalette

enum class BottomPanelTab(val label: String) {
    TERMINAL("Терминал"),
    OUTPUT("Вывод"),
    PROBLEMS("Ошибки"),
    BUILD("Сборка")
}

enum class ConsoleSheetState {
    COLLAPSED,
    PARTIAL,
    EXPANDED
}

@Composable
fun IdeBottomPanel(
    selectedTab: BottomPanelTab,
    sheetState: ConsoleSheetState,
    consoleEntries: List<ConsoleEntry>,
    runState: RunState,
    pendingPrompt: String?,
    diagnostics: List<DiagnosticItem>,
    terminalFontSizeSp: Int = 12,
    onSelectTab: (BottomPanelTab) -> Unit,
    onSetSheetState: (ConsoleSheetState) -> Unit,
    onInputFocusChanged: (Boolean) -> Unit = {},
    onSubmitInput: (String) -> Unit,
    onStopRun: () -> Unit,
    onRestartRun: () -> Unit,
    onClearConsole: () -> Unit,
    onDiagnosticClick: (DiagnosticItem) -> Unit,
    modifier: Modifier = Modifier
) {
    val clipboard = LocalClipboardManager.current
    val density = LocalDensity.current
    val screenHeightDp = LocalConfiguration.current.screenHeightDp.toFloat()
    val partialHeightPx = with(density) { (screenHeightDp * 0.28f).coerceIn(150f, 250f).dp.toPx() }
    val expandedHeightPx = with(density) { (screenHeightDp * 0.56f).coerceIn(280f, 520f).dp.toPx() }
    val minHeightPx = with(density) { 100.dp.toPx() }
    var customHeightPx by remember { mutableFloatStateOf(0f) }

    val targetBodyHeightDp = when (sheetState) {
        ConsoleSheetState.COLLAPSED -> 0.dp
        ConsoleSheetState.PARTIAL -> {
            val px = if (customHeightPx > 0f) customHeightPx.coerceIn(minHeightPx, expandedHeightPx) else partialHeightPx
            with(density) { px.toDp() }
        }
        ConsoleSheetState.EXPANDED -> {
            val px = if (customHeightPx > 0f) customHeightPx.coerceIn(minHeightPx, expandedHeightPx) else expandedHeightPx
            with(density) { px.toDp() }
        }
    }

    LaunchedEffect(sheetState) {
        customHeightPx = 0f
    }

    Column(
        modifier = modifier
            .fillMaxWidth()
            .background(MaterialTheme.colorScheme.surface)
    ) {
        HorizontalDivider(thickness = 1.dp, color = MaterialTheme.colorScheme.outline)

        // Drag handle bar (visible & active whenever user wants to resize panel)
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(14.dp)
                .pointerInput(sheetState) {
                    detectVerticalDragGestures(
                        onDragStart = {
                            customHeightPx = when (sheetState) {
                                ConsoleSheetState.COLLAPSED -> 0f
                                ConsoleSheetState.PARTIAL -> partialHeightPx
                                ConsoleSheetState.EXPANDED -> expandedHeightPx
                            }
                        },
                        onDragEnd = {
                            val h = customHeightPx
                            when {
                                h < minHeightPx * 0.85f -> onSetSheetState(ConsoleSheetState.COLLAPSED)
                                h > (partialHeightPx + expandedHeightPx) / 2f -> onSetSheetState(ConsoleSheetState.EXPANDED)
                                else -> onSetSheetState(ConsoleSheetState.PARTIAL)
                            }
                            customHeightPx = 0f
                        },
                        onDragCancel = {
                            customHeightPx = 0f
                        },
                        onVerticalDrag = { change, dragAmount ->
                            change.consume()
                            val next = (customHeightPx - dragAmount).coerceIn(0f, expandedHeightPx)
                            customHeightPx = next
                            if (sheetState == ConsoleSheetState.COLLAPSED && next > 36f) {
                                onSetSheetState(ConsoleSheetState.PARTIAL)
                            }
                        }
                    )
                },
            contentAlignment = Alignment.Center
        ) {
            Box(
                modifier = Modifier
                    .width(38.dp)
                    .height(3.5.dp)
                    .clip(RoundedCornerShape(2.dp))
                    .background(MaterialTheme.colorScheme.onSurfaceVariant.copy(alpha = 0.45f))
            )
        }

        // Compact tab bar header
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 6.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Row(
                modifier = Modifier
                    .weight(1f)
                    .horizontalScroll(rememberScrollState()),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(2.dp)
            ) {
                BottomPanelTab.entries.forEach { tab ->
                    val active = tab == selectedTab && sheetState != ConsoleSheetState.COLLAPSED
                    val badge = when (tab) {
                        BottomPanelTab.PROBLEMS -> if (diagnostics.isNotEmpty()) " ${diagnostics.size}" else ""
                        else -> ""
                    }
                    val dotColor = when {
                        tab == BottomPanelTab.PROBLEMS && diagnostics.any { it.severity == DiagnosticSeverity.ERROR } ->
                            KotoPalette.StopRed
                        tab == BottomPanelTab.TERMINAL && (runState == RunState.RUNNING || runState == RunState.WAITING_FOR_INPUT) ->
                            KotoPalette.RunGreen
                        else -> null
                    }
                    Column(
                        modifier = Modifier
                            .clickable {
                                if (selectedTab == tab && sheetState != ConsoleSheetState.COLLAPSED) {
                                    onSetSheetState(ConsoleSheetState.COLLAPSED)
                                } else {
                                    onSelectTab(tab)
                                    if (sheetState == ConsoleSheetState.COLLAPSED) {
                                        onSetSheetState(ConsoleSheetState.PARTIAL)
                                    }
                                }
                            }
                            .padding(horizontal = 10.dp, vertical = 6.dp),
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                            if (dotColor != null) {
                                Box(
                                    modifier = Modifier
                                        .size(6.dp)
                                        .clip(RoundedCornerShape(3.dp))
                                        .background(dotColor)
                                )
                            }
                            Text(
                                text = tab.label + badge,
                                fontSize = 12.sp,
                                maxLines = 1,
                                softWrap = false,
                                fontWeight = if (active) FontWeight.SemiBold else FontWeight.Normal,
                                color = if (active) MaterialTheme.colorScheme.primary
                                else MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                        if (active) {
                            Spacer(Modifier.height(3.dp))
                            Box(
                                modifier = Modifier
                                    .width(24.dp)
                                    .height(2.dp)
                                    .background(MaterialTheme.colorScheme.primary)
                            )
                        }
                    }
                }
            }

            if (sheetState != ConsoleSheetState.COLLAPSED) {
                IconButton(
                    onClick = {
                        onSetSheetState(
                            if (sheetState == ConsoleSheetState.EXPANDED) ConsoleSheetState.PARTIAL
                            else ConsoleSheetState.EXPANDED
                        )
                    },
                    modifier = Modifier.size(32.dp)
                ) {
                    Icon(
                        imageVector = if (sheetState == ConsoleSheetState.EXPANDED) Icons.Default.CloseFullscreen
                        else Icons.Default.OpenInFull,
                        contentDescription = "Размер панели",
                        modifier = Modifier.size(16.dp),
                        tint = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }
            IconButton(
                onClick = {
                    onSetSheetState(
                        if (sheetState == ConsoleSheetState.COLLAPSED) ConsoleSheetState.PARTIAL
                        else ConsoleSheetState.COLLAPSED
                    )
                },
                modifier = Modifier.size(32.dp)
            ) {
                Icon(
                    imageVector = if (sheetState == ConsoleSheetState.COLLAPSED) Icons.Default.ExpandLess
                    else Icons.Default.ExpandMore,
                    contentDescription = "Свернуть/развернуть панель",
                    modifier = Modifier.size(18.dp),
                    tint = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
        }

        // Body content (shown in PARTIAL or EXPANDED state)
        if (sheetState != ConsoleSheetState.COLLAPSED) {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(targetBodyHeightDp)
            ) {
                when (selectedTab) {
                    BottomPanelTab.TERMINAL, BottomPanelTab.OUTPUT, BottomPanelTab.BUILD -> {
                        val filtered = when (selectedTab) {
                            BottomPanelTab.BUILD -> consoleEntries.filter {
                                it.stream == ConsoleStreamType.BUILD || it.stream == ConsoleStreamType.SYSTEM
                            }
                            BottomPanelTab.OUTPUT -> consoleEntries.filter {
                                it.stream != ConsoleStreamType.BUILD
                            }
                            else -> consoleEntries
                        }
                        ConsoleBody(
                            entries = filtered,
                            runState = runState,
                            pendingPrompt = pendingPrompt,
                            showInput = selectedTab == BottomPanelTab.TERMINAL || runState == RunState.WAITING_FOR_INPUT,
                            fontSizeSp = terminalFontSizeSp,
                            onInputFocusChanged = onInputFocusChanged,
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
                        ProblemsBody(
                            diagnostics = diagnostics,
                            onDiagnosticClick = onDiagnosticClick
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun ConsoleBody(
    entries: List<ConsoleEntry>,
    runState: RunState,
    pendingPrompt: String?,
    showInput: Boolean,
    fontSizeSp: Int,
    onInputFocusChanged: (Boolean) -> Unit,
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

    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 8.dp, vertical = 4.dp)
    ) {
        // Compact console action strip
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = when (runState) {
                    RunState.STARTING -> "Запуск Python…"
                    RunState.RUNNING -> "Выполняется…"
                    RunState.WAITING_FOR_INPUT -> "Ожидание input()"
                    RunState.STOPPING -> "Остановка…"
                    RunState.FAILED -> "Завершено с ошибкой"
                    RunState.FINISHED -> "Выполнение завершено"
                    RunState.IDLE -> "Готово к запуску"
                },
                fontSize = 11.sp,
                color = when (runState) {
                    RunState.RUNNING, RunState.STARTING -> KotoPalette.RunGreen
                    RunState.WAITING_FOR_INPUT -> KotoPalette.WarningAmber
                    RunState.FAILED -> KotoPalette.StopRed
                    else -> MaterialTheme.colorScheme.onSurfaceVariant
                },
                modifier = Modifier.padding(start = 4.dp)
            )
            Row(verticalAlignment = Alignment.CenterVertically) {
                if (runState == RunState.RUNNING || runState == RunState.WAITING_FOR_INPUT) {
                    IconButton(onClick = onStop, modifier = Modifier.size(30.dp)) {
                        Icon(Icons.Default.Stop, contentDescription = "Остановить", modifier = Modifier.size(16.dp), tint = KotoPalette.StopRed)
                    }
                }
                IconButton(onClick = onRestart, modifier = Modifier.size(30.dp)) {
                    Icon(Icons.Default.Refresh, contentDescription = "Перезапустить", modifier = Modifier.size(16.dp))
                }
                IconButton(onClick = onCopyAll, modifier = Modifier.size(30.dp)) {
                    Icon(Icons.Default.ContentCopy, contentDescription = "Копировать вывод", modifier = Modifier.size(15.dp))
                }
                IconButton(onClick = onClear, modifier = Modifier.size(30.dp)) {
                    Icon(Icons.Default.DeleteOutline, contentDescription = "Очистить консоль", modifier = Modifier.size(16.dp))
                }
            }
        }

        // Monospace output viewport
        LazyColumn(
            state = listState,
            modifier = Modifier
                .weight(1f)
                .fillMaxWidth()
                .clip(RoundedCornerShape(8.dp))
                .background(MaterialTheme.colorScheme.background)
                .padding(8.dp)
        ) {
            if (entries.isEmpty()) {
                item {
                    Text(
                        text = "Вывод программы появится здесь. Нажмите ▶ в верхней панели.",
                        fontFamily = FontFamily.Monospace,
                        fontSize = fontSizeSp.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            } else {
                items(entries, key = { it.id }) { entry ->
                    val color = when (entry.stream) {
                        ConsoleStreamType.STDERR -> KotoPalette.StopRed
                        ConsoleStreamType.STDIN_ECHO -> KotoPalette.CalmBlue
                        ConsoleStreamType.SYSTEM -> KotoPalette.WarningAmber
                        ConsoleStreamType.BUILD -> KotoPalette.RunGreen
                        ConsoleStreamType.STDOUT -> MaterialTheme.colorScheme.onBackground
                    }
                    Text(
                        text = entry.text.trimEnd('\n'),
                        color = color,
                        fontFamily = FontFamily.Monospace,
                        fontSize = fontSizeSp.sp,
                        lineHeight = (fontSizeSp + 4).sp
                    )
                }
            }
        }

        // Interactive stdin bar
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
                            text = if (pendingPrompt != null) "input(): $pendingPrompt" else "Ввод stdin…",
                            fontSize = 12.sp,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis
                        )
                    },
                    modifier = Modifier
                        .weight(1f)
                        .onFocusChanged { onInputFocusChanged(it.isFocused) }
                )
                IconButton(
                    onClick = {
                        onSubmitInput(inputText)
                        inputText = ""
                    }
                ) {
                    Icon(
                        Icons.AutoMirrored.Filled.Send,
                        contentDescription = "Отправить ввод",
                        tint = MaterialTheme.colorScheme.primary
                    )
                }
            }
        }
    }
}

@Composable
private fun ProblemsBody(
    diagnostics: List<DiagnosticItem>,
    onDiagnosticClick: (DiagnosticItem) -> Unit
) {
    if (diagnostics.isEmpty()) {
        Box(
            modifier = Modifier.fillMaxWidth().padding(16.dp),
            contentAlignment = Alignment.Center
        ) {
            Text(
                text = "Ошибок и предупреждений не найдено.",
                fontSize = 13.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }
        return
    }
    LazyColumn(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 10.dp, vertical = 6.dp),
        verticalArrangement = Arrangement.spacedBy(4.dp)
    ) {
        items(diagnostics, key = { it.id }) { item ->
            val badgeColor = when (item.severity) {
                DiagnosticSeverity.ERROR -> KotoPalette.StopRed
                DiagnosticSeverity.WARNING -> KotoPalette.WarningAmber
                DiagnosticSeverity.INFO -> KotoPalette.CalmBlue
            }
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(8.dp))
                    .clickable { onDiagnosticClick(item) }
                    .background(MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.5f))
                    .padding(horizontal = 10.dp, vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                Box(
                    modifier = Modifier
                        .size(8.dp)
                        .clip(RoundedCornerShape(4.dp))
                        .background(badgeColor)
                )
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = item.message,
                        fontSize = 12.sp,
                        color = MaterialTheme.colorScheme.onSurface,
                        maxLines = 2,
                        overflow = TextOverflow.Ellipsis
                    )
                    Text(
                        text = "${item.fileName}:${item.line}:${item.column} · ${item.source}",
                        fontSize = 11.sp,
                        fontFamily = FontFamily.Monospace,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis
                    )
                }
            }
        }
    }
}
