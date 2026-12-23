package com.koto.studio.navigation

import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.koto.studio.KotoStudioApp
import com.koto.studio.core.AppResult
import com.koto.studio.domain.model.EditorTab
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.editor.LanguageDetector
import com.koto.studio.filesystem.SafFileTreeManager
import com.koto.studio.settings.SettingsScreen
import com.koto.studio.ui.screens.EditorWorkspaceScreen
import com.koto.studio.ui.screens.HomeScreen
import com.koto.studio.ui.screens.WebPreviewScreen
import kotlinx.coroutines.launch
import java.io.File

@Composable
fun KotoNavHost(
    app: KotoStudioApp,
    settings: StudioSettings
) {
    val navController = rememberNavController()
    val scope = rememberCoroutineScope()
    val projects by app.projectRepository.observeProjects().collectAsState(initial = emptyList())
    val fileTreeManager = remember { SafFileTreeManager(app) }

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
                onOpenFolder = { /* SAF OpenDocumentTree wired in ActivityResultLauncher */ },
                onImportZip = { /* SAF OpenDocument zip import wired in ActivityResultLauncher */ },
                onToggleFavorite = { project ->
                    scope.launch { app.projectRepository.toggleFavorite(project.id, !project.isFavorite) }
                },
                onRenameProject = { project, newName ->
                    scope.launch { app.projectRepository.rename(project.id, newName) }
                },
                onExportProject = { project ->
                    app.projectManager.createBackup(project)
                },
                onRemoveRecent = { project ->
                    scope.launch { app.projectRepository.removeFromRecents(project.id) }
                },
                onOpenSettings = { navController.navigate(KotoRoutes.SETTINGS) }
            )
        }

        composable(KotoRoutes.SETTINGS) {
            SettingsScreen(
                settings = settings,
                onBack = { navController.popBackStack() },
                onUpdate = { transform -> scope.launch { app.settingsRepository.update(transform) } },
                onExportDiagnostics = { /* Exports report via SAF CreateDocument */ }
            )
        }

        composable(KotoRoutes.EDITOR) { backStack ->
            val projectId = backStack.arguments?.getString("projectId").orEmpty()
            val project = projects.firstOrNull { it.id == projectId }
            val projectDir = project?.let { File(it.locationUri) }
            val files = remember(project?.locationUri) {
                if (projectDir != null) {
                    (fileTreeManager.listLocalDirectoryLazy(projectDir) as? AppResult.Success)?.value.orEmpty()
                } else emptyList()
            }
            val openTabs = remember(projectId) { mutableStateListOf<EditorTab>() }
            var activeTabId by remember(projectId) { mutableStateOf<String?>(null) }

            EditorWorkspaceScreen(
                projectName = project?.name ?: "Проект",
                files = files,
                tabs = openTabs,
                activeTabId = activeTabId,
                settings = settings,
                onBack = { navController.popBackStack() },
                onSelectTab = { activeTabId = it },
                onCloseTab = { id ->
                    openTabs.removeAll { it.id == id }
                    if (activeTabId == id) activeTabId = openTabs.lastOrNull()?.id
                },
                onOpenFile = { node ->
                    if (!node.isDirectory && projectDir != null) {
                        val existing = openTabs.firstOrNull { it.id == node.relativePath }
                        if (existing != null) {
                            activeTabId = existing.id
                        } else {
                            val file = File(projectDir, node.relativePath)
                            val content = runCatching { file.readText() }.getOrDefault("")
                            val tab = EditorTab(
                                id = node.relativePath,
                                projectId = projectId,
                                relativePath = node.relativePath,
                                fileName = node.name,
                                language = LanguageDetector.detectFromFileName(node.name),
                                content = content,
                                savedContent = content
                            )
                            openTabs.add(tab)
                            activeTabId = tab.id
                        }
                    }
                },
                onCreateFile = {
                    if (projectDir != null) {
                        fileTreeManager.createLocalFile(projectDir, "untitled_${System.currentTimeMillis() % 1000}.txt")
                    }
                },
                onTextChanged = { tabId, updated ->
                    val index = openTabs.indexOfFirst { it.id == tabId }
                    if (index >= 0) openTabs[index] = openTabs[index].copy(content = updated)
                },
                onSaveActive = {
                    val tab = openTabs.firstOrNull { it.id == activeTabId } ?: return@EditorWorkspaceScreen
                    if (projectDir != null) {
                        scope.launch {
                            app.projectManager.saveFileWithHistory(projectId, projectDir, tab.relativePath, tab.content)
                            val index = openTabs.indexOfFirst { it.id == tab.id }
                            if (index >= 0) openTabs[index] = openTabs[index].copy(savedContent = tab.content)
                        }
                    }
                },
                onOpenPreview = { navController.navigate(KotoRoutes.preview(projectId)) }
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
