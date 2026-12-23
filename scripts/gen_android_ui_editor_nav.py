"""Koto Studio 2.0 EditorWorkspaceScreen (no extra keyboard bar, multi run configs, glass top bar, binary guard), KotoRoutes, and KotoNavHost."""

from typing import Dict


def get_ui_editor_and_nav_files() -> Dict[str, str]:
    base = "app/src/main/java/com/koto/studio"
    return {
        f"{base}/ui/screens/EditorWorkspaceScreen.kt": """package com.koto.studio.ui.screens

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
        mutableStateOf(initial.envVars.entries.joinToString("\\n") { "${it.key}=${it.value}" })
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
""",
        f"{base}/navigation/KotoRoutes.kt": """package com.koto.studio.navigation

object KotoRoutes {
    const val HOME = "home"
    const val TOOLS = "tools"
    const val RUNTIMES = "runtimes"
    const val MY_FILES = "my_files"
    const val TRASH = "trash"
    const val EDITOR = "editor"
    const val PREVIEW = "preview"
    const val TURTLE = "turtle"
    const val GIT = "git"
    const val COMPANION = "companion"
    const val PACKAGES = "packages"
    const val SETTINGS = "settings"
}
""",
        f"{base}/navigation/KotoNavHost.kt": """package com.koto.studio.navigation

import android.net.Uri
import android.provider.DocumentsContract
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.koto.studio.KotoStudioApp
import com.koto.studio.core.AppResult
import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.EditorTab
import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.ProjectRecord
import com.koto.studio.domain.model.ProjectSessionState
import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.domain.model.TrashItem
import com.koto.studio.editor.LanguageDetector
import com.koto.studio.filesystem.AutoSaveGuard
import com.koto.studio.filesystem.FileShareHelper
import com.koto.studio.filesystem.ProjectFileOps
import com.koto.studio.filesystem.SafFileTreeManager
import com.koto.studio.preview.BinaryFileDetector
import com.koto.studio.projects.SafeZipManager
import com.koto.studio.runtime.LanguageProviderRegistry
import com.koto.studio.runtime.RunConfigurationV2
import com.koto.studio.runtime.RunDispatchResult
import com.koto.studio.ui.components.BottomPanelTab
import com.koto.studio.ui.components.ConsoleSheetState
import com.koto.studio.ui.components.CreateProjectDialog
import com.koto.studio.ui.glass.GlassButton
import com.koto.studio.ui.glass.GlassDialog
import com.koto.studio.ui.screens.CompanionScreen
import com.koto.studio.ui.screens.EditorWorkspaceScreen
import com.koto.studio.ui.screens.GitScreen
import com.koto.studio.ui.screens.HomeScreen
import com.koto.studio.ui.screens.MyFilesScreen
import com.koto.studio.ui.screens.PackagesScreen
import com.koto.studio.ui.screens.PreviewScreen
import com.koto.studio.ui.screens.RuntimesScreen
import com.koto.studio.ui.screens.SettingsScreen
import com.koto.studio.ui.screens.ToolsHubScreen
import com.koto.studio.ui.screens.TurtleCanvasScreen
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
    val context = LocalContext.current
    val safManager = remember { SafFileTreeManager(context) }

    val projects by app.projectRepository.observeProjects().collectAsState(initial = emptyList())
    val runState by app.pythonRuntime.state.collectAsState()
    val consoleEntries by app.pythonRuntime.console.collectAsState()
    val turtleCommands by app.pythonRuntime.turtleCommands.collectAsState()
    val pendingPrompt by app.pythonRuntime.pendingPrompt.collectAsState()

    var activeProject by remember { mutableStateOf<ProjectRecord?>(null) }
    var isStandaloneMode by remember { mutableStateOf(false) }
    var activeProjectDir by remember { mutableStateOf<File?>(null) }
    var projectFiles by remember { mutableStateOf<List<FileNode>>(emptyList()) }
    var standaloneFiles by remember { mutableStateOf<List<FileNode>>(emptyList()) }
    var trashItems by remember { mutableStateOf<List<TrashItem>>(emptyList()) }

    val tabs = remember { mutableStateListOf<EditorTab>() }
    var activeTabId by remember { mutableStateOf<String?>(null) }
    var selectedBottomTab by remember { mutableStateOf(BottomPanelTab.OUTPUT) }
    var consoleSheetState by remember { mutableStateOf(ConsoleSheetState.COLLAPSED) }
    var runConfigs by remember { mutableStateOf<List<RunConfigurationV2>>(emptyList()) }
    var activeRunConfig by remember {
        mutableStateOf(
            RunConfigurationV2(id = "default-current-file", name = "Текущий файл")
        )
    }

    var previewEntryPath by remember { mutableStateOf("index.html") }
    var showCreateProject by remember { mutableStateOf(false) }
    var showCloneGitDialog by remember { mutableStateOf(false) }
    var workspaceError by remember { mutableStateOf<String?>(null) }
    var isCloningGit by remember { mutableStateOf(false) }

    // Dynamically detect languages per project from real files on disk (polyglot model)
    val projectLanguagesMap = remember(projects) {
        projects.associate { p ->
            val dir = File(p.locationUri)
            val names = if (dir.exists() && dir.isDirectory && !p.locationUri.startsWith("content://")) {
                runCatching {
                    dir.walkTopDown()
                        .onEnter { d -> d == dir || d.name !in setOf(".git", ".koto-venv", ".koto-trash", ".koto-config") }
                        .filter { it.isFile }
                        .take(120)
                        .map { it.name }
                        .toList()
                }.getOrDefault(emptyList())
            } else emptyList()
            val detected = LanguageProviderRegistry.detectPrimaryLanguages(names, maxCount = 4)
            p.id to detected.map { it.displayName }
        }
    }

    fun readDirRecursive(dir: File, root: File = dir): List<FileNode> {
        if (!dir.exists() || !dir.isDirectory) return emptyList()
        return dir.listFiles().orEmpty()
            .filter { it.name != ".koto-venv" && it.name != ".koto-trash" && it.name != ".koto-config" }
            .map { file ->
                val rel = file.canonicalFile.relativeTo(root.canonicalFile).path.replace('\\\\', '/')
                FileNode(
                    id = rel,
                    name = file.name,
                    relativePath = rel,
                    isDirectory = file.isDirectory,
                    sizeBytes = if (file.isFile) file.length() else 0L,
                    lastModifiedMillis = file.lastModified(),
                    children = if (file.isDirectory) readDirRecursive(file, root) else emptyList()
                )
            }
    }

    fun refreshStandaloneAndTrash() {
        standaloneFiles = app.standaloneFilesManager.listRecursive()
        trashItems = app.trashManager.listItems()
    }

    fun refreshTree() {
        val dir = activeProjectDir ?: return
        projectFiles = readDirRecursive(dir)
        refreshStandaloneAndTrash()
    }

    fun persistSession() {
        if (isStandaloneMode) return
        val proj = activeProject ?: return
        val cursors = tabs.associate { it.relativePath to "${it.cursorLine}:${it.cursorColumn}" }
        val activeRel = tabs.firstOrNull { it.id == activeTabId }?.relativePath
        app.sessionStore.save(
            proj.id,
            ProjectSessionState(
                openRelativePaths = tabs.map { it.relativePath },
                activeRelativePath = activeRel,
                cursorByPath = cursors
            )
        )
        if (!activeRel.isNullOrBlank()) {
            scope.launch {
                app.settingsRepository.update {
                    it.copy(lastOpenedProjectId = proj.id, lastOpenedFilePath = activeRel)
                }
            }
        }
    }

    fun refreshRunConfigs(dir: File) {
        val loaded = app.runConfigStore.ensureDefaultConfigs(dir)
        runConfigs = loaded
        if (loaded.none { it.id == activeRunConfig.id }) {
            activeRunConfig = loaded.first()
        }
    }

    fun openFileNode(node: FileNode) {
        if (node.isDirectory) return
        val dir = activeProjectDir ?: return
        val existing = tabs.firstOrNull { it.relativePath == node.relativePath }
        if (existing != null) {
            activeTabId = existing.id
            persistSession()
            return
        }
        val file = runCatching { FileSafetyUtils.resolveSafeChild(dir, node.relativePath) }.getOrNull() ?: return
        val isBinary = BinaryFileDetector.isBinaryExtension(file.name) || BinaryFileDetector.isBinaryFile(file)
        val content = if (isBinary) "" else runCatching { file.readText(Charsets.UTF_8) }.getOrDefault("")
        val tab = EditorTab(
            id = "${activeProject?.id ?: "standalone"}::${node.relativePath}",
            projectId = activeProject?.id ?: "standalone",
            relativePath = node.relativePath,
            fileName = node.name,
            language = LanguageDetector.detectFromFileName(node.name),
            content = content,
            savedContent = content,
            lastDiskModifiedMillis = file.lastModified()
        )
        tabs.add(tab)
        activeTabId = tab.id
        persistSession()
    }

    fun saveTab(tab: EditorTab, silent: Boolean = false) {
        val dir = activeProjectDir ?: return
        if (BinaryFileDetector.isBinaryExtension(tab.fileName)) return
        val targetFile = runCatching { FileSafetyUtils.resolveSafeChild(dir, tab.relativePath) }.getOrNull() ?: return
        if (AutoSaveGuard.isBlocked(targetFile.absolutePath)) return
        if (silent && tab.content == tab.savedContent) return
        val idx = tabs.indexOfFirst { it.id == tab.id }
        if (idx < 0) return
        scope.launch {
            val res = app.projectManager.saveFileWithHistory(
                projectId = tab.projectId,
                projectDir = dir,
                relativePath = tab.relativePath,
                content = tab.content,
                note = if (silent) "Автосохранение" else "Сохранено"
            )
            if (res is AppResult.Success) {
                val updated = tabs.getOrNull(idx)
                if (updated != null && updated.id == tab.id) {
                    tabs[idx] = updated.copy(savedContent = updated.content)
                }
            } else if (res is AppResult.Failure && !silent) {
                workspaceError = res.message
            }
        }
    }

    fun openProject(record: ProjectRecord, targetFilePath: String? = null) {
        if (record.locationUri.startsWith("content://")) {
            workspaceError = "Внешние SAF-папки доступны в ограниченном режиме. Импортируйте ZIP для полной поддержки запуска и Git."
            return
        }
        val dir = File(record.locationUri)
        if (!dir.exists()) {
            workspaceError = "Папка проекта не найдена"
            return
        }
        isStandaloneMode = false
        activeProject = record
        activeProjectDir = dir
        tabs.clear()
        activeTabId = null
        consoleSheetState = ConsoleSheetState.COLLAPSED
        val tree = readDirRecursive(dir)
        projectFiles = tree
        refreshRunConfigs(dir)

        val session = if (settings.restoreTabsOnLaunch) app.sessionStore.load(record.id) else ProjectSessionState()
        val toOpen = if (!targetFilePath.isNullOrBlank()) {
            listOf(targetFilePath) + session.openRelativePaths.filterNot { it == targetFilePath }
        } else {
            session.openRelativePaths
        }
        toOpen.take(8).forEach { rel ->
            val file = runCatching { FileSafetyUtils.resolveSafeChild(dir, rel) }.getOrNull()
            if (file != null && file.exists() && file.isFile) {
                val isBin = BinaryFileDetector.isBinaryExtension(file.name) || BinaryFileDetector.isBinaryFile(file)
                val text = if (isBin) "" else runCatching { file.readText(Charsets.UTF_8) }.getOrDefault("")
                tabs.add(
                    EditorTab(
                        id = "${record.id}::$rel",
                        projectId = record.id,
                        relativePath = rel,
                        fileName = file.name,
                        language = LanguageDetector.detectFromFileName(file.name),
                        content = text,
                        savedContent = text,
                        lastDiskModifiedMillis = file.lastModified()
                    )
                )
            }
        }
        val preferred = targetFilePath ?: session.activeRelativePath
        activeTabId = tabs.firstOrNull { it.relativePath == preferred }?.id ?: tabs.firstOrNull()?.id
        scope.launch {
            app.settingsRepository.update {
                it.copy(
                    lastOpenedProjectId = record.id,
                    lastOpenedFilePath = tabs.firstOrNull { t -> t.id == activeTabId }?.relativePath.orEmpty()
                )
            }
        }
        navController.navigate(KotoRoutes.EDITOR) {
            launchSingleTop = true
        }
    }

    fun navigateBottomTab(tabId: String) {
        when (tabId) {
            "projects" -> navController.navigate(KotoRoutes.HOME) {
                popUpTo(KotoRoutes.HOME) { inclusive = true }
            }
            "workspace" -> {
                if (activeProject != null && activeProjectDir != null) {
                    navController.navigate(KotoRoutes.EDITOR) { launchSingleTop = true }
                } else {
                    val last = projects.firstOrNull { it.id == settings.lastOpenedProjectId } ?: projects.firstOrNull()
                    if (last != null) openProject(last, settings.lastOpenedFilePath.ifBlank { null })
                    else showCreateProject = true
                }
            }
            "tools" -> navController.navigate(KotoRoutes.TOOLS) { launchSingleTop = true }
            "settings" -> navController.navigate(KotoRoutes.SETTINGS) { launchSingleTop = true }
        }
    }

    // Periodic safe auto-save
    LaunchedEffect(settings.autoSave, settings.autoSaveIntervalSec) {
        if (!settings.autoSave) return@LaunchedEffect
        while (true) {
            delay((settings.autoSaveIntervalSec.coerceIn(2, 60) * 1000L))
            tabs.filter { it.isDirty }.forEach { saveTab(it, silent = true) }
        }
    }

    LaunchedEffect(Unit) {
        refreshStandaloneAndTrash()
    }

    val openFolderLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.OpenDocumentTree()
    ) { uri: Uri? ->
        if (uri != null) {
            safManager.persistTreePermission(uri)
            val docId = DocumentsContract.getTreeDocumentId(uri)
            val folderName = docId.substringAfterLast('/').substringAfterLast(':').ifBlank { "ExternalFolder" }
            scope.launch {
                val record = ProjectRecord(
                    id = UUID.randomUUID().toString(),
                    name = folderName,
                    language = "Polyglot",
                    locationUri = uri.toString(),
                    modifiedAtMillis = System.currentTimeMillis(),
                    templateType = ProjectTemplateType.EMPTY
                )
                app.projectRepository.upsert(record)
            }
        }
    }

    val importZipLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.OpenDocument()
    ) { uri: Uri? ->
        if (uri != null) {
            scope.launch {
                val res = withContext(Dispatchers.IO) {
                    runCatching {
                        val id = UUID.randomUUID().toString()
                        val target = File(app.projectManager.getProjectsRootDir(), id)
                        context.contentResolver.openInputStream(uri)?.use { stream ->
                            SafeZipManager.extractSafely(stream, target)
                        } ?: error("Не удалось открыть архив")
                        val record = ProjectRecord(
                            id = id,
                            name = "Imported-${id.take(6)}",
                            language = "Polyglot",
                            locationUri = target.absolutePath,
                            modifiedAtMillis = System.currentTimeMillis(),
                            templateType = ProjectTemplateType.EMPTY
                        )
                        app.projectRepository.upsert(record)
                        record
                    }
                }
                res.onSuccess { openProject(it) }
                    .onFailure { workspaceError = it.message ?: "Ошибка импорта ZIP" }
            }
        }
    }

    NavHost(navController = navController, startDestination = KotoRoutes.HOME) {
        composable(KotoRoutes.HOME) {
            val lastProj = projects.firstOrNull { it.id == settings.lastOpenedProjectId }
            HomeScreen(
                projects = projects,
                projectLanguagesMap = projectLanguagesMap,
                lastOpenedProject = lastProj,
                lastOpenedFilePath = settings.lastOpenedFilePath,
                onCreateProject = { showCreateProject = true },
                onOpenFolder = { openFolderLauncher.launch(null) },
                onImportZip = { importZipLauncher.launch(arrayOf("application/zip", "application/octet-stream")) },
                onCloneGit = { showCloneGitDialog = true },
                onContinueLastFile = {
                    if (lastProj != null) openProject(lastProj, settings.lastOpenedFilePath.ifBlank { null })
                },
                onOpenProject = { openProject(it) },
                onRenameProject = { p, newName ->
                    scope.launch { app.projectRepository.rename(p.id, newName) }
                },
                onToggleFavorite = { p ->
                    scope.launch { app.projectRepository.toggleFavorite(p.id, !p.isFavorite) }
                },
                onRemoveProject = { p ->
                    scope.launch { app.projectRepository.removeFromRecents(p.id) }
                },
                onNavigateTab = { navigateBottomTab(it) }
            )
        }

        composable(KotoRoutes.TOOLS) {
            ToolsHubScreen(
                activeProjectName = activeProject?.name,
                turtleCount = turtleCommands.size,
                onNavigateTab = { navigateBottomTab(it) },
                onOpenMyFiles = {
                    refreshStandaloneAndTrash()
                    navController.navigate(KotoRoutes.MY_FILES) { launchSingleTop = true }
                },
                onOpenTrash = {
                    refreshStandaloneAndTrash()
                    navController.navigate(KotoRoutes.TRASH) { launchSingleTop = true }
                },
                onOpenRuntimes = { navController.navigate(KotoRoutes.RUNTIMES) { launchSingleTop = true } },
                onOpenPackages = {
                    if (activeProjectDir != null) navController.navigate(KotoRoutes.PACKAGES) { launchSingleTop = true }
                    else workspaceError = "Откройте проект для управления пакетами Python"
                },
                onOpenGit = {
                    if (activeProjectDir != null) navController.navigate(KotoRoutes.GIT) { launchSingleTop = true }
                    else workspaceError = "Откройте проект для работы с Git"
                },
                onOpenPreview = {
                    if (activeProjectDir != null) navController.navigate(KotoRoutes.PREVIEW) { launchSingleTop = true }
                    else workspaceError = "Откройте проект для предпросмотра"
                },
                onOpenTurtle = { navController.navigate(KotoRoutes.TURTLE) { launchSingleTop = true } },
                onOpenCompanion = {
                    if (activeProjectDir != null) navController.navigate(KotoRoutes.COMPANION) { launchSingleTop = true }
                    else workspaceError = "Откройте проект для Koto Companion Bridge"
                }
            )
        }

        composable(KotoRoutes.RUNTIMES) {
            RuntimesScreen(
                onCheckPythonVersion = { app.pythonRuntime.getRuntimeVersionInfo() },
                onBack = { navController.popBackStack() }
            )
        }

        composable(KotoRoutes.MY_FILES) {
            LaunchedEffect(Unit) { refreshStandaloneAndTrash() }
            MyFilesScreen(
                initialTab = 0,
                files = standaloneFiles,
                trashItems = trashItems,
                onBack = { navController.popBackStack() },
                onOpenStandaloneFile = { node ->
                    isStandaloneMode = true
                    activeProject = ProjectRecord("standalone", "Мои файлы", "Polyglot", app.standaloneFilesManager.rootDir.absolutePath, System.currentTimeMillis())
                    activeProjectDir = app.standaloneFilesManager.rootDir
                    projectFiles = standaloneFiles
                    openFileNode(node)
                    navController.navigate(KotoRoutes.EDITOR) { launchSingleTop = true }
                },
                onCreateEmptyFile = { name ->
                    app.standaloneFilesManager.createEmptyFile(relativePath = name)
                    refreshStandaloneAndTrash()
                },
                onCreateFolder = { name ->
                    ProjectFileOps.createDirectory(app.standaloneFilesManager.rootDir, name)
                    refreshStandaloneAndTrash()
                },
                onRenameNode = { node, newName ->
                    ProjectFileOps.rename(app.standaloneFilesManager.rootDir, node.relativePath, newName)
                    refreshStandaloneAndTrash()
                },
                onCopyNode = { node, dst ->
                    ProjectFileOps.copy(app.standaloneFilesManager.rootDir, node.relativePath, dst)
                    refreshStandaloneAndTrash()
                },
                onMoveNode = { node, dstDir ->
                    ProjectFileOps.move(app.standaloneFilesManager.rootDir, node.relativePath, dstDir)
                    refreshStandaloneAndTrash()
                },
                onDuplicateNode = { node ->
                    app.standaloneFilesManager.duplicate(app.standaloneFilesManager.rootDir, node.relativePath)
                    refreshStandaloneAndTrash()
                },
                onShareNode = { node ->
                    val file = runCatching { FileSafetyUtils.resolveSafeChild(app.standaloneFilesManager.rootDir, node.relativePath) }.getOrNull()
                    if (file != null) FileShareHelper.shareTextFile(context, file)
                },
                onDeleteNodes = { list ->
                    list.forEach { n ->
                        val file = runCatching { FileSafetyUtils.resolveSafeChild(app.standaloneFilesManager.rootDir, n.relativePath) }.getOrNull()
                        if (file != null && file.exists()) app.trashManager.moveFileOrDirToTrash(file)
                    }
                    refreshStandaloneAndTrash()
                },
                onBulkMoveNodes = { list, dstDir ->
                    list.forEach { n -> ProjectFileOps.move(app.standaloneFilesManager.rootDir, n.relativePath, dstDir) }
                    refreshStandaloneAndTrash()
                },
                onRestoreTrashItem = { item ->
                    app.trashManager.restoreItem(item.id)
                    refreshStandaloneAndTrash()
                },
                onDeleteTrashPermanently = { item ->
                    app.trashManager.deletePermanently(item.id)
                    refreshStandaloneAndTrash()
                },
                onEmptyTrash = {
                    app.trashManager.emptyTrash()
                    refreshStandaloneAndTrash()
                }
            )
        }

        composable(KotoRoutes.TRASH) {
            LaunchedEffect(Unit) { refreshStandaloneAndTrash() }
            MyFilesScreen(
                initialTab = 1,
                files = standaloneFiles,
                trashItems = trashItems,
                onBack = { navController.popBackStack() },
                onOpenStandaloneFile = {},
                onCreateEmptyFile = {},
                onCreateFolder = {},
                onRenameNode = { _, _ -> },
                onCopyNode = { _, _ -> },
                onMoveNode = { _, _ -> },
                onDuplicateNode = {},
                onShareNode = {},
                onDeleteNodes = {},
                onBulkMoveNodes = { _, _ -> },
                onRestoreTrashItem = { item ->
                    app.trashManager.restoreItem(item.id)
                    refreshStandaloneAndTrash()
                },
                onDeleteTrashPermanently = { item ->
                    app.trashManager.deletePermanently(item.id)
                    refreshStandaloneAndTrash()
                },
                onEmptyTrash = {
                    app.trashManager.emptyTrash()
                    refreshStandaloneAndTrash()
                }
            )
        }

        composable(KotoRoutes.EDITOR) {
            val proj = activeProject
            val dir = activeProjectDir
            if (proj == null || dir == null) {
                LaunchedEffect(Unit) { navController.popBackStack(KotoRoutes.HOME, false) }
            } else {
                EditorWorkspaceScreen(
                    projectName = proj.name,
                    files = projectFiles,
                    tabs = tabs,
                    activeTabId = activeTabId,
                    settings = settings,
                    runConfigs = runConfigs,
                    activeRunConfig = activeRunConfig,
                    runState = runState,
                    consoleEntries = consoleEntries,
                    turtleCommandCount = turtleCommands.size,
                    pendingPrompt = pendingPrompt,
                    selectedBottomTab = selectedBottomTab,
                    consoleSheetState = consoleSheetState,
                    isExternalSaf = proj.locationUri.startsWith("content://"),
                    errorMessage = workspaceError,
                    onDismissError = { workspaceError = null },
                    onBack = {
                        persistSession()
                        navController.navigate(KotoRoutes.HOME) { launchSingleTop = true }
                    },
                    onOpenSettings = { navController.navigate(KotoRoutes.SETTINGS) { launchSingleTop = true } },
                    onOpenPackages = { navController.navigate(KotoRoutes.PACKAGES) { launchSingleTop = true } },
                    onOpenPreview = {
                        val activeRel = tabs.firstOrNull { it.id == activeTabId }?.relativePath
                        previewEntryPath = if (activeRel != null && BinaryFileDetector.previewKindForFileName(activeRel) != com.koto.studio.preview.PreviewKind.NONE) {
                            activeRel
                        } else "index.html"
                        navController.navigate(KotoRoutes.PREVIEW) { launchSingleTop = true }
                    },
                    onOpenTurtle = { navController.navigate(KotoRoutes.TURTLE) { launchSingleTop = true } },
                    onOpenGit = { navController.navigate(KotoRoutes.GIT) { launchSingleTop = true } },
                    onOpenCompanion = { navController.navigate(KotoRoutes.COMPANION) { launchSingleTop = true } },
                    onToggleHiddenFiles = {
                        scope.launch { app.settingsRepository.update { it.copy(showHiddenFiles = !it.showHiddenFiles) } }
                    },
                    onSelectTab = { id ->
                        activeTabId = id
                        persistSession()
                    },
                    onCloseTab = { id ->
                        val idx = tabs.indexOfFirst { it.id == id }
                        if (idx >= 0) {
                            val removed = tabs.removeAt(idx)
                            if (removed.isDirty) saveTab(removed, silent = true)
                            if (activeTabId == id) activeTabId = tabs.getOrNull((idx - 1).coerceAtLeast(0))?.id
                            persistSession()
                        }
                    },
                    onChangeTabLanguage = { id, lang ->
                        val idx = tabs.indexOfFirst { it.id == id }
                        if (idx >= 0) tabs[idx] = tabs[idx].copy(language = lang)
                    },
                    onOpenFile = { openFileNode(it) },
                    onCreateFile = { rel ->
                        val created = runCatching {
                            val f = FileSafetyUtils.resolveSafeChild(dir, rel)
                            f.parentFile?.mkdirs()
                            if (!f.exists()) f.writeText("")
                            f
                        }
                        created.onSuccess {
                            refreshTree()
                            openFileNode(FileNode(rel, it.name, rel, false, 0L, it.lastModified()))
                        }.onFailure { workspaceError = it.message }
                    },
                    onCreateFolder = { rel ->
                        val res = ProjectFileOps.createDirectory(dir, rel)
                        if (res is AppResult.Failure) workspaceError = res.message
                        refreshTree()
                    },
                    onRefreshTree = { refreshTree() },
                    onRenameNode = { node, newName ->
                        val res = ProjectFileOps.rename(dir, node.relativePath, newName)
                        if (res is AppResult.Failure) workspaceError = res.message
                        refreshTree()
                    },
                    onCopyNode = { node, dst ->
                        val res = ProjectFileOps.copy(dir, node.relativePath, dst)
                        if (res is AppResult.Failure) workspaceError = res.message
                        refreshTree()
                    },
                    onMoveNode = { node, dstDir ->
                        val res = ProjectFileOps.move(dir, node.relativePath, dstDir)
                        if (res is AppResult.Failure) workspaceError = res.message
                        refreshTree()
                    },
                    onDuplicateNode = { node ->
                        val target = "${node.relativePath}.copy"
                        ProjectFileOps.copy(dir, node.relativePath, target)
                        refreshTree()
                    },
                    onShareNode = { node ->
                        val file = runCatching { FileSafetyUtils.resolveSafeChild(dir, node.relativePath) }.getOrNull()
                        if (file != null) FileShareHelper.shareTextFile(context, file)
                    },
                    onDeleteNode = { node ->
                        val file = runCatching { FileSafetyUtils.resolveSafeChild(dir, node.relativePath) }.getOrNull()
                        if (file != null && file.exists()) {
                            app.trashManager.moveFileOrDirToTrash(file)
                        }
                        tabs.removeAll { it.relativePath == node.relativePath || it.relativePath.startsWith("${node.relativePath}/") }
                        if (tabs.none { it.id == activeTabId }) activeTabId = tabs.firstOrNull()?.id
                        refreshTree()
                    },
                    onTextChanged = { tabId, updated ->
                        val idx = tabs.indexOfFirst { it.id == tabId }
                        if (idx >= 0) tabs[idx] = tabs[idx].copy(content = updated)
                    },
                    onCursorChanged = { tabId, line, col ->
                        val idx = tabs.indexOfFirst { it.id == tabId }
                        if (idx >= 0) tabs[idx] = tabs[idx].copy(cursorLine = line, cursorColumn = col)
                    },
                    onSaveActive = {
                        tabs.firstOrNull { it.id == activeTabId }?.let { saveTab(it, silent = false) }
                    },
                    onRun = {
                        if (settings.saveBeforeRun) tabs.filter { it.isDirty }.forEach { saveTab(it, silent = true) }
                        if (settings.terminalClearBeforeRun) app.pythonRuntime.clearConsole()
                        val activeRel = tabs.firstOrNull { it.id == activeTabId }?.relativePath
                        val result = app.runManager.executeV2(proj.id, dir, activeRunConfig, activeRel)
                        when (result) {
                            is RunDispatchResult.StartedPython -> {
                                if (settings.terminalAutoOpenOnRun) {
                                    selectedBottomTab = BottomPanelTab.OUTPUT
                                    consoleSheetState = ConsoleSheetState.PARTIAL
                                }
                            }
                            is RunDispatchResult.OpenWebPreview -> {
                                previewEntryPath = result.entryFileName
                                navController.navigate(KotoRoutes.PREVIEW) { launchSingleTop = true }
                            }
                            is RunDispatchResult.MissingRuntime -> {
                                selectedBottomTab = BottomPanelTab.BUILD
                                consoleSheetState = ConsoleSheetState.PARTIAL
                            }
                        }
                    },
                    onStop = { app.pythonRuntime.stop() },
                    onRestart = { app.pythonRuntime.restart() },
                    onSelectRunConfig = { activeRunConfig = it },
                    onSaveRunConfig = { updated ->
                        runConfigs = app.runConfigStore.upsert(dir, updated)
                        activeRunConfig = updated
                    },
                    onDeleteRunConfig = { id ->
                        val next = app.runConfigStore.delete(dir, id)
                        runConfigs = if (next.isEmpty()) app.runConfigStore.ensureDefaultConfigs(dir) else next
                        activeRunConfig = runConfigs.first()
                    },
                    onSelectBottomTab = { selectedBottomTab = it },
                    onSetConsoleSheetState = { consoleSheetState = it },
                    onSubmitInput = { app.pythonRuntime.submitInput(it) },
                    onClearConsole = { app.pythonRuntime.clearConsole() }
                )
            }
        }

        composable(KotoRoutes.PREVIEW) {
            val dir = activeProjectDir
            if (dir != null) {
                PreviewScreen(
                    projectDir = dir,
                    entryRelativePath = previewEntryPath,
                    turtleCommandCount = turtleCommands.size,
                    onBack = { navController.popBackStack() },
                    onOpenTurtle = { navController.navigate(KotoRoutes.TURTLE) { launchSingleTop = true } }
                )
            }
        }

        composable(KotoRoutes.TURTLE) {
            TurtleCanvasScreen(
                commands = turtleCommands,
                onBack = { navController.popBackStack() },
                onClear = { app.pythonRuntime.clearTurtleCommands() }
            )
        }

        composable(KotoRoutes.GIT) {
            val proj = activeProject
            val dir = activeProjectDir
            if (proj != null && dir != null) {
                GitScreen(
                    projectName = proj.name,
                    projectDir = dir,
                    authorName = settings.gitAuthorName,
                    gitManager = app.gitManager,
                    onBack = { navController.popBackStack() }
                )
            }
        }

        composable(KotoRoutes.COMPANION) {
            val proj = activeProject
            val dir = activeProjectDir
            if (proj != null && dir != null) {
                CompanionScreen(
                    projectName = proj.name,
                    projectDir = dir,
                    service = app.companionService,
                    onBack = { navController.popBackStack() }
                )
            }
        }

        composable(KotoRoutes.PACKAGES) {
            val proj = activeProject
            val dir = activeProjectDir
            if (proj != null && dir != null) {
                PackagesScreen(
                    projectName = proj.name,
                    projectDir = dir,
                    controller = app.packageController,
                    historyStore = app.installHistoryStore,
                    onOpenTurtleCanvas = { navController.navigate(KotoRoutes.TURTLE) { launchSingleTop = true } },
                    onBack = { navController.popBackStack() }
                )
            }
        }

        composable(KotoRoutes.SETTINGS) {
            SettingsScreen(
                settings = settings,
                onUpdateSettings = { transform ->
                    scope.launch { app.settingsRepository.update(transform) }
                },
                onOpenRuntimes = { navController.navigate(KotoRoutes.RUNTIMES) { launchSingleTop = true } },
                onOpenTrash = { navController.navigate(KotoRoutes.TRASH) { launchSingleTop = true } },
                onNavigateTab = { navigateBottomTab(it) },
                onBack = { navController.popBackStack() }
            )
        }
    }

    if (showCreateProject) {
        CreateProjectDialog(
            onCreate = { name, template, initGit ->
                showCreateProject = false
                scope.launch {
                    when (val res = app.projectManager.createProject(name, template, initGit)) {
                        is AppResult.Success -> openProject(res.value)
                        is AppResult.Failure -> workspaceError = res.message
                    }
                }
            },
            onDismiss = { showCreateProject = false }
        )
    }

    if (showCloneGitDialog) {
        var repoUrl by remember { mutableStateOf("") }
        var cloneName by remember { mutableStateOf("") }
        GlassDialog(
            title = "Клонировать Git",
            subtitle = "Поддерживаются публичные HTTPS-ссылки GitHub и GitLab.",
            onDismiss = { if (!isCloningGit) showCloneGitDialog = false },
            content = {
                OutlinedTextField(
                    value = repoUrl,
                    onValueChange = { repoUrl = it },
                    singleLine = true,
                    label = { Text("https://github.com/owner/repo") },
                    modifier = Modifier.fillMaxWidth()
                )
                OutlinedTextField(
                    value = cloneName,
                    onValueChange = { cloneName = it },
                    singleLine = true,
                    label = { Text("Название папки проекта (опционально)") },
                    modifier = Modifier.fillMaxWidth()
                )
            },
            actions = {
                TextButton(enabled = !isCloningGit, onClick = { showCloneGitDialog = false }) { Text("Отмена") }
                GlassButton(
                    enabled = !isCloningGit && repoUrl.isNotBlank(),
                    accent = true,
                    onClick = {
                        isCloningGit = true
                        scope.launch {
                            val id = UUID.randomUUID().toString()
                            val targetDir = File(app.projectManager.getProjectsRootDir(), id)
                            val fallbackName = repoUrl.trim().removeSuffix("/").removeSuffix(".git").substringAfterLast('/').ifBlank { "repo" }
                            val finalName = cloneName.trim().ifBlank { fallbackName }
                            val res = withContext(Dispatchers.IO) {
                                app.gitManager.clonePublicHttpsRepository(repoUrl, targetDir)
                            }
                            isCloningGit = false
                            when (res) {
                                is AppResult.Success -> {
                                    val rec = ProjectRecord(
                                        id = id,
                                        name = finalName,
                                        language = "Polyglot",
                                        locationUri = targetDir.absolutePath,
                                        modifiedAtMillis = System.currentTimeMillis(),
                                        templateType = ProjectTemplateType.EMPTY
                                    )
                                    app.projectRepository.upsert(rec)
                                    showCloneGitDialog = false
                                    openProject(rec)
                                }
                                is AppResult.Failure -> {
                                    workspaceError = res.message
                                    showCloneGitDialog = false
                                }
                            }
                        }
                    }
                ) {
                    Text(if (isCloningGit) "Загрузка…" else "Клонировать")
                }
            }
        )
    }
}
""",
    }
