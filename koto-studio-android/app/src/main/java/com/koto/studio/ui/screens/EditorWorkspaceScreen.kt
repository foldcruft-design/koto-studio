package com.koto.studio.ui.screens

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.ArrowDropDown
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.DeleteOutline
import androidx.compose.material.icons.filled.Draw
import androidx.compose.material.icons.filled.ErrorOutline
import androidx.compose.material.icons.filled.Folder
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Inventory2
import androidx.compose.material.icons.filled.Menu
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Preview
import androidx.compose.material.icons.filled.Save
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material.icons.filled.Source
import androidx.compose.material.icons.filled.Stop
import androidx.compose.material.icons.filled.Terminal
import androidx.compose.material.icons.filled.Tune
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
import androidx.compose.material3.RadioButton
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
import androidx.compose.ui.graphics.Color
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
import com.koto.studio.domain.model.RunState
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.editor.CommentToggler
import com.koto.studio.editor.FindReplaceEngine
import com.koto.studio.editor.SoraCodeEditorHost
import com.koto.studio.preview.BinaryFileDetector
import com.koto.studio.preview.PreviewKind
import com.koto.studio.runtime.RunConfigurationV2
import com.koto.studio.runtime.RunTargetMode
import com.koto.studio.ui.components.BottomPanelTab
import com.koto.studio.ui.components.CommandPaletteDialog
import com.koto.studio.ui.components.ConsoleSheetState
import com.koto.studio.ui.components.EditorTabsBar
import com.koto.studio.ui.components.FileTreePanel
import com.koto.studio.ui.components.FindReplaceBar
import com.koto.studio.ui.components.IdeBottomPanel
import com.koto.studio.ui.components.IdeCommand
import com.koto.studio.ui.components.LanguagePickerDialog
import com.koto.studio.ui.glass.GlassButton
import com.koto.studio.ui.glass.GlassDialog
import com.koto.studio.ui.glass.GlassIconButton
import com.koto.studio.ui.glass.GlassStatusBadge
import com.koto.studio.ui.glass.GlassSurface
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
    runConfigs: List<RunConfigurationV2>,
    activeRunConfig: RunConfigurationV2,
    runState: RunState,
    consoleEntries: List<ConsoleEntry>,
    turtleCommandCount: Int,
    pendingPrompt: String?,
    selectedBottomTab: BottomPanelTab,
    consoleSheetState: ConsoleSheetState,
    isExternalSaf: Boolean,
    errorMessage: String?,
    onDismissError: () -> Unit,
    onBack: () -> Unit,
    onOpenSettings: () -> Unit,
    onOpenPackages: () -> Unit,
    onOpenPreview: () -> Unit,
    onOpenTurtle: () -> Unit,
    onOpenGit: () -> Unit,
    onOpenCompanion: () -> Unit,
    onToggleHiddenFiles: () -> Unit,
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
    onSelectRunConfig: (RunConfigurationV2) -> Unit,
    onSaveRunConfig: (RunConfigurationV2) -> Unit,
    onDeleteRunConfig: (String) -> Unit,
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
    var showRunConfigPicker by remember { mutableStateOf(false) }
    var editingRunConfig by remember { mutableStateOf<RunConfigurationV2?>(null) }
    var showCommandPalette by remember { mutableStateOf(false) }
    var showLanguagePicker by remember { mutableStateOf(false) }
    var showTopOverflow by remember { mutableStateOf(false) }

    val isRunning = runState == RunState.STARTING ||
        runState == RunState.RUNNING ||
        runState == RunState.WAITING_FOR_INPUT ||
        runState == RunState.STOPPING

    val dirtyPaths = remember(tabs) {
        tabs.filter { it.isDirty }.map { it.relativePath }.toSet()
    }

    val isActiveBinary = remember(activeTab?.fileName) {
        activeTab != null && BinaryFileDetector.isBinaryExtension(activeTab.fileName)
    }

    val diagnostics = remember(activeTab?.id, activeTab?.content, activeTab?.language, isActiveBinary) {
        val tab = activeTab ?: return@remember emptyList()
        if (isActiveBinary) return@remember emptyList()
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

    val explorerContent: @Composable () -> Unit = {
        FileTreePanel(
            title = projectName,
            nodes = files,
            activeRelativePath = activeTab?.relativePath,
            dirtyRelativePaths = dirtyPaths,
            showHiddenFiles = settings.showHiddenFiles,
            isExternalSaf = isExternalSaf,
            onToggleHiddenFiles = onToggleHiddenFiles,
            onOpenGit = {
                scope.launch { drawerState.close() }
                onOpenGit()
            },
            onFileClick = { node ->
                onOpenFile(node)
                if (!isWideScreen && settings.autoCloseDrawerOnSelect) {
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
            modifier = Modifier.fillMaxHeight()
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
            // Compact Koto Glass editor top control bar
            GlassSurface(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 8.dp, vertical = 6.dp),
                shape = RoundedCornerShape(16.dp),
                elevation = 6.dp
            ) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(44.dp)
                        .padding(horizontal = 6.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(4.dp)
                ) {
                    GlassIconButton(
                        icon = Icons.Default.Menu,
                        contentDescription = "Проводник",
                        onClick = {
                            if (isWideScreen) wideSidebarVisible = !wideSidebarVisible
                            else scope.launch { drawerState.open() }
                        },
                        size = 34.dp,
                        iconSize = 18.dp
                    )

                    Text(
                        text = projectName,
                        fontWeight = FontWeight.SemiBold,
                        fontSize = 14.sp,
                        maxLines = 1,
                        softWrap = false,
                        overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.weight(1f).padding(horizontal = 4.dp)
                    )

                    // Run configuration selector pill
                    Box {
                        Row(
                            modifier = Modifier
                                .clickable { showRunConfigPicker = true }
                                .background(
                                    MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.55f),
                                    RoundedCornerShape(10.dp)
                                )
                                .padding(horizontal = 8.dp, vertical = 5.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Text(
                                text = activeRunConfig.name,
                                fontSize = 11.sp,
                                fontWeight = FontWeight.Medium,
                                maxLines = 1,
                                softWrap = false,
                                overflow = TextOverflow.Ellipsis,
                                modifier = Modifier.width(72.dp)
                            )
                            Icon(Icons.Default.ArrowDropDown, null, modifier = Modifier.size(16.dp))
                        }
                        DropdownMenu(
                            expanded = showRunConfigPicker,
                            onDismissRequest = { showRunConfigPicker = false }
                        ) {
                            runConfigs.forEach { rc ->
                                DropdownMenuItem(
                                    text = {
                                        Text(
                                            text = if (rc.id == activeRunConfig.id) "${rc.name} (активна)" else rc.name,
                                            fontWeight = if (rc.id == activeRunConfig.id) FontWeight.SemiBold else FontWeight.Normal
                                        )
                                    },
                                    onClick = {
                                        showRunConfigPicker = false
                                        onSelectRunConfig(rc)
                                    }
                                )
                            }
                            HorizontalDivider()
                            DropdownMenuItem(
                                text = { Text("Настроить активную") },
                                leadingIcon = { Icon(Icons.Default.Tune, null, modifier = Modifier.size(18.dp)) },
                                onClick = {
                                    showRunConfigPicker = false
                                    editingRunConfig = activeRunConfig
                                }
                            )
                            DropdownMenuItem(
                                text = { Text("Новая конфигурация") },
                                leadingIcon = { Icon(Icons.Default.Add, null, modifier = Modifier.size(18.dp)) },
                                onClick = {
                                    showRunConfigPicker = false
                                    editingRunConfig = RunConfigurationV2(
                                        name = "Конфиг ${runConfigs.size + 1}",
                                        mode = RunTargetMode.ENTRY_FILE,
                                        entryRelativePath = activeTab?.relativePath.orEmpty()
                                    )
                                }
                            )
                        }
                    }

                    // Primary Run / Stop glass icon button
                    GlassIconButton(
                        icon = if (isRunning) Icons.Default.Stop else Icons.Default.PlayArrow,
                        contentDescription = if (isRunning) "Остановить" else "Запустить",
                        onClick = { if (isRunning) onStop() else onRun() },
                        tint = if (isRunning) KotoPalette.StopRed else KotoPalette.RunGreen,
                        active = true,
                        size = 34.dp,
                        iconSize = 20.dp
                    )

                    Box {
                        GlassIconButton(
                            icon = Icons.Default.MoreVert,
                            contentDescription = "Меню редактора",
                            onClick = { showTopOverflow = true },
                            size = 34.dp,
                            iconSize = 18.dp
                        )
                        DropdownMenu(expanded = showTopOverflow, onDismissRequest = { showTopOverflow = false }) {
                            DropdownMenuItem(
                                text = { Text("Сохранить") },
                                leadingIcon = { Icon(Icons.Default.Save, null, modifier = Modifier.size(18.dp)) },
                                onClick = { showTopOverflow = false; onSaveActive() }
                            )
                            DropdownMenuItem(
                                text = { Text("Поиск и замена") },
                                leadingIcon = { Icon(Icons.Default.Search, null, modifier = Modifier.size(18.dp)) },
                                onClick = { showTopOverflow = false; showFindBar = !showFindBar }
                            )
                            DropdownMenuItem(
                                text = { Text("Перейти к строке") },
                                onClick = { showTopOverflow = false; showGoToLineDialog = true }
                            )
                            DropdownMenuItem(
                                text = { Text("Терминал / Вывод") },
                                leadingIcon = { Icon(Icons.Default.Terminal, null, modifier = Modifier.size(18.dp)) },
                                onClick = {
                                    showTopOverflow = false
                                    onSetConsoleSheetState(
                                        if (consoleSheetState == ConsoleSheetState.COLLAPSED) ConsoleSheetState.PARTIAL
                                        else ConsoleSheetState.COLLAPSED
                                    )
                                }
                            )
                            DropdownMenuItem(
                                text = { Text("Предпросмотр") },
                                leadingIcon = { Icon(Icons.Default.Preview, null, modifier = Modifier.size(18.dp)) },
                                onClick = { showTopOverflow = false; onOpenPreview() }
                            )
                            DropdownMenuItem(
                                text = { Text("Turtle Canvas") },
                                leadingIcon = { Icon(Icons.Default.Draw, null, modifier = Modifier.size(18.dp)) },
                                onClick = { showTopOverflow = false; onOpenTurtle() }
                            )
                            DropdownMenuItem(
                                text = { Text("Пакеты Python") },
                                leadingIcon = { Icon(Icons.Default.Inventory2, null, modifier = Modifier.size(18.dp)) },
                                onClick = { showTopOverflow = false; onOpenPackages() }
                            )
                            DropdownMenuItem(
                                text = { Text("Git") },
                                leadingIcon = { Icon(Icons.Default.Source, null, modifier = Modifier.size(18.dp)) },
                                onClick = { showTopOverflow = false; onOpenGit() }
                            )
                            DropdownMenuItem(
                                text = { Text("Companion Bridge") },
                                onClick = { showTopOverflow = false; onOpenCompanion() }
                            )
                            DropdownMenuItem(
                                text = { Text("Язык подсветки") },
                                onClick = { showTopOverflow = false; showLanguagePicker = true }
                            )
                            DropdownMenuItem(
                                text = { Text("Палитра команд") },
                                onClick = { showTopOverflow = false; showCommandPalette = true }
                            )
                            HorizontalDivider()
                            DropdownMenuItem(
                                text = { Text("Настройки") },
                                leadingIcon = { Icon(Icons.Default.Settings, null, modifier = Modifier.size(18.dp)) },
                                onClick = { showTopOverflow = false; onOpenSettings() }
                            )
                            DropdownMenuItem(
                                text = { Text("К проектам") },
                                leadingIcon = { Icon(Icons.Default.Home, null, modifier = Modifier.size(18.dp)) },
                                onClick = { showTopOverflow = false; onBack() }
                            )
                        }
                    }
                }
            }

            if (errorMessage != null) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(MaterialTheme.colorScheme.error.copy(alpha = 0.14f))
                        .padding(horizontal = 12.dp, vertical = 6.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(
                        text = errorMessage,
                        color = MaterialTheme.colorScheme.error,
                        fontSize = 12.sp,
                        maxLines = 2,
                        overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.weight(1f)
                    )
                    IconButton(onClick = onDismissError, modifier = Modifier.size(28.dp)) {
                        Icon(Icons.Default.Close, contentDescription = "Скрыть", modifier = Modifier.size(16.dp))
                    }
                }
            }

            // Compact scrollable open tabs bar (hidden on IME? keep minimal if tabs exist)
            if (tabs.isNotEmpty()) {
                EditorTabsBar(
                    tabs = tabs,
                    activeTabId = activeTabId,
                    onSelect = onSelectTab,
                    onClose = onCloseTab
                )
            }

            AnimatedVisibility(visible = showFindBar && activeTab != null && !isActiveBinary) {
                FindReplaceBar(
                    query = findQuery,
                    replacement = replaceText,
                    matchCount = matchCount,
                    onQueryChange = { findQuery = it },
                    onReplacementChange = { replaceText = it },
                    onReplaceAll = {
                        val tab = activeTab ?: return@FindReplaceBar
                        val updated = FindReplaceEngine.replaceAll(
                            tab.content,
                            FindOptions(query = findQuery, replacement = replaceText)
                        ).first
                        onTextChanged(tab.id, updated)
                    },
                    onDismiss = { showFindBar = false }
                )
            }

            // Calm, high-contrast code editor viewport (no glass overlays, NO extra keyboard bar!)
            Row(modifier = Modifier.weight(1f).fillMaxWidth()) {
                if (isWideScreen && wideSidebarVisible) {
                    Box(modifier = Modifier.width(260.dp).fillMaxHeight()) {
                        explorerContent()
                    }
                    VerticalDivider(thickness = 1.dp, color = MaterialTheme.colorScheme.outline)
                }

                Box(modifier = Modifier.weight(1f).fillMaxHeight()) {
                    when {
                        activeTab == null -> {
                            Column(
                                modifier = Modifier
                                    .fillMaxSize()
                                    .padding(24.dp),
                                verticalArrangement = Arrangement.Center,
                                horizontalAlignment = Alignment.CenterHorizontally
                            ) {
                                Icon(
                                    Icons.Default.Folder,
                                    contentDescription = null,
                                    tint = MaterialTheme.colorScheme.onSurfaceVariant,
                                    modifier = Modifier.size(40.dp)
                                )
                                Spacer(Modifier.height(10.dp))
                                Text(
                                    text = "Откройте или создайте файл",
                                    style = MaterialTheme.typography.titleMedium,
                                    fontWeight = FontWeight.SemiBold
                                )
                                Spacer(Modifier.height(6.dp))
                                Text(
                                    text = "Проект готов к работе с любыми языками. Нажмите кнопку меню слева, чтобы открыть проводник.",
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                Spacer(Modifier.height(14.dp))
                                GlassButton(
                                    onClick = {
                                        if (isWideScreen) wideSidebarVisible = true
                                        else scope.launch { drawerState.open() }
                                    },
                                    accent = true
                                ) {
                                    Text("Открыть проводник")
                                }
                            }
                        }
                        isActiveBinary -> {
                            val previewKind = BinaryFileDetector.previewKindForFileName(activeTab.fileName)
                            Column(
                                modifier = Modifier
                                    .fillMaxSize()
                                    .padding(24.dp),
                                verticalArrangement = Arrangement.Center,
                                horizontalAlignment = Alignment.CenterHorizontally
                            ) {
                                GlassStatusBadge("Бинарный файл", KotoPalette.WarningAmber)
                                Spacer(Modifier.height(10.dp))
                                Text(
                                    text = activeTab.fileName,
                                    style = MaterialTheme.typography.titleLarge,
                                    fontWeight = FontWeight.SemiBold
                                )
                                Spacer(Modifier.height(6.dp))
                                Text(
                                    text = "Бинарные файлы не отображаются как текст, чтобы избежать искажений.",
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                if (previewKind == PreviewKind.IMAGE || previewKind == PreviewKind.SVG) {
                                    Spacer(Modifier.height(14.dp))
                                    GlassButton(onClick = onOpenPreview, accent = true) {
                                        Icon(Icons.Default.Preview, null)
                                        Text("Открыть в предпросмотре")
                                    }
                                }
                            }
                        }
                        else -> {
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
                }
            }

            // Secondary footer hidden while IME is open to maximize coding viewport
            if (!isImeVisible) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(30.dp)
                        .background(MaterialTheme.colorScheme.surface)
                        .padding(horizontal = 10.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    if (activeTab != null) {
                        Text(
                            text = "${activeTab.language.displayName} • ${activeTab.cursorLine}:${activeTab.cursorColumn}",
                            fontFamily = FontFamily.Monospace,
                            fontSize = 11.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            maxLines = 1
                        )
                    }
                    if (errorCount > 0) {
                        Row(
                            modifier = Modifier.clickable {
                                onSelectBottomTab(BottomPanelTab.PROBLEMS)
                                onSetConsoleSheetState(ConsoleSheetState.PARTIAL)
                            },
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(3.dp)
                        ) {
                            Icon(Icons.Default.ErrorOutline, null, tint = KotoPalette.StopRed, modifier = Modifier.size(13.dp))
                            Text("$errorCount", fontSize = 11.sp, color = KotoPalette.StopRed)
                        }
                    }
                    Spacer(Modifier.weight(1f))
                    if (turtleCommandCount > 0) {
                        Text(
                            text = "Canvas ($turtleCommandCount)",
                            fontSize = 11.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.clickable { onOpenTurtle() }
                        )
                    }
                    Text(
                        text = "Вывод",
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Medium,
                        color = if (consoleSheetState != ConsoleSheetState.COLLAPSED) MaterialTheme.colorScheme.primary
                        else MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.clickable {
                            onSetConsoleSheetState(
                                if (consoleSheetState == ConsoleSheetState.COLLAPSED) ConsoleSheetState.PARTIAL
                                else ConsoleSheetState.COLLAPSED
                            )
                        }
                    )
                }
            }

            // Bottom output/terminal sheet — hidden by default until Run or opened manually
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
                onInputFocusChanged = { consoleInputFocused = it },
                onSubmitInput = onSubmitInput,
                onStopRun = onStop,
                onRestartRun = onRestart,
                onClearConsole = onClearConsole,
                onDiagnosticClick = { item -> jumpToLine(item.line, item.column) }
            )
        }
    }

    if (isWideScreen) {
        workspaceBody()
    } else {
        ModalNavigationDrawer(
            drawerState = drawerState,
            gesturesEnabled = drawerState.isOpen,
            drawerContent = {
                ModalDrawerSheet(
                    modifier = Modifier.width(300.dp),
                    drawerContainerColor = MaterialTheme.colorScheme.surface
                ) {
                    explorerContent()
                }
            },
            content = workspaceBody
        )
    }

    if (showGoToLineDialog) {
        var lineStr by remember { mutableStateOf(activeTab?.cursorLine?.toString() ?: "1") }
        GlassDialog(
            title = "Перейти к строке",
            onDismiss = { showGoToLineDialog = false },
            content = {
                OutlinedTextField(
                    value = lineStr,
                    onValueChange = { lineStr = it.filter { ch -> ch.isDigit() } },
                    singleLine = true,
                    label = { Text("Номер строки") },
                    modifier = Modifier.fillMaxWidth()
                )
            },
            actions = {
                TextButton(onClick = { showGoToLineDialog = false }) { Text("Отмена") }
                GlassButton(
                    accent = true,
                    onClick = {
                        showGoToLineDialog = false
                        lineStr.toIntOrNull()?.let { jumpToLine(it) }
                    }
                ) { Text("Перейти") }
            }
        )
    }

    editingRunConfig?.let { initial ->
        RunConfigEditorDialog(
            initial = initial,
            canDelete = runConfigs.size > 1 && runConfigs.any { it.id == initial.id },
            onSave = { updated ->
                editingRunConfig = null
                onSaveRunConfig(updated)
            },
            onDelete = { id ->
                editingRunConfig = null
                onDeleteRunConfig(id)
            },
            onDismiss = { editingRunConfig = null }
        )
    }

    if (showCommandPalette) {
        val commands = listOf(
            IdeCommand("run", "Запустить проект", activeRunConfig.name, onRun),
            IdeCommand("save", "Сохранить активный файл", "Записать на диск", onSaveActive),
            IdeCommand("find", "Поиск и замена", "Найти текст в файле") { showFindBar = true },
            IdeCommand("goto", "Перейти к строке", "Быстрый переход по номеру") { showGoToLineDialog = true },
            IdeCommand("comment", "Закомментировать строку", "Переключить комментарий") {
                activeTab?.let { tab ->
                    val next = CommentToggler.toggleLines(tab.content, tab.cursorLine, tab.cursorLine, tab.language)
                    onTextChanged(tab.id, next)
                }
            },
            IdeCommand("preview", "Открыть предпросмотр", "HTML, Markdown, изображения, SVG", onOpenPreview),
            IdeCommand("turtle", "Открыть Turtle Canvas", "Графика turtle на Android", onOpenTurtle),
            IdeCommand("packages", "Пакеты Python", "Управление зависимостями PyPI", onOpenPackages),
            IdeCommand("git", "Git", "Статус, ветки, коммиты", onOpenGit),
            IdeCommand("settings", "Настройки", "Оформление, стекло, редактор", onOpenSettings)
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
}

@Composable
private fun RunConfigEditorDialog(
    initial: RunConfigurationV2,
    canDelete: Boolean,
    onSave: (RunConfigurationV2) -> Unit,
    onDelete: (String) -> Unit,
    onDismiss: () -> Unit
) {
    var name by remember(initial.id) { mutableStateOf(initial.name) }
    var mode by remember(initial.id) { mutableStateOf(initial.mode) }
    var entry by remember(initial.id) { mutableStateOf(initial.entryRelativePath) }
    var args by remember(initial.id) { mutableStateOf(initial.arguments) }
    var cwd by remember(initial.id) { mutableStateOf(initial.workingDirectoryRelative) }
    var envText by remember(initial.id) {
        mutableStateOf(initial.envVars.entries.joinToString("\n") { "${it.key}=${it.value}" })
    }

    GlassDialog(
        title = "Конфигурация запуска",
        onDismiss = onDismiss,
        content = {
            LazyColumn(
                modifier = Modifier.heightIn(max = 360.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                item {
                    OutlinedTextField(
                        value = name,
                        onValueChange = { name = it },
                        singleLine = true,
                        label = { Text("Название") },
                        modifier = Modifier.fillMaxWidth()
                    )
                }
                item {
                    RunTargetMode.entries.forEach { m ->
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable { mode = m },
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            RadioButton(selected = mode == m, onClick = { mode = m })
                            Text(m.displayName, fontSize = 13.sp)
                        }
                    }
                }
                if (mode == RunTargetMode.ENTRY_FILE) {
                    item {
                        OutlinedTextField(
                            value = entry,
                            onValueChange = { entry = it },
                            singleLine = true,
                            label = { Text("Файл входа (напр. main.py или index.html)") },
                            modifier = Modifier.fillMaxWidth()
                        )
                    }
                }
                item {
                    OutlinedTextField(
                        value = args,
                        onValueChange = { args = it },
                        singleLine = true,
                        label = { Text("Аргументы CLI") },
                        modifier = Modifier.fillMaxWidth()
                    )
                }
                item {
                    OutlinedTextField(
                        value = cwd,
                        onValueChange = { cwd = it },
                        singleLine = true,
                        label = { Text("Рабочая папка (пусто = корень)") },
                        modifier = Modifier.fillMaxWidth()
                    )
                }
                item {
                    OutlinedTextField(
                        value = envText,
                        onValueChange = { envText = it },
                        minLines = 2,
                        maxLines = 4,
                        label = { Text("Переменные окружения (KEY=VALUE)") },
                        modifier = Modifier.fillMaxWidth()
                    )
                }
            }
        },
        actions = {
            if (canDelete) {
                IconButton(onClick = { onDelete(initial.id) }) {
                    Icon(Icons.Default.DeleteOutline, "Удалить конфигурацию", tint = MaterialTheme.colorScheme.error)
                }
            }
            Spacer(Modifier.weight(1f))
            TextButton(onClick = onDismiss) { Text("Отмена") }
            GlassButton(
                enabled = name.isNotBlank(),
                accent = true,
                onClick = {
                    val parsedEnv = linkedMapOf<String, String>()
                    envText.lineSequence().forEach { line ->
                        val eq = line.indexOf('=')
                        if (eq > 0) {
                            val k = line.substring(0, eq).trim()
                            val v = line.substring(eq + 1).trim()
                            if (k.isNotEmpty()) parsedEnv[k] = v
                        }
                    }
                    onSave(
                        initial.copy(
                            name = name.trim(),
                            mode = mode,
                            entryRelativePath = entry.trim(),
                            arguments = args.trim(),
                            workingDirectoryRelative = cwd.trim(),
                            envVars = parsedEnv
                        )
                    )
                }
            ) { Text("Сохранить") }
        }
    )
}
