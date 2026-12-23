package com.koto.studio.ui.screens

import android.content.res.Configuration
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Menu
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Save
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.DrawerValue
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.ModalDrawerSheet
import androidx.compose.material3.ModalNavigationDrawer
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.rememberDrawerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.koto.studio.diagnostics.DiagnosticsEngine
import com.koto.studio.domain.model.DiagnosticItem
import com.koto.studio.domain.model.EditorTab
import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.FindOptions
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.editor.FindReplaceEngine
import com.koto.studio.editor.SoraCodeEditorHost
import com.koto.studio.ui.components.DeveloperKeyboardBar
import com.koto.studio.ui.components.DiagnosticsBottomPanel
import com.koto.studio.ui.components.EditorTabsBar
import com.koto.studio.ui.components.FileTreePanel
import com.koto.studio.ui.components.FindReplaceBar
import io.github.rosemoe.sora.widget.CodeEditor
import kotlinx.coroutines.launch

@Composable
fun EditorWorkspaceScreen(
    projectName: String,
    files: List<FileNode>,
    tabs: List<EditorTab>,
    activeTabId: String?,
    settings: StudioSettings,
    onBack: () -> Unit,
    onSelectTab: (String) -> Unit,
    onCloseTab: (String) -> Unit,
    onOpenFile: (FileNode) -> Unit,
    onCreateFile: () -> Unit,
    onTextChanged: (String, String) -> Unit,
    onSaveActive: () -> Unit,
    onOpenPreview: () -> Unit
) {
    val activeTab = tabs.firstOrNull { it.id == activeTabId }
    val isLandscape = LocalConfiguration.current.orientation == Configuration.ORIENTATION_LANDSCAPE
    val drawerState = rememberDrawerState(DrawerValue.Closed)
    val scope = rememberCoroutineScope()
    var showFind by remember { mutableStateOf(false) }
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

    val workspaceContent: @Composable () -> Unit = {
        Scaffold(
            modifier = Modifier.imePadding(),
            topBar = {
                TopAppBar(
                    title = { Text(projectName, maxLines = 1, overflow = TextOverflow.Ellipsis) },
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
                        IconButton(onClick = { showFind = !showFind }) {
                            Icon(Icons.Default.Search, contentDescription = "Поиск и замена")
                        }
                        IconButton(onClick = onOpenPreview) {
                            Icon(Icons.Default.PlayArrow, contentDescription = "Web Preview")
                        }
                        IconButton(onClick = onSaveActive) {
                            Icon(Icons.Default.Save, contentDescription = "Сохранить")
                        }
                    }
                )
            }
        ) { padding ->
            Row(modifier = Modifier.fillMaxSize().padding(padding)) {
                if (isLandscape) {
                    FileTreePanel(
                        title = projectName,
                        nodes = files,
                        onFileClick = onOpenFile,
                        onCreateFile = onCreateFile,
                        modifier = Modifier.width(240.dp).fillMaxHeight()
                    )
                }
                Column(modifier = Modifier.weight(1f).fillMaxHeight()) {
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
                    Box(modifier = Modifier.weight(1f)) {
                        if (activeTab != null) {
                            SoraCodeEditorHost(
                                text = activeTab.content,
                                language = activeTab.language,
                                settings = settings,
                                fileKey = activeTab.id,
                                modifier = Modifier.fillMaxSize(),
                                onTextChanged = { updated -> onTextChanged(activeTab.id, updated) },
                                onEditorReady = { editorRef = it }
                            )
                        } else {
                            Text("Выберите файл в дереве проекта", modifier = Modifier.padding(24.dp))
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
                    DiagnosticsBottomPanel(
                        diagnostics = diagnostics,
                        activeFileInfo = activeTab?.let { "${it.language.displayName} · UTF-8" }.orEmpty(),
                        onDiagnosticClick = { item ->
                            editorRef?.setSelection((item.line - 1).coerceAtLeast(0), 0)
                        }
                    )
                }
            }
        }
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
                        onFileClick = {
                            onOpenFile(it)
                            scope.launch { drawerState.close() }
                        },
                        onCreateFile = onCreateFile
                    )
                }
            },
            content = workspaceContent
        )
    }
}
