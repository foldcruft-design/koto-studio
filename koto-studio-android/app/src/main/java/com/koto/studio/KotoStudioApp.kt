package com.koto.studio

import android.app.Application
import com.koto.studio.data.local.KotoDatabase
import com.koto.studio.data.local.SettingsDataStore
import com.koto.studio.data.repository.FileHistoryRepositoryImpl
import com.koto.studio.data.repository.ProjectRepositoryImpl
import com.koto.studio.data.repository.SettingsRepositoryImpl
import com.koto.studio.filesystem.StandaloneFilesManager
import com.koto.studio.filesystem.TrashManager
import com.koto.studio.packages.PackageManagerController
import com.koto.studio.projects.ProjectManager
import com.koto.studio.python.PythonRuntimeManager
import com.koto.studio.runtime.RunManager
import com.koto.studio.settings.ProjectSessionStore

class KotoStudioApp : Application() {
    lateinit var database: KotoDatabase
        private set
    lateinit var settingsDataStore: SettingsDataStore
        private set
    lateinit var projectRepository: ProjectRepositoryImpl
        private set
    lateinit var fileHistoryRepository: FileHistoryRepositoryImpl
        private set
    lateinit var settingsRepository: SettingsRepositoryImpl
        private set
    lateinit var projectManager: ProjectManager
        private set
    lateinit var trashManager: TrashManager
        private set
    lateinit var standaloneFilesManager: StandaloneFilesManager
        private set
    lateinit var pythonRuntime: PythonRuntimeManager
        private set
    lateinit var runManager: RunManager
        private set
    lateinit var packageController: PackageManagerController
        private set
    lateinit var sessionStore: ProjectSessionStore
        private set

    override fun onCreate() {
        super.onCreate()
        database = KotoDatabase.create(this)
        settingsDataStore = SettingsDataStore(this)
        projectRepository = ProjectRepositoryImpl(database.projectDao())
        fileHistoryRepository = FileHistoryRepositoryImpl(
            historyDao = database.fileHistoryDao(),
            draftDao = database.unsavedDraftDao()
        )
        settingsRepository = SettingsRepositoryImpl(settingsDataStore)
        projectManager = ProjectManager(
            context = this,
            projectRepository = projectRepository,
            historyRepository = fileHistoryRepository
        )
        trashManager = TrashManager(this)
        standaloneFilesManager = StandaloneFilesManager(this)
        pythonRuntime = PythonRuntimeManager(this)
        runManager = RunManager(pythonRuntime)
        packageController = PackageManagerController()
        sessionStore = ProjectSessionStore(this)
    }
}
