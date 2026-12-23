package com.koto.studio.ui.screens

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
        val lines = tab.content.split('\n').toMutableList()
        val lineIdx = (tab.cursorLine - 1).coerceIn(0, lines.lastIndex)
        val step = " ".repeat(settings.tabSize.coerceIn(2, 8))
        lines[lineIdx] = if (indent) {
            step + lines[lineIdx]
        } else {
            val existing = lines[lineIdx]
            when {
                existing.startsWith(step) -> existing.removePrefix(step)
                existing.startsWith("\t") -> existing.removePrefix("\t")
                else -> existing.trimStart { it == ' ' }.let { trimmed ->
                    val drop = (existing.length - trimmed.length).coerceAtMost(settings.tabSize)
                    existing.drop(drop)
                }
            }
        }
        onTextChanged(tab.id, lines.joinToString("\n"))
    }

    fun deleteCurrentLine() {
        val tab = activeTab ?: return
        val lines = tab.content.split('\n').toMutableList()
        if (lines.isEmpty()) return
        val idx = (tab.cursorLine - 1).coerceIn(0, lines.lastIndex)
        lines.removeAt(idx)
        onTextChanged(tab.id, lines.joinToString("\n"))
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
