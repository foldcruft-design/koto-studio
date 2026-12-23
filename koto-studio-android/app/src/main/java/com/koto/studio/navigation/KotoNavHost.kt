package com.koto.studio.navigation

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
import com.koto.studio.editor.LanguageDetector
import com.koto.studio.filesystem.ProjectFileOps
import com.koto.studio.filesystem.SafFileTreeManager
import com.koto.studio.packages.WheelInstaller
import com.koto.studio.projects.SafeZipManager
import com.koto.studio.runtime.EntryFileSelector
import com.koto.studio.runtime.RunDispatchResult
import com.koto.studio.settings.DiagnosticsExporter
import com.koto.studio.ui.components.BottomPanelTab
import com.koto.studio.settings.SettingsScreen
import com.koto.studio.ui.screens.EditorWorkspaceScreen
import com.koto.studio.ui.screens.HomeScreen
import com.koto.studio.ui.screens.WebPreviewScreen
import kotlinx.coroutines.Dispatchers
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
                onOpenProject = { navController.navigate(KotoRoutes.editor(it.id)) },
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
                onExportProject = { project ->
                    pendingExportProject = project
                    exportProjectZipLauncher.launch("${project.name.replace(' ', '_')}.zip")
                },
                onRemoveRecent = { project ->
                    scope.launch { app.projectRepository.removeFromRecents(project.id) }
                },
                onOpenSettings = { navController.navigate(KotoRoutes.SETTINGS) }
            )
        }

        composable(KotoRoutes.SETTINGS) {
            val pythonInfo = remember { app.pythonRuntime.getRuntimeVersionInfo() }
            SettingsScreen(
                settings = settings,
                pythonInfo = pythonInfo,
                onBack = { navController.popBackStack() },
                onUpdate = { transform -> scope.launch { app.settingsRepository.update(transform) } },
                onExportDiagnostics = { exportDiagnosticsLauncher.launch("koto-studio-diagnostics.txt") }
            )
        }

        composable(KotoRoutes.EDITOR) { backStack ->
            val projectId = backStack.arguments?.getString("projectId").orEmpty()
            val project = projects.firstOrNull { it.id == projectId }
            val projectDir = project?.let { File(it.locationUri) }
            var treeRevision by remember(projectId) { mutableIntStateOf(0) }
            var errorMessage by remember(projectId) { mutableStateOf<String?>(null) }

            val files = remember(project?.locationUri, treeRevision) {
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
            var bottomPanelExpanded by remember(projectId) { mutableStateOf(false) }
            var installedPackages by remember(projectId) { mutableStateOf<List<InstalledPackageRecord>>(emptyList()) }
            var searchedPackage by remember(projectId) { mutableStateOf<PyPiPackageInfo?>(null) }
            var packageOp by remember(projectId) { mutableStateOf(PackageOperationState()) }
            var runConfig by remember(projectId) {
                mutableStateOf(
                    RunConfiguration(
                        projectId = projectId,
                        entryRelativePath = ""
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
                    app.pythonRuntime.appendBuildMessage("$msg\n")
                }
            }

            // Initial load: restore session tabs OR auto-open entry file (main.py / index.html / best source)
            LaunchedEffect(projectId, project?.locationUri) {
                if (project == null || projectDir == null || sessionLoaded) return@LaunchedEffect
                sessionLoaded = true
                installedPackages = WheelInstaller.listInstalled(projectDir)
                val restored = if (settings.restoreTabsOnLaunch) app.sessionStore.load(projectId) else ProjectSessionState()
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
                } else {
                    val entry = EntryFileSelector.selectBestEntry(files, project.templateType)
                    if (entry != null) {
                        openRelativeFile(entry.relativePath)
                    }
                }
                val defaultEntry = activeTabId ?: EntryFileSelector.selectBestEntry(files, project.templateType)?.relativePath.orEmpty()
                runConfig = app.runManager.buildDefaultConfig(projectId, defaultEntry)
            }

            EditorWorkspaceScreen(
                projectName = project?.name ?: "Проект",
                files = files,
                tabs = openTabs,
                activeTabId = activeTabId,
                settings = settings,
                runConfig = runConfig,
                runState = runState,
                consoleEntries = consoleEntries,
                pendingPrompt = pendingPrompt,
                selectedBottomTab = selectedBottomTab,
                bottomPanelExpanded = bottomPanelExpanded,
                installedPackages = installedPackages,
                searchedPackage = searchedPackage,
                packageOp = packageOp,
                errorMessage = errorMessage,
                onDismissError = { errorMessage = null },
                onBack = {
                    persistSession()
                    navController.popBackStack()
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
                onOpenFile = { node ->
                    if (!node.isDirectory) openRelativeFile(node.relativePath)
                },
                onCreateFile = { relPath ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = fileTreeManager.createLocalFile(dir, relPath, "")) {
                        is AppResult.Success -> {
                            treeRevision++
                            openRelativeFile(relPath)
                        }
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onCreateFolder = { relPath ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = ProjectFileOps.createDirectory(dir, relPath)) {
                        is AppResult.Success -> treeRevision++
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onRenameNode = { node, newName ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = ProjectFileOps.rename(dir, node.relativePath, newName)) {
                        is AppResult.Success -> {
                            val newRel = res.value.canonicalFile.relativeTo(dir.canonicalFile).path.replace('\\', '/')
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
                            persistSession()
                        }
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onCopyNode = { node, targetRel ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = ProjectFileOps.copy(dir, node.relativePath, targetRel)) {
                        is AppResult.Success -> treeRevision++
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
                            persistSession()
                        }
                        is AppResult.Failure -> errorMessage = res.message
                    }
                },
                onDeleteNode = { node ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    when (val res = fileTreeManager.deleteLocalRecursively(dir, node.relativePath)) {
                        is AppResult.Success -> {
                            openTabs.removeAll { it.relativePath == node.relativePath || it.relativePath.startsWith(node.relativePath + "/") }
                            if (openTabs.none { it.id == activeTabId }) activeTabId = openTabs.lastOrNull()?.id
                            treeRevision++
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
                        // Save dirty active file before running
                        if (activeTab != null && activeTab.isDirty) {
                            app.projectManager.saveFileWithHistory(projectId, dir, activeTab.relativePath, activeTab.content)
                            val idx = openTabs.indexOfFirst { it.id == activeTab.id }
                            if (idx >= 0) openTabs[idx] = openTabs[idx].copy(savedContent = activeTab.content)
                        }
                        val targetEntry = when {
                            activeTab != null && (activeTab.language.name == "PYTHON" || activeTab.language.name == "HTML") ->
                                activeTab.relativePath
                            runConfig.entryRelativePath.isNotBlank() -> runConfig.entryRelativePath
                            activeTab != null -> activeTab.relativePath
                            else -> ""
                        }
                        if (targetEntry.isBlank()) {
                            errorMessage = "Нет файла для запуска."
                            return@launch
                        }
                        val cfg = runConfig.copy(entryRelativePath = targetEntry)
                        runConfig = cfg
                        when (val dispatch = app.runManager.execute(dir, cfg)) {
                            is RunDispatchResult.StartedPython -> {
                                selectedBottomTab = BottomPanelTab.PYTHON
                                bottomPanelExpanded = true
                            }
                            is RunDispatchResult.OpenWebPreview -> {
                                navController.navigate(KotoRoutes.preview(projectId))
                            }
                            is RunDispatchResult.MissingRuntime -> {
                                selectedBottomTab = BottomPanelTab.BUILD
                                bottomPanelExpanded = true
                            }
                        }
                    }
                },
                onStop = { app.pythonRuntime.stop() },
                onRestart = { app.pythonRuntime.restart() },
                onUpdateRunConfig = { updated -> runConfig = updated },
                onSelectBottomTab = { selectedBottomTab = it },
                onToggleBottomPanel = { bottomPanelExpanded = !bottomPanelExpanded },
                onSubmitInput = { line -> app.pythonRuntime.submitInput(line) },
                onClearConsole = { app.pythonRuntime.clearConsole() },
                onSearchPackage = { query ->
                    scope.launch {
                        packageOp = PackageOperationState(busy = true, packageName = query, stage = "Поиск в PyPI…", progressPercent = 30)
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
                onInstallPackage = { pkgName, version ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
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
                onUninstallPackage = { pkgName ->
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    val removed = WheelInstaller.uninstall(dir, pkgName)
                    installedPackages = WheelInstaller.listInstalled(dir)
                    packageOp = if (removed) {
                        PackageOperationState(lastLog = "Удалён пакет: $pkgName")
                    } else {
                        PackageOperationState(lastError = "Не удалось удалить $pkgName (возможно, встроен в APK)")
                    }
                },
                onInstallRequirements = {
                    val dir = projectDir ?: return@EditorWorkspaceScreen
                    scope.launch {
                        val reqFile = File(dir, "requirements.txt")
                        val logs = app.packageController.installFromRequirements(dir, reqFile) { state ->
                            packageOp = state
                        }
                        installedPackages = WheelInstaller.listInstalled(dir)
                        logs.forEach { app.pythonRuntime.appendBuildMessage("[Packages] $it\n") }
                        packageOp = PackageOperationState(lastLog = "requirements.txt обработан (${logs.size} строк)")
                    }
                }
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

private fun loadTreeRecursive(dir: File, rootDir: File): List<FileNode> {
    val entries = dir.listFiles().orEmpty()
        .filterNot { it.name == ".koto-venv" }
    return entries.map { file ->
        val rel = file.canonicalFile.relativeTo(rootDir.canonicalFile).path.replace('\\', '/')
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
