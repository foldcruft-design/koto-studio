package com.koto.studio.ui.screens

import android.content.res.Configuration
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Menu
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Save
import androidx.compose.material.icons.filled.Stop
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.DrawerValue
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalDrawerSheet
import androidx.compose.material3.ModalNavigationDrawer
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.rememberDrawerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.koto.studio.diagnostics.DiagnosticsEngine
import com.koto.studio.domain.model.ConsoleEntry
import com.koto.studio.domain.model.DiagnosticItem
import com.koto.studio.domain.model.EditorTab
import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.FindOptions
import com.koto.studio.domain.model.InstalledPackageRecord
import com.koto.studio.domain.model.PackageOperationState
import com.koto.studio.domain.model.PyPiPackageInfo
import com.koto.studio.domain.model.RunConfiguration
import com.koto.studio.domain.model.RunState
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.editor.FindReplaceEngine
import com.koto.studio.editor.SoraCodeEditorHost
import com.koto.studio.ui.components.BottomPanelTab
import com.koto.studio.ui.components.DeveloperKeyboardBar
import com.koto.studio.ui.components.EditorTabsBar
import com.koto.studio.ui.components.FileTreePanel
import com.koto.studio.ui.components.FindReplaceBar
import com.koto.studio.ui.components.IdeBottomPanel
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
    bottomPanelExpanded: Boolean,
    installedPackages: List<InstalledPackageRecord>,
    searchedPackage: PyPiPackageInfo?,
    packageOp: PackageOperationState,
    errorMessage: String? = null,
    onDismissError: () -> Unit = {},
    onBack: () -> Unit,
    onSelectTab: (String) -> Unit,
    onCloseTab: (String) -> Unit,
    onOpenFile: (FileNode) -> Unit,
    onCreateFile: (String) -> Unit,
    onCreateFolder: (String) -> Unit,
    onRenameNode: (FileNode, String) -> Unit,
    onCopyNode: (FileNode, String) -> Unit,
    onMoveNode: (FileNode, String) -> Unit,
    onDeleteNode: (FileNode) -> Unit,
    onTextChanged: (String, String) -> Unit,
    onCursorChanged: (String, Int, Int) -> Unit,
    onSaveActive: () -> Unit,
    onRun: () -> Unit,
    onStop: () -> Unit,
    onRestart: () -> Unit,
    onUpdateRunConfig: (RunConfiguration) -> Unit,
    onSelectBottomTab: (BottomPanelTab) -> Unit,
    onToggleBottomPanel: () -> Unit,
    onSubmitInput: (String) -> Unit,
    onClearConsole: () -> Unit,
    onSearchPackage: (String) -> Unit,
    onInstallPackage: (String, String?) -> Unit,
    onUninstallPackage: (String) -> Unit,
    onInstallRequirements: () -> Unit
) {
    val activeTab = tabs.firstOrNull { it.id == activeTabId }
    val isLandscape = LocalConfiguration.current.orientation == Configuration.ORIENTATION_LANDSCAPE
    val drawerState = rememberDrawerState(DrawerValue.Closed)
    val scope = rememberCoroutineScope()
    var showFind by remember { mutableStateOf(false) }
    var showGoToLine by remember { mutableStateOf(false) }
    var showRunConfig by remember { mutableStateOf(false) }
    var showOverflow by remember { mutableStateOf(false) }
    var showCreateFirstFile by remember { mutableStateOf(false) }
    var findQuery by remember { mutableStateOf("") }
    var replaceText by remember { mutableStateOf("") }
    var editorRef by remember { mutableStateOf<CodeEditor?>(null) }

    val diagnostics: List<DiagnosticItem> = remember(activeTab?.id, activeTab?.content) {
        if (activeTab == null) emptyList()
        else DiagnosticsEngine.analyze(activeTab.relativePath, activeTab.fileName, activeTab.language, activeTab.content)
    }

    val matchCount = remember(activeTab?.content, findQuery) {
        if (activeTab == null || findQuery.isEmpty()) 0
        else FindReplaceEngine.findAll(activeTab.content, FindOptions(query = findQuery)).size
    }

    val isRunning = runState == RunState.RUNNING || runState == RunState.WAITING_FOR_INPUT || runState == RunState.STARTING
    val runtimeStatusLine = remember(activeTab, runConfig) {
        val lang = activeTab?.language?.displayName ?: "Нет файла"
        val cursor = activeTab?.let { "Стр ${it.cursorLine}:${it.cursorColumn}" } ?: ""
        listOf(lang, cursor, "UTF-8", runConfig.entryRelativePath.ifBlank { "" })
            .filter { it.isNotBlank() }
            .joinToString(" · ")
    }

    val workspaceContent: @Composable () -> Unit = {
        Scaffold(
            modifier = Modifier.imePadding(),
            topBar = {
                TopAppBar(
                    title = {
                        Text(projectName, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    },
                    navigationIcon = {
                        if (isLandscape) {
                            IconButton(onClick = onBack) {
                                Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Назад")
                            }
                        } else {
                            IconButton(onClick = { scope.launch { drawerState.open() } }) {
                                Icon(Icons.Default.Menu, contentDescription = "Дерево файлов")
                            }
                        }
                    },
                    actions = {
                        if (isRunning) {
                            IconButton(onClick = onStop) {
                                Icon(Icons.Default.Stop, contentDescription = "Остановить")
                            }
                        } else {
                            IconButton(onClick = onRun) {
                                Icon(Icons.Default.PlayArrow, contentDescription = "Запустить")
                            }
                        }
                        IconButton(onClick = onSaveActive) {
                            Icon(Icons.Default.Save, contentDescription = "Сохранить")
                        }
                        IconButton(onClick = { showOverflow = true }) {
                            Icon(Icons.Default.MoreVert, contentDescription = "Ещё")
                            DropdownMenu(expanded = showOverflow, onDismissRequest = { showOverflow = false }) {
                                DropdownMenuItem(
                                    text = { Text("Поиск и замена") },
                                    onClick = {
                                        showOverflow = false
                                        showFind = !showFind
                                    }
                                )
                                DropdownMenuItem(
                                    text = { Text("Перейти к строке…") },
                                    onClick = {
                                        showOverflow = false
                                        showGoToLine = true
                                    }
                                )
                                DropdownMenuItem(
                                    text = { Text("Конфигурация запуска…") },
                                    onClick = {
                                        showOverflow = false
                                        showRunConfig = true
                                    }
                                )
                                DropdownMenuItem(
                                    text = { Text("Пакеты (PyPI)") },
                                    onClick = {
                                        showOverflow = false
                                        onSelectBottomTab(BottomPanelTab.PACKAGES)
                                        if (!bottomPanelExpanded) onToggleBottomPanel()
                                    }
                                )
                                if (!isLandscape) {
                                    DropdownMenuItem(
                                        text = { Text("К проектам") },
                                        onClick = {
                                            showOverflow = false
                                            onBack()
                                        }
                                    )
                                }
                            }
                        }
                    }
                )
            }
        ) { padding ->
            Row(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(padding)
                    .navigationBarsPadding()
            ) {
                if (isLandscape) {
                    FileTreePanel(
                        title = projectName,
                        nodes = files,
                        activeRelativePath = activeTab?.relativePath,
                        onFileClick = onOpenFile,
                        onCreateFile = onCreateFile,
                        onCreateFolder = onCreateFolder,
                        onRenameNode = onRenameNode,
                        onCopyNode = onCopyNode,
                        onMoveNode = onMoveNode,
                        onDeleteNode = onDeleteNode,
                        modifier = Modifier.width(240.dp).fillMaxHeight()
                    )
                }
                Column(modifier = Modifier.weight(1f).fillMaxHeight()) {
                    if (errorMessage != null) {
                        Row(
                            modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.SpaceBetween
                        ) {
                            Text(
                                text = errorMessage,
                                color = MaterialTheme.colorScheme.error,
                                style = MaterialTheme.typography.bodySmall,
                                modifier = Modifier.weight(1f)
                            )
                            TextButton(onClick = onDismissError) { Text("Скрыть") }
                        }
                    }
                    if (tabs.isNotEmpty()) {
                        EditorTabsBar(tabs, activeTabId, onSelectTab, onCloseTab)
                    }
                    if (showFind && activeTab != null) {
                        FindReplaceBar(
                            query = findQuery,
                            replacement = replaceText,
                            matchCount = matchCount,
                            onQueryChange = { findQuery = it },
                            onReplacementChange = { replaceText = it },
                            onReplaceAll = {
                                val (updated, _) = FindReplaceEngine.replaceAll(
                                    activeTab.content,
                                    FindOptions(query = findQuery, replacement = replaceText)
                                )
                                onTextChanged(activeTab.id, updated)
                            },
                            onDismiss = { showFind = false }
                        )
                    }
                    Box(modifier = Modifier.weight(1f).fillMaxWidth()) {
                        if (activeTab != null) {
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
                        } else {
                            Column(
                                modifier = Modifier.align(Alignment.Center).padding(24.dp),
                                horizontalAlignment = Alignment.CenterHorizontally,
                                verticalArrangement = Arrangement.spacedBy(10.dp)
                            ) {
                                Text(
                                    text = if (files.isEmpty()) "В проекте пока нет файлов."
                                    else "Выберите файл в дереве проекта.",
                                    style = MaterialTheme.typography.bodyMedium,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                Button(onClick = { showCreateFirstFile = true }) {
                                    Text("Создать файл")
                                }
                            }
                        }
                    }
                    DeveloperKeyboardBar(
                        onInsert = { text -> editorRef?.insertText(text, text.length) },
                        onMoveCursor = { delta ->
                            val ed = editorRef ?: return@DeveloperKeyboardBar
                            val cursor = ed.cursor
                            val col = (cursor.leftColumn + delta).coerceAtLeast(0)
                            ed.setSelection(cursor.leftLine, col)
                        },
                        onUndo = { editorRef?.undo() },
                        onRedo = { editorRef?.redo() },
                        onSave = onSaveActive
                    )
                    IdeBottomPanel(
                        selectedTab = selectedBottomTab,
                        expanded = bottomPanelExpanded,
                        consoleEntries = consoleEntries,
                        runState = runState,
                        pendingPrompt = pendingPrompt,
                        diagnostics = diagnostics,
                        runtimeStatusLine = runtimeStatusLine,
                        installedPackages = installedPackages,
                        searchedPackage = searchedPackage,
                        packageOp = packageOp,
                        onSelectTab = onSelectBottomTab,
                        onToggleExpanded = onToggleBottomPanel,
                        onSubmitInput = onSubmitInput,
                        onStopRun = onStop,
                        onRestartRun = onRestart,
                        onClearConsole = onClearConsole,
                        onDiagnosticClick = { item ->
                            val ed = editorRef ?: return@IdeBottomPanel
                            val targetLine = (item.line - 1).coerceIn(0, (ed.text.lineCount - 1).coerceAtLeast(0))
                            ed.setSelection(targetLine, 0)
                        },
                        onSearchPackage = onSearchPackage,
                        onInstallPackage = onInstallPackage,
                        onUninstallPackage = onUninstallPackage,
                        onInstallRequirements = onInstallRequirements
                    )
                }
            }
        }
    }

    if (showGoToLine) {
        var lineInput by remember { mutableStateOf("") }
        AlertDialog(
            onDismissRequest = { showGoToLine = false },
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
                TextButton(onClick = {
                    showGoToLine = false
                    val ed = editorRef ?: return@TextButton
                    val num = lineInput.toIntOrNull() ?: return@TextButton
                    val target = (num - 1).coerceIn(0, (ed.text.lineCount - 1).coerceAtLeast(0))
                    ed.setSelection(target, 0)
                }) { Text("Перейти") }
            },
            dismissButton = { TextButton(onClick = { showGoToLine = false }) { Text("Отмена") } }
        )
    }

    if (showRunConfig) {
        var entry by remember { mutableStateOf(runConfig.entryRelativePath) }
        var args by remember { mutableStateOf(runConfig.arguments) }
        var cwd by remember { mutableStateOf(runConfig.workingDirectoryRelative) }
        AlertDialog(
            onDismissRequest = { showRunConfig = false },
            title = { Text("Конфигурация запуска") },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(
                        value = entry,
                        onValueChange = { entry = it },
                        singleLine = true,
                        label = { Text("Точка входа (напр. main.py)") },
                        modifier = Modifier.fillMaxWidth()
                    )
                    OutlinedTextField(
                        value = args,
                        onValueChange = { args = it },
                        singleLine = true,
                        label = { Text("Аргументы командной строки") },
                        modifier = Modifier.fillMaxWidth()
                    )
                    OutlinedTextField(
                        value = cwd,
                        onValueChange = { cwd = it },
                        singleLine = true,
                        label = { Text("Рабочая папка (пусто = корень)") },
                        modifier = Modifier.fillMaxWidth()
                    )
                }
            },
            confirmButton = {
                TextButton(onClick = {
                    showRunConfig = false
                    onUpdateRunConfig(
                        runConfig.copy(
                            entryRelativePath = entry.trim(),
                            arguments = args,
                            workingDirectoryRelative = cwd.trim()
                        )
                    )
                }) { Text("Сохранить") }
            },
            dismissButton = { TextButton(onClick = { showRunConfig = false }) { Text("Отмена") } }
        )
    }

    if (showCreateFirstFile) {
        var name by remember { mutableStateOf("main.py") }
        AlertDialog(
            onDismissRequest = { showCreateFirstFile = false },
            title = { Text("Новый файл") },
            text = {
                OutlinedTextField(
                    value = name,
                    onValueChange = { name = it },
                    singleLine = true,
                    label = { Text("Имя файла и расширение") },
                    modifier = Modifier.fillMaxWidth()
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    showCreateFirstFile = false
                    if (name.isNotBlank()) onCreateFile(name.trim())
                }) { Text("Создать") }
            },
            dismissButton = { TextButton(onClick = { showCreateFirstFile = false }) { Text("Отмена") } }
        )
    }

    if (isLandscape) {
        workspaceContent()
    } else {
        ModalNavigationDrawer(
            drawerState = drawerState,
            drawerContent = {
                ModalDrawerSheet {
                    FileTreePanel(
                        title = projectName,
                        nodes = files,
                        activeRelativePath = activeTab?.relativePath,
                        onFileClick = {
                            onOpenFile(it)
                            scope.launch { drawerState.close() }
                        },
                        onCreateFile = onCreateFile,
                        onCreateFolder = onCreateFolder,
                        onRenameNode = onRenameNode,
                        onCopyNode = onCopyNode,
                        onMoveNode = onMoveNode,
                        onDeleteNode = onDeleteNode
                    )
                }
            },
            content = workspaceContent
        )
    }
}
