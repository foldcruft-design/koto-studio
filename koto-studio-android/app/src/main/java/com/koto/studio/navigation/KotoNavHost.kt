package com.koto.studio.navigation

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
                val rel = file.canonicalFile.relativeTo(root.canonicalFile).path.replace('\\', '/')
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
