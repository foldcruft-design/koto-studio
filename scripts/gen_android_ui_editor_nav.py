"""Redesigned Koto Studio Mobile IDE editor workspace, Web Preview, routes, and navigation."""

from typing import Dict


def get_ui_editor_and_nav_files() -> Dict[str, str]:
    base = "app/src/main/java/com/koto/studio"
    return {
        f"{base}/ui/screens/EditorWorkspaceScreen.kt": """package com.koto.studio.ui.screens

import android.view.KeyEvent
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.ErrorOutline
import androidx.compose.material.icons.filled.Extension
import androidx.compose.material.icons.filled.Folder
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Language
import androidx.compose.material.icons.filled.Menu
import androidx.compose.material.icons.filled.MoreHoriz
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Save
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material.icons.filled.Stop
import androidx.compose.material.icons.filled.Terminal
import androidx.compose.material.icons.filled.Tune
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DrawerValue
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalDrawerSheet
import androidx.compose.material3.ModalNavigationDrawer
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.VerticalDivider
import androidx.compose.material3.rememberDrawerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.diagnostics.DiagnosticsEngine
import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.ConsoleEntry
import com.koto.studio.domain.model.DiagnosticSeverity
import com.koto.studio.domain.model.EditorTab
import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.FindOptions
import com.koto.studio.domain.model.RunConfiguration
import com.koto.studio.domain.model.RunState
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.editor.CommentToggler
import com.koto.studio.editor.FindReplaceEngine
import com.koto.studio.editor.SoraCodeEditorHost
import com.koto.studio.ui.components.BottomPanelTab
import com.koto.studio.ui.components.CommandPaletteDialog
import com.koto.studio.ui.components.ConsoleSheetState
import com.koto.studio.ui.components.DeveloperKeyboardBar
import com.koto.studio.ui.components.EditorTabsBar
import com.koto.studio.ui.components.FileTreePanel
import com.koto.studio.ui.components.FindReplaceBar
import com.koto.studio.ui.components.IdeBottomPanel
import com.koto.studio.ui.components.IdeCommand
import com.koto.studio.ui.components.LanguagePickerDialog
import com.koto.studio.ui.theme.KotoPalette
import io.github.rosemoe.sora.widget.CodeEditor
import kotlinx.coroutines.launch

@Composable
fun EditorWorkspaceScreen(
    projectName: String,
    files: List<FileNode>,
    tabs: List<EditorTab>,
    activeTabId: String?,
    settings: StudioSettings,
    runConfig: RunConfiguration,
    runState: RunState,
    consoleEntries: List<ConsoleEntry>,
    pendingPrompt: String?,
    selectedBottomTab: BottomPanelTab,
    consoleSheetState: ConsoleSheetState,
    errorMessage: String?,
    onDismissError: () -> Unit,
    onBack: () -> Unit,
    onOpenSettings: () -> Unit,
    onOpenPackages: () -> Unit,
    onOpenPreview: () -> Unit,
    onCycleTheme: () -> Unit,
    onSelectTab: (String) -> Unit,
    onCloseTab: (String) -> Unit,
    onChangeTabLanguage: (String, CodeLanguage) -> Unit,
    onOpenFile: (FileNode) -> Unit,
    onCreateFile: (String) -> Unit,
    onCreateFolder: (String) -> Unit,
    onRefreshTree: () -> Unit,
    onRenameNode: (FileNode, String) -> Unit,
    onCopyNode: (FileNode, String) -> Unit,
    onMoveNode: (FileNode, String) -> Unit,
    onDuplicateNode: (FileNode) -> Unit = {},
    onShareNode: (FileNode) -> Unit = {},
    onDeleteNode: (FileNode) -> Unit,
    onTextChanged: (String, String) -> Unit,
    onCursorChanged: (String, Int, Int) -> Unit,
    onSaveActive: () -> Unit,
    onRun: () -> Unit,
    onStop: () -> Unit,
    onRestart: () -> Unit,
    onUpdateRunConfig: (RunConfiguration) -> Unit,
    onSelectBottomTab: (BottomPanelTab) -> Unit,
    onSetConsoleSheetState: (ConsoleSheetState) -> Unit,
    onSubmitInput: (String) -> Unit,
    onClearConsole: () -> Unit
) {
    val activeTab = tabs.firstOrNull { it.id == activeTabId }
    val drawerState = rememberDrawerState(DrawerValue.Closed)
    val scope = rememberCoroutineScope()
    val config = LocalConfiguration.current
    val density = LocalDensity.current
    val isWideScreen = config.screenWidthDp >= 600
    var wideSidebarVisible by remember { mutableStateOf(true) }

    val isImeVisible = WindowInsets.ime.getBottom(density) > 0
    var consoleInputFocused by remember { mutableStateOf(false) }

    // Auto-collapse console when IME opens for code typing (unless console stdin input is focused)
    LaunchedEffect(isImeVisible, settings.autoCollapseConsoleOnIme) {
        if (isImeVisible && settings.autoCollapseConsoleOnIme && !consoleInputFocused) {
            if (consoleSheetState != ConsoleSheetState.COLLAPSED) {
                onSetConsoleSheetState(ConsoleSheetState.COLLAPSED)
            }
        }
    }

    var editorRef by remember { mutableStateOf<CodeEditor?>(null) }
    var showFindBar by remember { mutableStateOf(false) }
    var findQuery by remember { mutableStateOf("") }
    var replaceText by remember { mutableStateOf("") }
    var showGoToLineDialog by remember { mutableStateOf(false) }
    var showRunConfigDialog by remember { mutableStateOf(false) }
    var showCommandPalette by remember { mutableStateOf(false) }
    var showLanguagePicker by remember { mutableStateOf(false) }
    var showTopOverflow by remember { mutableStateOf(false) }
    var showMoreNavMenu by remember { mutableStateOf(false) }

    val isRunning = runState == RunState.STARTING ||
        runState == RunState.RUNNING ||
        runState == RunState.WAITING_FOR_INPUT ||
        runState == RunState.STOPPING

    val dirtyPaths = remember(tabs) {
        tabs.filter { it.isDirty }.map { it.relativePath }.toSet()
    }

    val diagnostics = remember(activeTab?.id, activeTab?.content, activeTab?.language) {
        val tab = activeTab ?: return@remember emptyList()
        DiagnosticsEngine.analyze(tab.relativePath, tab.fileName, tab.language, tab.content)
    }
    val errorCount = remember(diagnostics) {
        diagnostics.count { it.severity == DiagnosticSeverity.ERROR }
    }
    val matchCount = remember(activeTab?.content, findQuery) {
        if (activeTab == null || findQuery.isEmpty()) 0
        else FindReplaceEngine.findAll(activeTab.content, FindOptions(query = findQuery)).size
    }

    fun jumpToLine(lineOneBased: Int, colOneBased: Int = 1) {
        val editor = editorRef ?: return
        val maxLine = (editor.text.lineCount - 1).coerceAtLeast(0)
        val targetLine = (lineOneBased - 1).coerceIn(0, maxLine)
        val maxCol = editor.text.getColumnCount(targetLine).coerceAtLeast(0)
        val targetCol = (colOneBased - 1).coerceIn(0, maxCol)
        editor.setSelection(targetLine, targetCol)
    }

    fun moveCursorBy(delta: Int) {
        val editor = editorRef ?: return
        val curLine = editor.cursor.leftLine
        val curCol = editor.cursor.leftColumn
        var newLine = curLine
        var newCol = curCol + delta
        if (newCol < 0 && newLine > 0) {
            newLine--
            newCol = editor.text.getColumnCount(newLine)
        } else if (newCol > editor.text.getColumnCount(newLine) && newLine < editor.text.lineCount - 1) {
            newLine++
            newCol = 0
        }
        val safeLine = newLine.coerceIn(0, (editor.text.lineCount - 1).coerceAtLeast(0))
        val safeCol = newCol.coerceIn(0, editor.text.getColumnCount(safeLine).coerceAtLeast(0))
        editor.setSelection(safeLine, safeCol)
    }

    fun indentCurrentLine(indent: Boolean) {
        val tab = activeTab ?: return
        val lines = tab.content.split('\\n').toMutableList()
        val lineIdx = (tab.cursorLine - 1).coerceIn(0, lines.lastIndex)
        val step = " ".repeat(settings.tabSize.coerceIn(2, 8))
        lines[lineIdx] = if (indent) {
            step + lines[lineIdx]
        } else {
            val existing = lines[lineIdx]
            when {
                existing.startsWith(step) -> existing.removePrefix(step)
                existing.startsWith("\\t") -> existing.removePrefix("\\t")
                else -> existing.trimStart { it == ' ' }.let { trimmed ->
                    val drop = (existing.length - trimmed.length).coerceAtMost(settings.tabSize)
                    existing.drop(drop)
                }
            }
        }
        onTextChanged(tab.id, lines.joinToString("\\n"))
    }

    fun deleteCurrentLine() {
        val tab = activeTab ?: return
        val lines = tab.content.split('\\n').toMutableList()
        if (lines.isEmpty()) return
        val idx = (tab.cursorLine - 1).coerceIn(0, lines.lastIndex)
        lines.removeAt(idx)
        onTextChanged(tab.id, lines.joinToString("\\n"))
    }

    fun dispatchBackspace() {
        val editor = editorRef ?: return
        editor.dispatchKeyEvent(KeyEvent(KeyEvent.ACTION_DOWN, KeyEvent.KEYCODE_DEL))
        editor.dispatchKeyEvent(KeyEvent(KeyEvent.ACTION_UP, KeyEvent.KEYCODE_DEL))
    }

    val explorerContent: @Composable () -> Unit = {
        FileTreePanel(
            title = projectName,
            nodes = files,
            activeRelativePath = activeTab?.relativePath,
            dirtyRelativePaths = dirtyPaths,
            onFileClick = { node ->
                onOpenFile(node)
                if (!node.isDirectory && !isWideScreen && settings.autoCloseDrawerOnSelect) {
                    scope.launch { drawerState.close() }
                }
            },
            onCreateFile = onCreateFile,
            onCreateFolder = onCreateFolder,
            onRefreshTree = onRefreshTree,
            onRenameNode = onRenameNode,
            onCopyNode = onCopyNode,
            onMoveNode = onMoveNode,
            onDuplicateNode = onDuplicateNode,
            onShareNode = onShareNode,
            onDeleteNode = onDeleteNode,
            modifier = Modifier.fillMaxSize()
        )
    }

    val workspaceBody: @Composable () -> Unit = {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .background(MaterialTheme.colorScheme.background)
                .statusBarsPadding()
                .windowInsetsPadding(WindowInsets.navigationBars.union(WindowInsets.ime))
        ) {
            // 1. Compact Editor Top Toolbar (48dp)
            Surface(
                color = MaterialTheme.colorScheme.surface,
                modifier = Modifier.fillMaxWidth()
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(48.dp)
                        .padding(horizontal = 4.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    IconButton(
                        onClick = {
                            if (isWideScreen) wideSidebarVisible = !wideSidebarVisible
                            else scope.launch { drawerState.open() }
                        },
                        modifier = Modifier.size(40.dp)
                    ) {
                        Icon(Icons.Default.Menu, contentDescription = "Файлы", modifier = Modifier.size(20.dp))
                    }

                    Text(
                        text = activeTab?.fileName ?: projectName,
                        fontSize = 14.sp,
                        fontWeight = FontWeight.SemiBold,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.weight(1f).padding(horizontal = 6.dp)
                    )

                    // Prominent Run / Stop button
                    Surface(
                        shape = RoundedCornerShape(8.dp),
                        color = if (isRunning) KotoPalette.StopRed else KotoPalette.RunGreen,
                        modifier = Modifier
                            .height(34.dp)
                            .clip(RoundedCornerShape(8.dp))
                            .clickable(onClick = { if (isRunning) onStop() else onRun() })
                    ) {
                        Row(
                            modifier = Modifier.padding(horizontal = 10.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(4.dp)
                        ) {
                            Icon(
                                imageVector = if (isRunning) Icons.Default.Stop else Icons.Default.PlayArrow,
                                contentDescription = if (isRunning) "Остановить" else "Запустить",
                                tint = if (isRunning) Color.White else Color(0xFF06150A),
                                modifier = Modifier.size(16.dp)
                            )
                            Text(
                                text = if (isRunning) "Стоп" else "Пуск",
                                fontSize = 12.sp,
                                fontWeight = FontWeight.SemiBold,
                                color = if (isRunning) Color.White else Color(0xFF06150A),
                                maxLines = 1,
                                softWrap = false
                            )
                        }
                    }

                    // Save button with dirty indicator
                    Box(contentAlignment = Alignment.Center) {
                        IconButton(
                            enabled = activeTab != null,
                            onClick = onSaveActive,
                            modifier = Modifier.size(40.dp)
                        ) {
                            Icon(
                                imageVector = Icons.Default.Save,
                                contentDescription = "Сохранить",
                                tint = if (activeTab?.isDirty == true) {
                                    MaterialTheme.colorScheme.primary
                                } else {
                                    MaterialTheme.colorScheme.onSurfaceVariant
                                },
                                modifier = Modifier.size(19.dp)
                            )
                        }
                        if (activeTab?.isDirty == true) {
                            Box(
                                modifier = Modifier
                                    .align(Alignment.TopEnd)
                                    .padding(top = 8.dp, end = 8.dp)
                                    .size(6.dp)
                                    .clip(CircleShape)
                                    .background(MaterialTheme.colorScheme.primary)
                            )
                        }
                    }

                    Box {
                        IconButton(
                            onClick = { showTopOverflow = true },
                            modifier = Modifier.size(40.dp)
                        ) {
                            Icon(Icons.Default.MoreVert, contentDescription = "Ещё", modifier = Modifier.size(20.dp))
                        }
                        DropdownMenu(
                            expanded = showTopOverflow,
                            onDismissRequest = { showTopOverflow = false }
                        ) {
                            if (activeTab != null) {
                                DropdownMenuItem(
                                    text = { Text("Отменить") },
                                    onClick = { showTopOverflow = false; editorRef?.undo() }
                                )
                                DropdownMenuItem(
                                    text = { Text("Повторить") },
                                    onClick = { showTopOverflow = false; editorRef?.redo() }
                                )
                                DropdownMenuItem(
                                    text = { Text("Выделить всё") },
                                    onClick = { showTopOverflow = false; editorRef?.selectAll() }
                                )
                                DropdownMenuItem(
                                    text = { Text("Копировать") },
                                    onClick = { showTopOverflow = false; editorRef?.copyText() }
                                )
                                DropdownMenuItem(
                                    text = { Text("Вырезать") },
                                    onClick = { showTopOverflow = false; editorRef?.cutText() }
                                )
                                DropdownMenuItem(
                                    text = { Text("Вставить") },
                                    onClick = { showTopOverflow = false; editorRef?.pasteText() }
                                )
                                DropdownMenuItem(
                                    text = { Text("Удалить строку") },
                                    onClick = { showTopOverflow = false; deleteCurrentLine() }
                                )
                                HorizontalDivider()
                            }
                            DropdownMenuItem(
                                text = { Text("Палитра команд") },
                                onClick = { showTopOverflow = false; showCommandPalette = true }
                            )
                            DropdownMenuItem(
                                text = { Text("Найти и заменить") },
                                onClick = { showTopOverflow = false; showFindBar = !showFindBar }
                            )
                            DropdownMenuItem(
                                text = { Text("Перейти к строке…") },
                                onClick = { showTopOverflow = false; showGoToLineDialog = true }
                            )
                            DropdownMenuItem(
                                text = { Text("Конфигурация запуска") },
                                onClick = { showTopOverflow = false; showRunConfigDialog = true }
                            )
                            DropdownMenuItem(
                                text = { Text("Web Preview") },
                                onClick = { showTopOverflow = false; onOpenPreview() }
                            )
                            DropdownMenuItem(
                                text = { Text("Настройки") },
                                onClick = { showTopOverflow = false; onOpenSettings() }
                            )
                            DropdownMenuItem(
                                text = { Text("На главную") },
                                onClick = { showTopOverflow = false; onBack() }
                            )
                        }
                    }
                }
            }
            HorizontalDivider(thickness = 1.dp, color = MaterialTheme.colorScheme.outline)

            // 2. Main area (optional wide sidebar + editor column)
            Row(modifier = Modifier.weight(1f).fillMaxWidth()) {
                if (isWideScreen && wideSidebarVisible) {
                    Box(modifier = Modifier.width(248.dp).fillMaxHeight()) {
                        explorerContent()
                    }
                    VerticalDivider(thickness = 1.dp, color = MaterialTheme.colorScheme.outline)
                }

                Column(modifier = Modifier.weight(1f).fillMaxHeight()) {
                    // Compact Tabs Bar
                    if (tabs.isNotEmpty()) {
                        EditorTabsBar(
                            tabs = tabs,
                            activeTabId = activeTabId,
                            onSelect = onSelectTab,
                            onClose = onCloseTab
                        )
                    }

                    // Error Banner
                    errorMessage?.let { err ->
                        Surface(
                            color = KotoPalette.StopRed.copy(alpha = 0.14f),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Row(
                                modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp),
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Text(
                                    text = err,
                                    color = KotoPalette.StopRed,
                                    fontSize = 11.sp,
                                    modifier = Modifier.weight(1f),
                                    maxLines = 2,
                                    overflow = TextOverflow.Ellipsis
                                )
                                IconButton(onClick = onDismissError, modifier = Modifier.size(28.dp)) {
                                    Icon(Icons.Default.Close, contentDescription = "Закрыть", tint = KotoPalette.StopRed, modifier = Modifier.size(16.dp))
                                }
                            }
                        }
                    }

                    // Optional Find & Replace Bar
                    AnimatedVisibility(visible = showFindBar && activeTab != null) {
                        FindReplaceBar(
                            query = findQuery,
                            replacement = replaceText,
                            matchCount = matchCount,
                            onQueryChange = { findQuery = it },
                            onReplacementChange = { replaceText = it },
                            onReplaceAll = {
                                val tab = activeTab ?: return@FindReplaceBar
                                val (updated, _) = FindReplaceEngine.replaceAll(
                                    tab.content,
                                    FindOptions(query = findQuery, replacement = replaceText)
                                )
                                onTextChanged(tab.id, updated)
                            },
                            onDismiss = { showFindBar = false }
                        )
                    }

                    // Maximized Code Editor Area (hidden while console is FULLSCREEN)
                    if (consoleSheetState != ConsoleSheetState.FULLSCREEN) {
                        Box(modifier = Modifier.weight(1f).fillMaxWidth()) {
                            if (activeTab == null) {
                                Column(
                                    modifier = Modifier.fillMaxSize().padding(24.dp),
                                    verticalArrangement = Arrangement.Center,
                                    horizontalAlignment = Alignment.CenterHorizontally
                                ) {
                                    Text(
                                        text = "Нет открытых файлов",
                                        fontSize = 15.sp,
                                        fontWeight = FontWeight.Medium
                                    )
                                    Spacer(Modifier.height(6.dp))
                                    Text(
                                        text = "Откройте файл из проводника или создайте новый пустой файл.",
                                        fontSize = 12.sp,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant
                                    )
                                    Spacer(Modifier.height(14.dp))
                                    TextButton(onClick = {
                                        if (isWideScreen) wideSidebarVisible = true
                                        else scope.launch { drawerState.open() }
                                    }) {
                                        Text("Открыть проводник")
                                    }
                                }
                            } else {
                                SoraCodeEditorHost(
                                    text = activeTab.content,
                                    language = activeTab.language,
                                    settings = settings,
                                    fileKey = activeTab.id,
                                    initialCursorLine = activeTab.cursorLine,
                                    initialCursorColumn = activeTab.cursorColumn,
                                    modifier = Modifier.fillMaxSize(),
                                    onTextChanged = onTextChanged,
                                    onCursorChanged = onCursorChanged,
                                    onEditorReady = { editorRef = it }
                                )
                            }
                        }

                        // Optional Developer Keyboard Bar (OFF by default; shown only when enabled in Settings)
                        if (settings.showKeyboardToolbar && activeTab != null && (isImeVisible || settings.pinKeyboardToolbar)) {
                            DeveloperKeyboardBar(
                                symbolsOrderRaw = settings.keyboardSymbolsOrder,
                                tabSize = settings.tabSize,
                                onInsert = { s -> editorRef?.insertText(s, s.length) },
                                onBackspace = { dispatchBackspace() },
                                onMoveCursor = { delta -> moveCursorBy(delta) },
                                onUndo = { editorRef?.undo() },
                                onRedo = { editorRef?.redo() },
                                onToggleComment = {
                                    val tab = activeTab
                                    val updated = CommentToggler.toggleLines(
                                        tab.content,
                                        tab.cursorLine,
                                        tab.cursorLine,
                                        tab.language
                                    )
                                    onTextChanged(tab.id, updated)
                                },
                                onIndentLine = { indentCurrentLine(true) },
                                onOutdentLine = { indentCurrentLine(false) },
                                onSave = onSaveActive
                            )
                        }
                    }

                    // Draggable Console / Output / Problems / Build Panel (COLLAPSED before Run)
                    IdeBottomPanel(
                        selectedTab = selectedBottomTab,
                        sheetState = consoleSheetState,
                        consoleEntries = consoleEntries,
                        runState = runState,
                        pendingPrompt = pendingPrompt,
                        diagnostics = diagnostics,
                        terminalFontSizeSp = settings.terminalFontSizeSp,
                        terminalColorScheme = settings.terminalColorScheme,
                        autoScroll = settings.terminalAutoScroll,
                        onSelectTab = onSelectBottomTab,
                        onSetSheetState = onSetConsoleSheetState,
                        onInputFocusChanged = { focused -> consoleInputFocused = focused },
                        onSubmitInput = onSubmitInput,
                        onStopRun = onStop,
                        onRestartRun = onRestart,
                        onClearConsole = onClearConsole,
                        onDiagnosticClick = { item ->
                            if (activeTab?.relativePath == item.relativePath) {
                                jumpToLine(item.line, item.column)
                            }
                        },
                        modifier = if (consoleSheetState == ConsoleSheetState.FULLSCREEN) {
                            Modifier.weight(1f)
                        } else {
                            Modifier
                        }
                    )

                    // Compact Status Bar & Bottom Navigation (hidden when keyboard is open or terminal fullscreen)
                    if (!isImeVisible && consoleSheetState != ConsoleSheetState.FULLSCREEN) {
                        StatusStrip(
                            language = activeTab?.language?.displayName ?: "—",
                            cursorText = if (activeTab != null) "${activeTab.cursorLine}:${activeTab.cursorColumn}" else "—",
                            errorCount = errorCount,
                            isDirty = activeTab?.isDirty == true,
                            onClickLanguage = { if (activeTab != null) showLanguagePicker = true },
                            onClickCursor = { if (activeTab != null) showGoToLineDialog = true },
                            onClickErrors = {
                                onSelectBottomTab(BottomPanelTab.PROBLEMS)
                                onSetConsoleSheetState(ConsoleSheetState.PARTIAL)
                            }
                        )
                        HorizontalDivider(thickness = 1.dp, color = MaterialTheme.colorScheme.outline)
                        IdeBottomNavBar(
                            terminalOpen = consoleSheetState != ConsoleSheetState.COLLAPSED,
                            searchOpen = showFindBar,
                            moreMenuExpanded = showMoreNavMenu,
                            onFilesClick = {
                                if (isWideScreen) wideSidebarVisible = !wideSidebarVisible
                                else scope.launch { drawerState.open() }
                            },
                            onSearchClick = { if (activeTab != null) showFindBar = !showFindBar },
                            onTerminalClick = {
                                if (consoleSheetState == ConsoleSheetState.COLLAPSED) {
                                    onSelectBottomTab(BottomPanelTab.OUTPUT)
                                    onSetConsoleSheetState(ConsoleSheetState.PARTIAL)
                                } else {
                                    onSetConsoleSheetState(ConsoleSheetState.COLLAPSED)
                                }
                            },
                            onPackagesClick = onOpenPackages,
                            onMoreClick = { showMoreNavMenu = true },
                            onDismissMore = { showMoreNavMenu = false },
                            onCommandPalette = { showMoreNavMenu = false; showCommandPalette = true },
                            onOpenProblems = {
                                showMoreNavMenu = false
                                onSelectBottomTab(BottomPanelTab.PROBLEMS)
                                onSetConsoleSheetState(ConsoleSheetState.PARTIAL)
                            },
                            onOpenPreview = { showMoreNavMenu = false; onOpenPreview() },
                            onOpenSettings = { showMoreNavMenu = false; onOpenSettings() },
                            onGoHome = { showMoreNavMenu = false; onBack() }
                        )
                    }
                }
            }
        }
    }

    if (isWideScreen) {
        workspaceBody()
    } else {
        ModalNavigationDrawer(
            drawerState = drawerState,
            drawerContent = {
                ModalDrawerSheet(
                    drawerContainerColor = MaterialTheme.colorScheme.surface,
                    modifier = Modifier.width(300.dp)
                ) {
                    Box(modifier = Modifier.fillMaxSize().statusBarsPadding()) {
                        explorerContent()
                    }
                }
            }
        ) {
            workspaceBody()
        }
    }

    if (showCommandPalette) {
        val commands = listOf(
            IdeCommand("run", "Запустить файл / проект", "Выполнить Python или открыть Web Preview", onRun),
            IdeCommand("stop", "Остановить выполнение", "Прервать текущий процесс Python", onStop),
            IdeCommand("save", "Сохранить файл", "Записать изменения активной вкладки", onSaveActive),
            IdeCommand("find", "Найти и заменить", "Открыть панель поиска в файле") { showFindBar = true },
            IdeCommand("goto", "Перейти к строке…", "Установить курсор на нужную строку") { showGoToLineDialog = true },
            IdeCommand("explorer", "Показать проводник файлов", "Открыть дерево проекта") {
                if (isWideScreen) wideSidebarVisible = true
                else scope.launch { drawerState.open() }
            },
            IdeCommand("terminal", "Показать / скрыть терминал", "Переключить нижнюю панель") {
                onSelectBottomTab(BottomPanelTab.TERMINAL)
                onSetConsoleSheetState(
                    if (consoleSheetState == ConsoleSheetState.COLLAPSED) ConsoleSheetState.PARTIAL
                    else ConsoleSheetState.COLLAPSED
                )
            },
            IdeCommand("problems", "Открыть ошибки", "Показать диагностику активного файла") {
                onSelectBottomTab(BottomPanelTab.PROBLEMS)
                onSetConsoleSheetState(ConsoleSheetState.PARTIAL)
            },
            IdeCommand("packages", "Пакеты Python (PyPI)", "Управлять библиотеками проекта", onOpenPackages),
            IdeCommand("preview", "Открыть Web Preview", "Локальный предпросмотр HTML/CSS/JS", onOpenPreview),
            IdeCommand("theme", "Сменить тему оформления", "Переключить Graphite / AMOLED / Silver / Nord", onCycleTheme),
            IdeCommand("settings", "Настройки", "Параметры редактора, темы и клавиатуры", onOpenSettings),
            IdeCommand("home", "К списку проектов", "Вернуться на главный экран", onBack)
        )
        CommandPaletteDialog(commands = commands, onDismiss = { showCommandPalette = false })
    }

    if (showLanguagePicker && activeTab != null) {
        LanguagePickerDialog(
            current = activeTab.language,
            onSelect = { lang -> onChangeTabLanguage(activeTab.id, lang) },
            onDismiss = { showLanguagePicker = false }
        )
    }

    if (showGoToLineDialog) {
        var lineInput by remember { mutableStateOf("") }
        AlertDialog(
            onDismissRequest = { showGoToLineDialog = false },
            title = { Text("Перейти к строке") },
            text = {
                OutlinedTextField(
                    value = lineInput,
                    onValueChange = { lineInput = it.filter { ch -> ch.isDigit() } },
                    singleLine = true,
                    label = { Text("Номер строки") },
                    modifier = Modifier.fillMaxWidth()
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        lineInput.toIntOrNull()?.let { jumpToLine(it) }
                        showGoToLineDialog = false
                    }
                ) { Text("Перейти") }
            },
            dismissButton = {
                TextButton(onClick = { showGoToLineDialog = false }) { Text("Отмена") }
            }
        )
    }

    if (showRunConfigDialog) {
        var entry by remember(runConfig) { mutableStateOf(runConfig.entryRelativePath) }
        var args by remember(runConfig) { mutableStateOf(runConfig.arguments) }
        var cwd by remember(runConfig) { mutableStateOf(runConfig.workingDirectoryRelative) }
        AlertDialog(
            onDismissRequest = { showRunConfigDialog = false },
            title = { Text("Конфигурация запуска") },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(
                        value = entry,
                        onValueChange = { entry = it },
                        singleLine = true,
                        label = { Text("Файл запуска (относительный путь)") },
                        modifier = Modifier.fillMaxWidth()
                    )
                    OutlinedTextField(
                        value = args,
                        onValueChange = { args = it },
                        singleLine = true,
                        label = { Text("Аргументы CLI") },
                        modifier = Modifier.fillMaxWidth()
                    )
                    OutlinedTextField(
                        value = cwd,
                        onValueChange = { cwd = it },
                        singleLine = true,
                        label = { Text("Рабочая папка (опционально)") },
                        modifier = Modifier.fillMaxWidth()
                    )
                }
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        onUpdateRunConfig(
                            runConfig.copy(
                                entryRelativePath = entry.trim(),
                                arguments = args.trim(),
                                workingDirectoryRelative = cwd.trim()
                            )
                        )
                        showRunConfigDialog = false
                    }
                ) { Text("Сохранить") }
            },
            dismissButton = {
                TextButton(onClick = { showRunConfigDialog = false }) { Text("Отмена") }
            }
        )
    }
}

@Composable
private fun StatusStrip(
    language: String,
    cursorText: String,
    errorCount: Int,
    isDirty: Boolean,
    onClickLanguage: () -> Unit,
    onClickCursor: () -> Unit,
    onClickErrors: () -> Unit
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .height(26.dp)
            .background(MaterialTheme.colorScheme.background)
            .padding(horizontal = 10.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp)
    ) {
        Text(
            text = language,
            fontSize = 11.sp,
            fontFamily = FontFamily.Monospace,
            color = MaterialTheme.colorScheme.primary,
            maxLines = 1,
            softWrap = false,
            modifier = Modifier.clickable(onClick = onClickLanguage)
        )
        Text(
            text = "·",
            fontSize = 11.sp,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )
        Text(
            text = cursorText,
            fontSize = 11.sp,
            fontFamily = FontFamily.Monospace,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            maxLines = 1,
            softWrap = false,
            modifier = Modifier.clickable(onClick = onClickCursor)
        )
        Text(
            text = "·",
            fontSize = 11.sp,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )
        Text(
            text = "UTF-8",
            fontSize = 11.sp,
            fontFamily = FontFamily.Monospace,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            maxLines = 1,
            softWrap = false
        )
        Text(
            text = "·",
            fontSize = 11.sp,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )
        Text(
            text = "$errorCount ош.",
            fontSize = 11.sp,
            fontFamily = FontFamily.Monospace,
            color = if (errorCount > 0) KotoPalette.StopRed else MaterialTheme.colorScheme.onSurfaceVariant,
            maxLines = 1,
            softWrap = false,
            modifier = Modifier.clickable(onClick = onClickErrors)
        )
        Spacer(Modifier.weight(1f))
        Text(
            text = if (isDirty) "Изм." else "Сохр.",
            fontSize = 11.sp,
            color = if (isDirty) KotoPalette.WarningAmber else KotoPalette.RunGreen,
            maxLines = 1,
            softWrap = false
        )
    }
}

@Composable
private fun IdeBottomNavBar(
    terminalOpen: Boolean,
    searchOpen: Boolean,
    moreMenuExpanded: Boolean,
    onFilesClick: () -> Unit,
    onSearchClick: () -> Unit,
    onTerminalClick: () -> Unit,
    onPackagesClick: () -> Unit,
    onMoreClick: () -> Unit,
    onDismissMore: () -> Unit,
    onCommandPalette: () -> Unit,
    onOpenProblems: () -> Unit,
    onOpenPreview: () -> Unit,
    onOpenSettings: () -> Unit,
    onGoHome: () -> Unit
) {
    Surface(
        color = MaterialTheme.colorScheme.surface,
        modifier = Modifier.fillMaxWidth()
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .height(52.dp)
                .padding(horizontal = 4.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            BottomNavItem(
                icon = Icons.Default.Folder,
                label = "Файлы",
                active = false,
                onClick = onFilesClick,
                modifier = Modifier.weight(1f)
            )
            BottomNavItem(
                icon = Icons.Default.Search,
                label = "Поиск",
                active = searchOpen,
                onClick = onSearchClick,
                modifier = Modifier.weight(1f)
            )
            BottomNavItem(
                icon = Icons.Default.Terminal,
                label = "Терминал",
                active = terminalOpen,
                onClick = onTerminalClick,
                modifier = Modifier.weight(1f)
            )
            BottomNavItem(
                icon = Icons.Default.Extension,
                label = "Пакеты",
                active = false,
                onClick = onPackagesClick,
                modifier = Modifier.weight(1f)
            )
            Box(modifier = Modifier.weight(1f), contentAlignment = Alignment.Center) {
                BottomNavItem(
                    icon = Icons.Default.MoreHoriz,
                    label = "Ещё",
                    active = moreMenuExpanded,
                    onClick = onMoreClick,
                    modifier = Modifier.fillMaxWidth()
                )
                DropdownMenu(
                    expanded = moreMenuExpanded,
                    onDismissRequest = onDismissMore
                ) {
                    DropdownMenuItem(
                        leadingIcon = { Icon(Icons.Default.Tune, contentDescription = null, modifier = Modifier.size(18.dp)) },
                        text = { Text("Палитра команд") },
                        onClick = onCommandPalette
                    )
                    DropdownMenuItem(
                        leadingIcon = { Icon(Icons.Default.ErrorOutline, contentDescription = null, modifier = Modifier.size(18.dp)) },
                        text = { Text("Ошибки") },
                        onClick = onOpenProblems
                    )
                    DropdownMenuItem(
                        leadingIcon = { Icon(Icons.Default.Language, contentDescription = null, modifier = Modifier.size(18.dp)) },
                        text = { Text("Web Preview") },
                        onClick = onOpenPreview
                    )
                    DropdownMenuItem(
                        leadingIcon = { Icon(Icons.Default.Settings, contentDescription = null, modifier = Modifier.size(18.dp)) },
                        text = { Text("Настройки") },
                        onClick = onOpenSettings
                    )
                    DropdownMenuItem(
                        leadingIcon = { Icon(Icons.Default.Home, contentDescription = null, modifier = Modifier.size(18.dp)) },
                        text = { Text("На главную") },
                        onClick = onGoHome
                    )
                }
            }
        }
    }
}

@Composable
private fun BottomNavItem(
    icon: ImageVector,
    label: String,
    active: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    val color = if (active) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant
    Column(
        modifier = modifier
            .fillMaxHeight()
            .clickable(onClick = onClick)
            .padding(vertical = 4.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        Icon(imageVector = icon, contentDescription = label, tint = color, modifier = Modifier.size(19.dp))
        Spacer(Modifier.height(2.dp))
        Text(
            text = label,
            fontSize = 10.sp,
            color = color,
            maxLines = 1,
            softWrap = false,
            overflow = TextOverflow.Ellipsis
        )
    }
}
""",
        f"{base}/ui/screens/WebPreviewScreen.kt": """package com.koto.studio.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.JsConsoleMessage
import com.koto.studio.preview.WebPreviewHost
import com.koto.studio.ui.theme.KotoPalette
import java.io.File

@Composable
fun WebPreviewScreen(
    projectDir: File,
    entryFileName: String = "index.html",
    onBack: () -> Unit
) {
    var reloadToken by remember { mutableIntStateOf(1) }
    var mobileMode by remember { mutableStateOf(true) }
    var zoomPercent by remember { mutableIntStateOf(100) }
    val consoleLogs = remember { mutableStateListOf<JsConsoleMessage>() }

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
                    title = {
                        Text(
                            text = "Web Preview",
                            fontSize = 16.sp,
                            fontWeight = FontWeight.SemiBold,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis
                        )
                    },
                    navigationIcon = {
                        IconButton(onClick = onBack) {
                            Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Назад")
                        }
                    },
                    actions = {
                        TextButton(onClick = { mobileMode = !mobileMode }) {
                            Text(if (mobileMode) "Мобильный" else "Широкий", maxLines = 1, softWrap = false)
                        }
                        TextButton(onClick = { zoomPercent = if (zoomPercent >= 125) 75 else zoomPercent + 25 }) {
                            Text("$zoomPercent%", maxLines = 1, softWrap = false)
                        }
                        IconButton(onClick = {
                            consoleLogs.clear()
                            reloadToken++
                        }) {
                            Icon(Icons.Default.Refresh, contentDescription = "Обновить")
                        }
                    }
                )
                HorizontalDivider(color = MaterialTheme.colorScheme.outline)
            }
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .windowInsetsPadding(WindowInsets.navigationBars.union(WindowInsets.ime)),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            WebPreviewHost(
                projectDir = projectDir,
                entryFileName = entryFileName,
                reloadToken = reloadToken,
                zoomPercent = zoomPercent,
                modifier = if (mobileMode) {
                    Modifier.width(390.dp).weight(1f)
                } else {
                    Modifier.fillMaxWidth().weight(1f)
                },
                onConsoleMessage = { consoleLogs.add(it) }
            )
            if (consoleLogs.isNotEmpty()) {
                HorizontalDivider(color = MaterialTheme.colorScheme.outline)
                LazyColumn(
                    modifier = Modifier
                        .fillMaxWidth()
                        .heightIn(max = 128.dp)
                        .background(MaterialTheme.colorScheme.surface)
                        .padding(8.dp)
                ) {
                    items(consoleLogs) { msg ->
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            Text(
                                text = msg.level,
                                fontFamily = FontFamily.Monospace,
                                fontSize = 11.sp,
                                color = if (msg.level.equals("ERROR", ignoreCase = true)) {
                                    KotoPalette.StopRed
                                } else {
                                    MaterialTheme.colorScheme.primary
                                }
                            )
                            Text(
                                text = "L${msg.line}: ${msg.message}",
                                fontFamily = FontFamily.Monospace,
                                fontSize = 11.sp,
                                color = MaterialTheme.colorScheme.onSurface
                            )
                        }
                    }
                }
            }
        }
    }
}
""",
        f"{base}/navigation/KotoRoutes.kt": """package com.koto.studio.navigation

object KotoRoutes {
    const val HOME = "home"
    const val SETTINGS = "settings"
    const val MY_FILES = "my_files"
    const val TRASH = "trash"
    const val EDITOR = "editor/{projectId}"
    const val PREVIEW = "preview/{projectId}"
    const val PACKAGES = "packages/{projectId}"
    const val STANDALONE_PROJECT_ID = "__standalone__"

    fun editor(projectId: String) = "editor/$projectId"
    fun preview(projectId: String) = "preview/$projectId"
    fun packages(projectId: String) = "packages/$projectId"
}
""",
        f"{base}/navigation/KotoNavHost.kt": """package com.koto.studio.navigation

import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.documentfile.provider.DocumentFile
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.koto.studio.KotoStudioApp
import com.koto.studio.core.AppResult
import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.EditorTab
import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.InstalledPackageRecord
import com.koto.studio.domain.model.PackageOperationState
import com.koto.studio.domain.model.ProjectRecord
import com.koto.studio.domain.model.ProjectSessionState
import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.domain.model.PyPiPackageInfo
import com.koto.studio.domain.model.RunConfiguration
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.domain.model.TrashItem
import com.koto.studio.domain.model.TrashItemKind
import com.koto.studio.editor.LanguageDetector
import com.koto.studio.editor.TextMateManager
import com.koto.studio.filesystem.AutoSaveGuard
import com.koto.studio.filesystem.FileShareHelper
import com.koto.studio.filesystem.ProjectFileOps
import com.koto.studio.filesystem.SafFileTreeManager
import com.koto.studio.filesystem.StandaloneFilesManager
import com.koto.studio.packages.WheelInstaller
import com.koto.studio.projects.SafeZipManager
import com.koto.studio.runtime.EntryFileSelector
import com.koto.studio.runtime.RunDispatchResult
import com.koto.studio.settings.DiagnosticsExporter
import com.koto.studio.settings.SettingsScreen
import com.koto.studio.ui.components.BottomPanelTab
import com.koto.studio.ui.components.ConsoleSheetState
import com.koto.studio.ui.screens.EditorWorkspaceScreen
import com.koto.studio.ui.screens.HomeScreen
import com.koto.studio.ui.screens.MyFilesScreen
import com.koto.studio.ui.screens.PackagesScreen
import com.koto.studio.ui.screens.WebPreviewScreen
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File
import java.util.UUID

@Composable
fun KotoNavHost(
    app: KotoStudioApp,
    settings: StudioSettings
) {
    val navController = rememberNavController()
    val scope = rememberCoroutineScope()
    val projects by app.projectRepository.observeProjects().collectAsState(initial = emptyList())
    val fileTreeManager = remember { SafFileTreeManager(app) }
    var pendingExportProject by remember { mutableStateOf<ProjectRecord?>(null) }
    var lastActiveProjectId by remember { mutableStateOf<String?>(null) }
    var fileCounts by remember { mutableStateOf<Map<String, Int>>(emptyMap()) }
    var trashRevision by remember { mutableIntStateOf(0) }
    var standaloneRevision by remember { mutableIntStateOf(0) }
    var trashItems by remember { mutableStateOf<List<TrashItem>>(emptyList()) }
    var standaloneFiles by remember { mutableStateOf<List<FileNode>>(emptyList()) }

    LaunchedEffect(projects) {
        fileCounts = withContext(Dispatchers.IO) {
            projects.associate { project ->
                val dir = File(project.locationUri)
                project.id to if (dir.exists()) countProjectFiles(dir) else 0
            }
        }
    }

    LaunchedEffect(trashRevision) {
        trashItems = withContext(Dispatchers.IO) { app.trashManager.listItems() }
    }

    LaunchedEffect(standaloneRevision) {
        standaloneFiles = withContext(Dispatchers.IO) { app.standaloneFilesManager.listRecursive() }
    }

    val openFolderLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.OpenDocumentTree()
    ) { uri: Uri? ->
        if (uri == null) return@rememberLauncherForActivityResult
        fileTreeManager.persistTreePermission(uri)
        scope.launch(Dispatchers.IO) {
            val doc = DocumentFile.fromTreeUri(app, uri)
            val name = doc?.name?.takeIf { it.isNotBlank() } ?: "SAF Folder"
            val id = UUID.randomUUID().toString()
            val localDir = File(app.filesDir, "projects/$id").apply { mkdirs() }
            if (doc != null) {
                copyDocumentTreeToLocal(app, doc, localDir)
            }
            val record = ProjectRecord(
                id = id,
                name = name,
                language = "Mixed",
                locationUri = localDir.absolutePath,
                modifiedAtMillis = System.currentTimeMillis(),
                templateType = ProjectTemplateType.EMPTY
            )
            app.projectRepository.upsert(record)
            withContext(Dispatchers.Main) {
                navController.navigate(KotoRoutes.editor(record.id))
            }
        }
    }

    val importZipLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.OpenDocument()
    ) { uri: Uri? ->
        if (uri == null) return@rememberLauncherForActivityResult
        scope.launch(Dispatchers.IO) {
            val id = UUID.randomUUID().toString()
            val targetDir = File(app.filesDir, "projects/$id").apply { mkdirs() }
            val extracted = runCatching {
                app.contentResolver.openInputStream(uri)?.use { stream ->
                    SafeZipManager.extractSafely(stream, targetDir)
                } ?: 0
            }
            if (extracted.isSuccess) {
                val docName = DocumentFile.fromSingleUri(app, uri)?.name
                    ?.removeSuffix(".zip")
                    ?.takeIf { it.isNotBlank() } ?: "Imported Project"
                val record = ProjectRecord(
                    id = id,
                    name = docName,
                    language = "Imported",
                    locationUri = targetDir.absolutePath,
                    modifiedAtMillis = System.currentTimeMillis(),
                    templateType = ProjectTemplateType.EMPTY
                )
                app.projectRepository.upsert(record)
                withContext(Dispatchers.Main) {
                    navController.navigate(KotoRoutes.editor(record.id))
                }
            }
        }
    }

    val exportProjectZipLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.CreateDocument("application/zip")
    ) { uri: Uri? ->
        val project = pendingExportProject ?: return@rememberLauncherForActivityResult
        pendingExportProject = null
        if (uri == null) return@rememberLauncherForActivityResult
        scope.launch(Dispatchers.IO) {
            val dir = File(project.locationUri)
            if (dir.exists()) {
                runCatching {
                    app.contentResolver.openOutputStream(uri)?.use { out ->
                        SafeZipManager.exportDirectory(dir, out)
                    }
                }
            }
        }
    }

    val exportDiagnosticsLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.CreateDocument("text/plain")
    ) { uri: Uri? ->
        if (uri == null) return@rememberLauncherForActivityResult
        scope.launch(Dispatchers.IO) {
            val report = DiagnosticsExporter.buildReport(
                settings = settings,
                projectCount = projects.size,
                pythonInfo = app.pythonRuntime.getRuntimeVersionInfo()
            )
            runCatching {
                app.contentResolver.openOutputStream(uri)?.use { out ->
                    out.write(report.toByteArray(Charsets.UTF_8))
                }
            }
        }
    }

    NavHost(navController = navController, startDestination = KotoRoutes.HOME) {
        composable(KotoRoutes.HOME) {
            HomeScreen(
                projects = projects,
                fileCounts = fileCounts,
                trashCount = trashItems.size,
                internalFilesRoot = app.filesDir.absolutePath,
                onOpenProject = { navController.navigate(KotoRoutes.editor(it.id)) },
                onOpenMyFiles = {
                    standaloneRevision++
                    trashRevision++
                    navController.navigate(KotoRoutes.MY_FILES)
                },
                onOpenTrash = {
                    trashRevision++
                    navController.navigate(KotoRoutes.TRASH)
                },
                onCreateQuickFile = { fileName, language, targetProjectId ->
                    scope.launch(Dispatchers.IO) {
                        val safeName = if (FileSafetyUtils.isValidFileName(fileName)) fileName else {
                            val ext = language.extensions.firstOrNull() ?: "txt"
                            "script.$ext"
                        }
                        val targetProject = if (targetProjectId != null) {
                            projects.firstOrNull { it.id == targetProjectId }
                        } else null

                        if (targetProject != null) {
                            val dir = File(targetProject.locationUri).apply { mkdirs() }
                            val targetFile = FileSafetyUtils.resolveSafeChild(dir, safeName)
                            if (!targetFile.exists()) {
                                // Strictly 0 bytes — no boilerplate, comments, or Hello World
                                targetFile.writeBytes(ByteArray(0))
                            }
                            AutoSaveGuard.clearDeleted(targetFile.absolutePath)
                            app.sessionStore.save(
                                targetProject.id,
                                ProjectSessionState(
                                    openRelativePaths = listOf(safeName),
                                    activeRelativePath = safeName,
                                    cursorByPath = mapOf(safeName to "1:1")
                                )
                            )
                            withContext(Dispatchers.Main) {
                                navController.navigate(KotoRoutes.editor(targetProject.id))
                            }
                        } else {
                            val createdRes = app.standaloneFilesManager.createEmptyFile(relativePath = safeName)
                            if (createdRes is AppResult.Success) {
                                app.sessionStore.save(
                                    KotoRoutes.STANDALONE_PROJECT_ID,
                                    ProjectSessionState(
                                        openRelativePaths = listOf(safeName),
                                        activeRelativePath = safeName,
                                        cursorByPath = mapOf(safeName to "1:1")
                                    )
                                )
                                standaloneRevision++
                                withContext(Dispatchers.Main) {
                                    navController.navigate(KotoRoutes.editor(KotoRoutes.STANDALONE_PROJECT_ID))
                                }
                            }
                        }
                    }
                },
                onCreateProject = { name, tpl ->
                    scope.launch {
                        val res = app.projectManager.createProject(name, tpl)
                        if (res is AppResult.Success) {
                            navController.navigate(KotoRoutes.editor(res.value.id))
                        }
                    }
                },
                onOpenFolder = { openFolderLauncher.launch(null) },
                onImportZip = { importZipLauncher.launch(arrayOf("application/zip", "application/x-zip-compressed")) },
                onToggleFavorite = { project ->
                    scope.launch { app.projectRepository.toggleFavorite(project.id, !project.isFavorite) }
                },
                onRenameProject = { project, newName ->
                    scope.launch { app.projectRepository.rename(project.id, newName) }
                },
                onShareProject = { project ->
                    FileShareHelper.shareProjectSummary(app, project.name, fileCounts[project.id] ?: 0)
                },
                onExportProject = { project ->
                    pendingExportProject = project
                    exportProjectZipLauncher.launch("${project.name.replace(' ', '_')}.zip")
                },
                onRemoveRecent = { project ->
                    scope.launch { app.projectRepository.removeFromRecents(project.id) }
                },
                onDeleteProject = { project ->
                    scope.launch(Dispatchers.IO) {
                        val dir = File(project.locationUri)
                        if (app.trashManager.isInternalPath(dir)) {
                            app.trashManager.moveProjectToTrash(project)
                        } else if (dir.exists()) {
                            AutoSaveGuard.markDeletedTree(dir)
                            dir.deleteRecursively()
                        }
                        app.projectRepository.removeFromRecents(project.id)
                        app.sessionStore.save(project.id, ProjectSessionState())
                        trashRevision++
                    }
                },
                onOpenSettings = { navController.navigate(KotoRoutes.SETTINGS) }
            )
        }

        composable(KotoRoutes.MY_FILES) {
            MyFilesHost(
                initialTab = 0,
                app = app,
                files = standaloneFiles,
                trashItems = trashItems,
                onRefreshStandalone = { standaloneRevision++ },
                onRefreshTrash = { trashRevision++ },
                onRestoreProject = { item ->
                    scope.launch(Dispatchers.IO) {
                        app.projectRepository.upsert(app.trashManager.restoreProjectRecord(item))
                    }
                },
                onOpenStandaloneFile = { node ->
                    app.sessionStore.save(
                        KotoRoutes.STANDALONE_PROJECT_ID,
                        ProjectSessionState(
                            openRelativePaths = listOf(node.relativePath),
                            activeRelativePath = node.relativePath,
                            cursorByPath = mapOf(node.relativePath to "1:1")
                        )
                    )
                    navController.navigate(KotoRoutes.editor(KotoRoutes.STANDALONE_PROJECT_ID))
                },
                onBack = { navController.popBackStack() }
            )
        }

        composable(KotoRoutes.TRASH) {
            MyFilesHost(
                initialTab = 1,
                app = app,
                files = standaloneFiles,
                trashItems = trashItems,
                onRefreshStandalone = { standaloneRevision++ },
                onRefreshTrash = { trashRevision++ },
                onRestoreProject = { item ->
                    scope.launch(Dispatchers.IO) {
                        app.projectRepository.upsert(app.trashManager.restoreProjectRecord(item))
                    }
                },
                onOpenStandaloneFile = { node ->
                    app.sessionStore.save(
                        KotoRoutes.STANDALONE_PROJECT_ID,
                        ProjectSessionState(
                            openRelativePaths = listOf(node.relativePath),
                            activeRelativePath = node.relativePath,
                            cursorByPath = mapOf(node.relativePath to "1:1")
                        )
                    )
                    navController.navigate(KotoRoutes.editor(KotoRoutes.STANDALONE_PROJECT_ID))
                },
                onBack = { navController.popBackStack() }
            )
        }

        composable(KotoRoutes.SETTINGS) {
            val pythonInfo = remember { app.pythonRuntime.getRuntimeVersionInfo() }
            val activeId = lastActiveProjectId?.takeIf { it != KotoRoutes.STANDALONE_PROJECT_ID }
                ?: projects.firstOrNull()?.id
            val storageSummary = remember(projects.size, standaloneFiles.size, trashItems.size) {
                val root = app.filesDir.absolutePath
                "Внутреннее хранилище: $root"
            }
            SettingsScreen(
                settings = settings,
                pythonInfo = pythonInfo,
                textMateError = TextMateManager.lastError,
                storageSummary = storageSummary,
                trashCount = trashItems.size,
                hasActiveProject = activeId != null,
                onBack = { navController.popBackStack() },
                onUpdate = { transform -> scope.launch { app.settingsRepository.update(transform) } },
                onOpenPackages = activeId?.let { id -> { navController.navigate(KotoRoutes.packages(id)) } },
                onOpenMyFiles = {
                    standaloneRevision++
                    trashRevision++
                    navController.navigate(KotoRoutes.MY_FILES)
                },
                onOpenTrash = {
                    trashRevision++
                    navController.navigate(KotoRoutes.TRASH)
                },
                onExportDiagnostics = { exportDiagnosticsLauncher.launch("koto-studio-diagnostics.txt") }
            )
        }

        composable(KotoRoutes.PACKAGES) { backStack ->
            val projectId = backStack.arguments?.getString("projectId").orEmpty()
            val project = projects.firstOrNull { it.id == projectId }
            val projectDir = project?.let { File(it.locationUri) }
            var installedPackages by remember(projectId) { mutableStateOf<List<InstalledPackageRecord>>(emptyList()) }
            var searchedPackage by remember(projectId) { mutableStateOf<PyPiPackageInfo?>(null) }
            var packageOp by remember(projectId) { mutableStateOf(PackageOperationState()) }
            var requirementsText by remember(projectId) { mutableStateOf("") }

            fun refreshPackages() {
                val dir = projectDir ?: return
                installedPackages = WheelInstaller.listInstalled(dir)
                val reqFile = File(dir, "requirements.txt")
                requirementsText = if (reqFile.exists()) reqFile.readText(Charsets.UTF_8) else ""
            }

            LaunchedEffect(projectId, project?.locationUri) {
                refreshPackages()
            }

            PackagesScreen(
                projectName = project?.name ?: "Проект",
                installedPackages = installedPackages,
                searchedPackage = searchedPackage,
                operationState = packageOp,
                requirementsText = requirementsText,
                onBack = { navController.popBackStack() },
                onRefresh = { refreshPackages() },
                onSearch = { query ->
                    scope.launch {
                        packageOp = PackageOperationState(busy = true, packageName = query, stage = "Поиск на PyPI…", progressPercent = 30)
                        when (val res = app.packageController.search(query)) {
                            is AppResult.Success -> {
                                searchedPackage = res.value
                                packageOp = PackageOperationState()
                            }
                            is AppResult.Failure -> {
                                searchedPackage = null
                                packageOp = PackageOperationState(lastError = res.message)
                            }
                        }
                    }
                },
                onInstall = { pkgName, version ->
                    val dir = projectDir ?: return@PackagesScreen
                    scope.launch {
                        app.packageController.install(
                            projectDir = dir,
                            packageName = pkgName,
                            version = version,
                            onProgress = { state -> packageOp = state }
                        )
                        installedPackages = WheelInstaller.listInstalled(dir)
                    }
                },
                onUninstall = { pkgName ->
                    val dir = projectDir ?: return@PackagesScreen
                    val removed = WheelInstaller.uninstall(dir, pkgName)
                    installedPackages = WheelInstaller.listInstalled(dir)
                    packageOp = if (removed) {
                        PackageOperationState(lastLog = "Удалён пакет: $pkgName")
                    } else {
                        PackageOperationState(lastError = "Не удалось удалить $pkgName (возможно, встроен в APK)")
                    }
                },
                onSaveRequirements = { updated ->
                    val dir = projectDir ?: return@PackagesScreen
                    requirementsText = updated
                    File(dir, "requirements.txt").writeText(updated, Charsets.UTF_8)
                    packageOp = PackageOperationState(lastLog = "requirements.txt сохранён")
                },
                onInstallRequirements = {
                    val dir = projectDir ?: return@PackagesScreen
                    scope.launch {
                        val reqFile = File(dir, "requirements.txt")
                        val logs = app.packageController.installFromRequirements(dir, reqFile) { state ->
                            packageOp = state
                        }
                        installedPackages = WheelInstaller.listInstalled(dir)
                        logs.forEach { app.pythonRuntime.appendBuildMessage("[Packages] $it\\n") }
                        packageOp = PackageOperationState(lastLog = "requirements.txt обработан (${logs.size} строк)")
                    }
                }
            )
        }

        composable(KotoRoutes.EDITOR) { backStack ->
            val projectId = backStack.arguments?.getString("projectId").orEmpty()
            val isStandalone = projectId == KotoRoutes.STANDALONE_PROJECT_ID
            val project = if (isStandalone) null else projects.firstOrNull { it.id == projectId }
            val projectDir = if (isStandalone) app.standaloneFilesManager.rootDir else project?.let { File(it.locationUri) }
            val displayProjectName = if (isStandalone) "Мои файлы" else project?.name ?: "Проект"
            var treeRevision by remember(projectId) { mutableIntStateOf(0) }
            var errorMessage by remember(projectId) { mutableStateOf<String?>(null) }

            LaunchedEffect(projectId) {
                if (projectId.isNotBlank() && !isStandalone) lastActiveProjectId = projectId
            }

            val files = remember(projectDir?.absolutePath, treeRevision) {
                if (projectDir != null && projectDir.exists()) loadTreeRecursive(projectDir, projectDir)
                else emptyList()
            }

            val openTabs = remember(projectId) { mutableStateListOf<EditorTab>() }
            var activeTabId by remember(projectId) { mutableStateOf<String?>(null) }
            var sessionLoaded by remember(projectId) { mutableStateOf(false) }

            val consoleEntries by app.pythonRuntime.console.collectAsState()
            val runState by app.pythonRuntime.state.collectAsState()
            val pendingPrompt by app.pythonRuntime.pendingPrompt.collectAsState()
            var selectedBottomTab by remember(projectId) { mutableStateOf(BottomPanelTab.OUTPUT) }
            var consoleSheetState by remember(projectId) { mutableStateOf(ConsoleSheetState.COLLAPSED) }
            var runConfig by remember(projectId) {
                mutableStateOf(
                    RunConfiguration(
                        projectId = projectId,
                        entryRelativePath = "",
                        arguments = settings.defaultRunArgs,
                        workingDirectoryRelative = settings.defaultWorkingDir
                    )
                )
            }

            fun persistSession() {
                val cursors = openTabs.associate { it.relativePath to "${it.cursorLine}:${it.cursorColumn}" }
                app.sessionStore.save(
                    projectId,
                    ProjectSessionState(
                        openRelativePaths = openTabs.map { it.relativePath },
                        activeRelativePath = activeTabId,
                        cursorByPath = cursors
                    )
                )
            }

            fun openRelativeFile(relativePath: String, line: Int = 1, col: Int = 1) {
                val dir = projectDir ?: return
                val existing = openTabs.firstOrNull { it.id == relativePath }
                if (existing != null) {
                    activeTabId = existing.id
                    persistSession()
                    return
                }
                val fileResult = runCatching {
                    val target = FileSafetyUtils.resolveSafeChild(dir, relativePath)
                    require(target.exists() && target.isFile) { "Файл не найден: $relativePath" }
                    target.name to target.readText(Charsets.UTF_8)
                }
                fileResult.onSuccess { (name, content) ->
                    val tab = EditorTab(
                        id = relativePath,
                        projectId = projectId,
                        relativePath = relativePath,
                        fileName = name,
                        language = LanguageDetector.detectFromFileName(name),
                        content = content,
                        savedContent = content,
                        cursorLine = line,
                        cursorColumn = col
                    )
                    openTabs.add(tab)
                    activeTabId = tab.id
                    errorMessage = null
                    persistSession()
                }.onFailure { ex ->
                    val msg = "Ошибка чтения $relativePath: ${ex.message ?: ex.javaClass.simpleName}"
                    errorMessage = msg
                    app.pythonRuntime.appendBuildMessage("$msg\\n")
                }
            }

            LaunchedEffect(projectId, projectDir?.absolutePath) {
                if (projectDir == null || sessionLoaded) return@LaunchedEffect
                if (!isStandalone && project == null) return@LaunchedEffect
                sessionLoaded = true
                val restored = if (settings.restoreTabsOnLaunch || isStandalone) {
                    app.sessionStore.load(projectId)
                } else {
                    ProjectSessionState()
                }
                val validSavedPaths = restored.openRelativePaths.filter {
                    runCatching {
                        val f = FileSafetyUtils.resolveSafeChild(projectDir, it)
                        f.exists() && f.isFile
                    }.getOrDefault(false)
                }
                if (validSavedPaths.isNotEmpty()) {
                    validSavedPaths.forEach { path ->
                        val parts = restored.cursorByPath[path]?.split(":")
                        val line = parts?.getOrNull(0)?.toIntOrNull() ?: 1
                        val col = parts?.getOrNull(1)?.toIntOrNull() ?: 1
                        openRelativeFile(path, line, col)
                    }
                    activeTabId = restored.activeRelativePath?.takeIf { p -> openTabs.any { it.id == p } }
                        ?: openTabs.firstOrNull()?.id
                } else if (!isStandalone && project != null) {
                    val entry = EntryFileSelector.selectBestEntry(files, project.templateType)
                    if (entry != null) {
                        openRelativeFile(entry.relativePath)
                    }
                }
                val defaultEntry = activeTabId ?: if (project != null) {
                    EntryFileSelector.selectBestEntry(files, project.templateType)?.relativePath.orEmpty()
                } else ""
                runConfig = app.runManager.buildDefaultConfig(projectId, defaultEntry).copy(
                    arguments = settings.defaultRunArgs,
                    workingDirectoryRelative = settings.defaultWorkingDir
                )
            }

            // Debounced auto-save guarded by AutoSaveGuard so deleted files are never recreated
            val activeTabSnapshot = openTabs.firstOrNull { it.id == activeTabId }
            LaunchedEffect(activeTabSnapshot?.id, activeTabSnapshot?.content, settings.autoSave, settings.autoSaveIntervalSec) {
                val tab = activeTabSnapshot ?: return@LaunchedEffect
                val dir = projectDir ?: return@LaunchedEffect
                if (!settings.autoSave || !tab.isDirty) return@LaunchedEffect
                delay(settings.autoSaveIntervalSec.coerceIn(2, 30) * 1000L)
                val targetFile = runCatching { FileSafetyUtils.resolveSafeChild(dir, tab.relativePath) }.getOrNull()
                    ?: return@LaunchedEffect
                if (AutoSaveGuard.isBlocked(targetFile.absolutePath) || !targetFile.exists()) return@LaunchedEffect
                if (isStandalone) {
                    withContext(Dispatchers.IO) { targetFile.writeText(tab.content, Charsets.UTF_8) }
                    val idx = openTabs.indexOfFirst { it.id == tab.id }
                    if (idx >= 0) openTabs[idx] = openTabs[idx].copy(savedContent = tab.content)
                    standaloneRevision++
                } else {
                    val res = app.projectManager.saveFileWithHistory(projectId, dir, tab.relativePath, tab.content)
                    if (res is AppResult.Success) {
                        val idx = openTabs.indexOfFirst { it.id == tab.id }
                        if (idx >= 0) openTabs[idx] = openTabs[idx].copy(savedContent = tab.content)
                    }
                }
            }

            EditorWorkspaceScreen(
                projectName = displayProjectName,
                files = files,
                tabs = openTabs,
                activeTabId = activeTabId,
                settings = settings,
                runConfig = runConfig,
                runState = runState,
                consoleEntries = consoleEntries,
                pendingPrompt = pendingPrompt,
                selectedBottomTab = selectedBottomTab,
                consoleSheetState = consoleSheetState,
                errorMessage = errorMessage,
                onDismissError = { errorMessage = null },
                onBack = {
                    persistSession()
                    navController.popBackStack()
                },
                onOpenSettings = {
                    persistSession()
                    navController.navigate(KotoRoutes.SETTINGS)
                },
                onOpenPackages = {
                    persistSession()
                    navController.navigate(KotoRoutes.packages(projectId))
                },
                onOpenPreview = {
                    persistSession()
                    navController.navigate(KotoRoutes.preview(projectId))
                },
                onCycleTheme = {
                    val modes = AppThemeMode.entries
                    val next = modes[(modes.indexOf(settings.themeMode) + 1) % modes.size]
                    scope.launch { app.settingsRepository.update { it.copy(themeMode = next) } }
                },
                onSelectTab = {
                    activeTabId = it
                    persistSession()
                },
                onCloseTab = { id ->
                    openTabs.removeAll { it.id == id }
                    if (activeTabId == id) activeTabId = openTabs.lastOrNull()?.id
                    persistSession()
                },
                onChangeTabLanguage = { tabId, lang ->
                    val index = openTabs.indexOfFirst { it.id == tabId }
                    if (index >= 0) openTabs[index] = openTabs[index].copy(language = lang)
                },
                onOpenFile = { node ->
                    if (!node.isDirectory) openRelativeFile(node.relativePath)
                },
                onCreateFile = { relPath ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = app.standaloneFilesManager.createEmptyFile(dir, relPath)) {
                        is AppResult.Success -> {
                            treeRevision++
                            if (isStandalone) standaloneRevision++
                            val rel = res.value.canonicalFile.relativeTo(dir.canonicalFile).path.replace('\\\\', '/')
                            openRelativeFile(rel, 1, 1)
                        }
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onCreateFolder = { relPath ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = ProjectFileOps.createDirectory(dir, relPath)) {
                        is AppResult.Success -> {
                            treeRevision++
                            if (isStandalone) standaloneRevision++
                        }
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onRefreshTree = { treeRevision++ },
                onRenameNode = { node, newName ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = ProjectFileOps.rename(dir, node.relativePath, newName)) {
                        is AppResult.Success -> {
                            val newRel = res.value.canonicalFile.relativeTo(dir.canonicalFile).path.replace('\\\\', '/')
                            val idx = openTabs.indexOfFirst { it.relativePath == node.relativePath }
                            if (idx >= 0) {
                                openTabs[idx] = openTabs[idx].copy(
                                    id = newRel,
                                    relativePath = newRel,
                                    fileName = res.value.name,
                                    language = LanguageDetector.detectFromFileName(res.value.name)
                                )
                                if (activeTabId == node.relativePath) activeTabId = newRel
                            }
                            treeRevision++
                            if (isStandalone) standaloneRevision++
                            persistSession()
                        }
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onCopyNode = { node, targetRel ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = ProjectFileOps.copy(dir, node.relativePath, targetRel)) {
                        is AppResult.Success -> {
                            treeRevision++
                            if (isStandalone) standaloneRevision++
                        }
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onMoveNode = { node, targetDirRel ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = ProjectFileOps.move(dir, node.relativePath, targetDirRel)) {
                        is AppResult.Success -> {
                            openTabs.removeAll { it.relativePath == node.relativePath }
                            if (activeTabId == node.relativePath) activeTabId = openTabs.lastOrNull()?.id
                            treeRevision++
                            if (isStandalone) standaloneRevision++
                            persistSession()
                        }
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onDuplicateNode = { node ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = app.standaloneFilesManager.duplicate(dir, node.relativePath)) {
                        is AppResult.Success -> {
                            treeRevision++
                            if (isStandalone) standaloneRevision++
                        }
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onShareNode = { node ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    val target = runCatching { FileSafetyUtils.resolveSafeChild(dir, node.relativePath) }.getOrNull()
                    if (target != null) FileShareHelper.shareTextFile(app, target)
                },
                onDeleteNode = { node ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    val target = runCatching { FileSafetyUtils.resolveSafeChild(dir, node.relativePath) }.getOrNull()
                        ?: return@EditorWorkspaceScreen
                    val res = if (app.trashManager.isInternalPath(target)) {
                        app.trashManager.moveFileOrDirToTrash(target)
                    } else {
                        fileTreeManager.deleteLocalRecursively(dir, node.relativePath)
                    }
                    when (res) {
                        is AppResult.Success -> {
                            AutoSaveGuard.markDeleted(target.absolutePath)
                            openTabs.removeAll { it.relativePath == node.relativePath || it.relativePath.startsWith(node.relativePath + "/") }
                            if (openTabs.none { it.id == activeTabId }) activeTabId = openTabs.lastOrNull()?.id
                            treeRevision++
                            trashRevision++
                            if (isStandalone) standaloneRevision++
                            persistSession()
                        }
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onTextChanged = { tabId, updated ->
                    val index = openTabs.indexOfFirst { it.id == tabId }
                    if (index >= 0) openTabs[index] = openTabs[index].copy(content = updated)
                },
                onCursorChanged = { tabId, line, col ->
                    val index = openTabs.indexOfFirst { it.id == tabId }
                    if (index >= 0) {
                        val curr = openTabs[index]
                        if (curr.cursorLine != line || curr.cursorColumn != col) {
                            openTabs[index] = curr.copy(cursorLine = line, cursorColumn = col)
                        }
                    }
                },
                onSaveActive = {
                    val tab = openTabs.firstOrNull { it.id == activeTabId } ?: return@EditorWorkspaceScreen
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    scope.launch {
                        when (val res = app.projectManager.saveFileWithHistory(projectId, dir, tab.relativePath, tab.content)) {
                            is AppResult.Success -> {
                                val index = openTabs.indexOfFirst { it.id == tab.id }
                                if (index >= 0) openTabs[index] = openTabs[index].copy(savedContent = tab.content)
                                persistSession()
                            }
                            is AppResult.Failure -> errorMessage = "Ошибка сохранения: ${res.message}"
                        }
                    }
                },
                onRun = {
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    val activeTab = openTabs.firstOrNull { it.id == activeTabId }
                    scope.launch {
                        if (settings.saveBeforeRun && activeTab != null && activeTab.isDirty) {
                            app.projectManager.saveFileWithHistory(projectId, dir, activeTab.relativePath, activeTab.content)
                            val idx = openTabs.indexOfFirst { it.id == activeTab.id }
                            if (idx >= 0) openTabs[idx] = openTabs[idx].copy(savedContent = activeTab.content)
                        }
                        val targetEntry = when {
                            activeTab != null && (activeTab.language == CodeLanguage.PYTHON || activeTab.language == CodeLanguage.HTML) ->
                                activeTab.relativePath
                            runConfig.entryRelativePath.isNotBlank() -> runConfig.entryRelativePath
                            activeTab != null -> activeTab.relativePath
                            else -> ""
                        }
                        if (targetEntry.isBlank()) {
                            errorMessage = "Нет файла для запуска."
                            return@launch
                        }
                        if (settings.terminalClearBeforeRun) {
                            app.pythonRuntime.clearConsole()
                        }
                        val cfg = runConfig.copy(entryRelativePath = targetEntry)
                        runConfig = cfg
                        when (app.runManager.execute(dir, cfg)) {
                            is RunDispatchResult.StartedPython -> {
                                selectedBottomTab = BottomPanelTab.OUTPUT
                                if (settings.terminalAutoOpenOnRun) {
                                    consoleSheetState = ConsoleSheetState.PARTIAL
                                }
                            }
                            is RunDispatchResult.OpenWebPreview -> {
                                navController.navigate(KotoRoutes.preview(projectId))
                            }
                            is RunDispatchResult.MissingRuntime -> {
                                selectedBottomTab = BottomPanelTab.BUILD
                                consoleSheetState = ConsoleSheetState.PARTIAL
                            }
                        }
                    }
                },
                onStop = { app.pythonRuntime.stop() },
                onRestart = { app.pythonRuntime.restart() },
                onUpdateRunConfig = { updated -> runConfig = updated },
                onSelectBottomTab = { selectedBottomTab = it },
                onSetConsoleSheetState = { consoleSheetState = it },
                onSubmitInput = { line -> app.pythonRuntime.submitInput(line) },
                onClearConsole = { app.pythonRuntime.clearConsole() }
            )
        }

        composable(KotoRoutes.PREVIEW) { backStack ->
            val projectId = backStack.arguments?.getString("projectId").orEmpty()
            val project = projects.firstOrNull { it.id == projectId }
            val dir = project?.let { File(it.locationUri) } ?: File(app.filesDir, "projects")
            WebPreviewScreen(projectDir = dir, onBack = { navController.popBackStack() })
        }
    }
}

@Composable
private fun MyFilesHost(
    initialTab: Int,
    app: KotoStudioApp,
    files: List<FileNode>,
    trashItems: List<TrashItem>,
    onRefreshStandalone: () -> Unit,
    onRefreshTrash: () -> Unit,
    onRestoreProject: (TrashItem) -> Unit,
    onOpenStandaloneFile: (FileNode) -> Unit,
    onBack: () -> Unit
) {
    val scope = rememberCoroutineScope()
    val rootDir = app.standaloneFilesManager.rootDir

    MyFilesScreen(
        initialTab = initialTab,
        files = files,
        trashItems = trashItems,
        onBack = onBack,
        onOpenStandaloneFile = onOpenStandaloneFile,
        onCreateEmptyFile = { name ->
            scope.launch(Dispatchers.IO) {
                val res = app.standaloneFilesManager.createEmptyFile(rootDir, name)
                if (res is AppResult.Success) {
                    val rel = res.value.canonicalFile.relativeTo(rootDir.canonicalFile).path.replace('\\\\', '/')
                    val node = FileNode(
                        id = rel,
                        name = res.value.name,
                        relativePath = rel,
                        isDirectory = false,
                        sizeBytes = 0L,
                        lastModifiedMillis = res.value.lastModified()
                    )
                    onRefreshStandalone()
                    withContext(Dispatchers.Main) { onOpenStandaloneFile(node) }
                }
            }
        },
        onCreateFolder = { name ->
            scope.launch(Dispatchers.IO) {
                ProjectFileOps.createDirectory(rootDir, name)
                onRefreshStandalone()
            }
        },
        onRenameNode = { node, newName ->
            scope.launch(Dispatchers.IO) {
                ProjectFileOps.rename(rootDir, node.relativePath, newName)
                onRefreshStandalone()
            }
        },
        onCopyNode = { node, targetRel ->
            scope.launch(Dispatchers.IO) {
                ProjectFileOps.copy(rootDir, node.relativePath, targetRel)
                onRefreshStandalone()
            }
        },
        onMoveNode = { node, targetDirRel ->
            scope.launch(Dispatchers.IO) {
                ProjectFileOps.move(rootDir, node.relativePath, targetDirRel)
                onRefreshStandalone()
            }
        },
        onDuplicateNode = { node ->
            scope.launch(Dispatchers.IO) {
                app.standaloneFilesManager.duplicate(rootDir, node.relativePath)
                onRefreshStandalone()
            }
        },
        onShareNode = { node ->
            val target = runCatching { FileSafetyUtils.resolveSafeChild(rootDir, node.relativePath) }.getOrNull()
            if (target != null) FileShareHelper.shareTextFile(app, target)
        },
        onDeleteNodes = { nodes ->
            scope.launch(Dispatchers.IO) {
                nodes.forEach { node ->
                    val target = runCatching { FileSafetyUtils.resolveSafeChild(rootDir, node.relativePath) }.getOrNull()
                    if (target != null && target.exists()) {
                        app.trashManager.moveFileOrDirToTrash(target)
                    }
                }
                onRefreshStandalone()
                onRefreshTrash()
            }
        },
        onBulkMoveNodes = { nodes, targetDirRel ->
            scope.launch(Dispatchers.IO) {
                nodes.forEach { node ->
                    ProjectFileOps.move(rootDir, node.relativePath, targetDirRel)
                }
                onRefreshStandalone()
            }
        },
        onRestoreTrashItem = { item ->
            scope.launch(Dispatchers.IO) {
                app.trashManager.restoreItem(item.id)
                if (item.kind == TrashItemKind.PROJECT) {
                    onRestoreProject(item)
                }
                onRefreshStandalone()
                onRefreshTrash()
            }
        },
        onDeleteTrashPermanently = { item ->
            scope.launch(Dispatchers.IO) {
                app.trashManager.deletePermanently(item.id)
                onRefreshTrash()
            }
        },
        onEmptyTrash = {
            scope.launch(Dispatchers.IO) {
                app.trashManager.emptyTrash()
                onRefreshTrash()
            }
        }
    )
}

private fun countProjectFiles(dir: File): Int {
    var count = 0
    dir.listFiles().orEmpty().forEach { file ->
        if (file.name == ".koto-venv" || file.name == ".koto-trash") return@forEach
        if (file.isDirectory) count += countProjectFiles(file)
        else count++
    }
    return count
}

private fun loadTreeRecursive(dir: File, rootDir: File): List<FileNode> {
    val entries = dir.listFiles().orEmpty()
        .filterNot { it.name == ".koto-venv" }
    return entries.map { file ->
        val rel = file.canonicalFile.relativeTo(rootDir.canonicalFile).path.replace('\\\\', '/')
        FileNode(
            id = rel,
            name = file.name,
            relativePath = rel,
            isDirectory = file.isDirectory,
            sizeBytes = if (file.isFile) file.length() else 0L,
            lastModifiedMillis = file.lastModified(),
            children = if (file.isDirectory) loadTreeRecursive(file, rootDir) else emptyList()
        )
    }
}

private fun copyDocumentTreeToLocal(app: KotoStudioApp, doc: DocumentFile, targetDir: File) {
    doc.listFiles().forEach { child ->
        val name = child.name ?: return@forEach
        if (!FileSafetyUtils.isValidFileName(name)) return@forEach
        if (child.isDirectory) {
            val nextDir = File(targetDir, name).apply { mkdirs() }
            copyDocumentTreeToLocal(app, child, nextDir)
        } else {
            val outFile = File(targetDir, name)
            runCatching {
                app.contentResolver.openInputStream(child.uri)?.use { input ->
                    outFile.outputStream().use { output -> input.copyTo(output) }
                }
            }
        }
    }
}
""",
    }
