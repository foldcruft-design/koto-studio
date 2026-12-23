"""Kotlin core, domain, data, editor, projects, filesystem, preview, diagnostics, and integration files."""

from typing import Dict


def get_kotlin_core_files() -> Dict[str, str]:
    base = "app/src/main/java/com/koto/studio"
    return {
        f"{base}/KotoStudioApp.kt": """package com.koto.studio

import android.app.Application
import com.koto.studio.data.local.KotoDatabase
import com.koto.studio.data.local.SettingsDataStore
import com.koto.studio.data.repository.FileHistoryRepositoryImpl
import com.koto.studio.data.repository.ProjectRepositoryImpl
import com.koto.studio.data.repository.SettingsRepositoryImpl
import com.koto.studio.filesystem.StandaloneFilesManager
import com.koto.studio.filesystem.TrashManager
import com.koto.studio.git.GitWorkspaceManager
import com.koto.studio.integration.companion.CompanionWorkspaceService
import com.koto.studio.integration.companion.LocalCompanionWorkspaceService
import com.koto.studio.packages.InstallHistoryStore
import com.koto.studio.packages.PackageManagerController
import com.koto.studio.projects.ProjectManager
import com.koto.studio.python.PythonRuntimeManager
import com.koto.studio.runtime.RunConfigurationStore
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
    lateinit var runConfigStore: RunConfigurationStore
        private set
    lateinit var packageController: PackageManagerController
        private set
    lateinit var installHistoryStore: InstallHistoryStore
        private set
    lateinit var gitManager: GitWorkspaceManager
        private set
    lateinit var companionService: CompanionWorkspaceService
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
        gitManager = GitWorkspaceManager()
        projectManager = ProjectManager(
            context = this,
            projectRepository = projectRepository,
            historyRepository = fileHistoryRepository,
            gitManager = gitManager
        )
        trashManager = TrashManager(this)
        standaloneFilesManager = StandaloneFilesManager(this)
        pythonRuntime = PythonRuntimeManager(this)
        runManager = RunManager(pythonRuntime)
        runConfigStore = RunConfigurationStore()
        installHistoryStore = InstallHistoryStore()
        packageController = PackageManagerController(installHistoryStore)
        companionService = LocalCompanionWorkspaceService()
        sessionStore = ProjectSessionStore(this)
    }
}
""",
        f"{base}/MainActivity.kt": """package com.koto.studio

import android.graphics.Color
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.navigation.KotoNavHost
import com.koto.studio.ui.theme.KotoStudioTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge(
            statusBarStyle = SystemBarStyle.dark(Color.TRANSPARENT),
            navigationBarStyle = SystemBarStyle.dark(Color.TRANSPARENT)
        )
        val app = application as KotoStudioApp
        setContent {
            val settings by app.settingsRepository.settings.collectAsState(
                initial = com.koto.studio.domain.model.StudioSettings()
            )
            val systemDark = isSystemInDarkTheme()
            val effectiveMode = if (settings.themeMode == AppThemeMode.SYSTEM) {
                if (systemDark) AppThemeMode.DARK else AppThemeMode.LIGHT
            } else settings.themeMode
            LaunchedEffect(effectiveMode) {
                val style = if (effectiveMode == AppThemeMode.LIGHT) {
                    SystemBarStyle.light(Color.TRANSPARENT, Color.TRANSPARENT)
                } else {
                    SystemBarStyle.dark(Color.TRANSPARENT)
                }
                enableEdgeToEdge(statusBarStyle = style, navigationBarStyle = style)
            }
            KotoStudioTheme(
                themeMode = effectiveMode,
                accentColor = settings.accentColor,
                uiDensity = settings.uiDensity,
                glassOpacity = settings.glassOpacity,
                glassBlurDp = settings.glassBlurDp,
                glassRefractionIntensity = settings.glassRefractionIntensity,
                reducedGlassEffects = settings.reducedGlassEffects,
                animationsEnabled = settings.animationsEnabled
            ) {
                KotoNavHost(app = app, settings = settings)
            }
        }
    }
}
""",
        f"{base}/core/AppResult.kt": """package com.koto.studio.core

sealed interface AppResult<out T> {
    data class Success<T>(val value: T) : AppResult<T>
    data class Failure(val message: String, val cause: Throwable? = null) : AppResult<Nothing>
}

inline fun <T> runAppCatching(block: () -> T): AppResult<T> =
    try {
        AppResult.Success(block())
    } catch (t: Throwable) {
        AppResult.Failure(t.message ?: "Неизвестная ошибка", t)
    }
""",
        f"{base}/core/DispatchersProvider.kt": """package com.koto.studio.core

import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers

interface DispatchersProvider {
    val main: CoroutineDispatcher
    val io: CoroutineDispatcher
    val default: CoroutineDispatcher
}

object DefaultDispatchersProvider : DispatchersProvider {
    override val main: CoroutineDispatcher = Dispatchers.Main
    override val io: CoroutineDispatcher = Dispatchers.IO
    override val default: CoroutineDispatcher = Dispatchers.Default
}
""",
        f"{base}/core/FileSafetyUtils.kt": """package com.koto.studio.core

import java.io.File

/**
 * Guards all filesystem and archive extraction operations against path traversal
 * (including Zip Slip attacks using '../', absolute paths, or null bytes).
 */
object FileSafetyUtils {
    private val INVALID_NAME_CHARS = charArrayOf('/', '\\\\', '\\u0000', ':', '*', '?', '"', '<', '>', '|')

    fun isValidFileName(name: String): Boolean {
        val trimmed = name.trim()
        if (trimmed.isEmpty() || trimmed == "." || trimmed == "..") return false
        return INVALID_NAME_CHARS.none { trimmed.contains(it) }
    }

    fun normalizeRelativePath(rawPath: String): String {
        val cleaned = rawPath.replace('\\\\', '/').trim()
        require(!cleaned.contains('\\u0000')) { "Path contains null byte" }
        require(!cleaned.startsWith("/")) { "Absolute paths are not allowed: $rawPath" }
        val parts = cleaned.split('/').filter { it.isNotEmpty() && it != "." }
        require(parts.none { it == ".." }) { "Path traversal is not allowed: $rawPath" }
        return parts.joinToString("/")
    }

    fun resolveSafeChild(baseDir: File, relativeEntryPath: String): File {
        val normalized = normalizeRelativePath(relativeEntryPath)
        val canonicalBase = baseDir.canonicalFile
        val target = File(canonicalBase, normalized).canonicalFile
        val basePrefix = if (canonicalBase.path.endsWith(File.separator)) {
            canonicalBase.path
        } else {
            canonicalBase.path + File.separator
        }
        require(target == canonicalBase || target.path.startsWith(basePrefix)) {
            "Resolved path escapes target directory: $relativeEntryPath"
        }
        return target
    }
}
""",
        f"{base}/core/KeyboardShortcutManager.kt": """package com.koto.studio.core

import android.view.KeyEvent

enum class EditorShortcutAction {
    SAVE,
    UNDO,
    REDO,
    FIND,
    GOTO_LINE,
    TOGGLE_COMMENT,
    NEW_TAB,
    CLOSE_TAB
}

object KeyboardShortcutManager {
    fun mapKeyEvent(keyCode: Int, isCtrlPressed: Boolean, isShiftPressed: Boolean): EditorShortcutAction? {
        if (!isCtrlPressed) return null
        return when (keyCode) {
            KeyEvent.KEYCODE_S -> EditorShortcutAction.SAVE
            KeyEvent.KEYCODE_Z -> if (isShiftPressed) EditorShortcutAction.REDO else EditorShortcutAction.UNDO
            KeyEvent.KEYCODE_Y -> EditorShortcutAction.REDO
            KeyEvent.KEYCODE_F -> EditorShortcutAction.FIND
            KeyEvent.KEYCODE_G -> EditorShortcutAction.GOTO_LINE
            KeyEvent.KEYCODE_SLASH -> EditorShortcutAction.TOGGLE_COMMENT
            KeyEvent.KEYCODE_N -> EditorShortcutAction.NEW_TAB
            KeyEvent.KEYCODE_W -> EditorShortcutAction.CLOSE_TAB
            else -> null
        }
    }
}
""",
        f"{base}/core/PerformanceGuard.kt": """package com.koto.studio.core

object PerformanceGuard {
    const val LARGE_FILE_BYTES_THRESHOLD = 512 * 1024L // 512 KB
    const val MAX_DIRECT_OPEN_BYTES = 10 * 1024 * 1024L // 10 MB
    const val MAX_OPEN_LARGE_TABS = 3
    const val SEARCH_MAX_FILE_BYTES = 1 * 1024 * 1024L

    fun isLargeFile(sizeBytes: Long): Boolean = sizeBytes >= LARGE_FILE_BYTES_THRESHOLD
    fun canOpenInEditor(sizeBytes: Long): Boolean = sizeBytes <= MAX_DIRECT_OPEN_BYTES
}
""",
        f"{base}/domain/model/CodeLanguage.kt": """package com.koto.studio.domain.model

enum class CodeLanguage(
    val displayName: String,
    val extensions: Set<String>,
    val lineCommentPrefix: String?,
    val blockCommentPair: Pair<String, String>?,
    val supportsSyntaxHighlighting: Boolean = true,
    val supportsLocalCompilation: Boolean = false
) {
    KOTLIN("Kotlin", setOf("kt", "kts"), "//", "/*" to "*/"),
    JAVA("Java", setOf("java"), "//", "/*" to "*/"),
    PYTHON("Python", setOf("py", "pyw"), "#", null),
    JAVASCRIPT("JavaScript", setOf("js", "mjs", "cjs", "jsx"), "//", "/*" to "*/"),
    TYPESCRIPT("TypeScript", setOf("ts", "mts", "cts", "tsx"), "//", "/*" to "*/"),
    HTML("HTML", setOf("html", "htm"), null, "<!--" to "-->"),
    CSS("CSS", setOf("css", "scss"), null, "/*" to "*/"),
    C("C", setOf("c", "h"), "//", "/*" to "*/"),
    CPP("C++", setOf("cpp", "cc", "cxx", "hpp", "hh", "hxx"), "//", "/*" to "*/"),
    RUST("Rust", setOf("rs"), "//", "/*" to "*/"),
    GO("Go", setOf("go"), "//", "/*" to "*/"),
    PHP("PHP", setOf("php"), "//", "/*" to "*/"),
    SQL("SQL", setOf("sql"), "--", "/*" to "*/"),
    JSON("JSON", setOf("json"), null, null),
    XML("XML", setOf("xml", "svg"), null, "<!--" to "-->"),
    YAML("YAML", setOf("yml", "yaml"), "#", null),
    MARKDOWN("Markdown", setOf("md", "markdown"), null, "<!--" to "-->"),
    GRADLE("Gradle", setOf("gradle"), "//", "/*" to "*/"),
    BASH("Bash", setOf("sh", "bash", "zsh"), "#", null),
    LUA("Lua", setOf("lua"), "--", "--[[" to "]]"),
    DOCKERFILE("Dockerfile", setOf("dockerfile"), "#", null),
    PLAIN_TEXT("Text", setOf("txt", "log"), null, null, supportsSyntaxHighlighting = false)
}
""",
        f"{base}/domain/model/ProjectModels.kt": """package com.koto.studio.domain.model

import kotlinx.serialization.Serializable

@Serializable
enum class ProjectTemplateType(
    val title: String,
    val primaryLanguage: String,
    val description: String,
    val localBuildSupported: Boolean = false
) {
    EMPTY("Пустой проект", "Polyglot", "Чистая папка проекта без шаблонного кода"),
    PYTHON("Python", "Python", "Скрипт main.py и requirements.txt (опционально)"),
    WEB("HTML / CSS / JS", "HTML", "Веб-проект с предпросмотром (опционально)", localBuildSupported = true),
    KOTLIN("Kotlin", "Kotlin", "Исходник Main.kt и Gradle (опционально)"),
    JAVA("Java", "Java", "Класс Main.java и src/ (опционально)"),
    NODE_JS("Node.js", "JavaScript", "package.json и index.js (опционально)"),
    ANDROID_KOTLIN("Android Kotlin", "Kotlin", "Структура Compose-проекта (опционально)"),
    CPP("C++", "C++", "main.cpp и CMakeLists.txt (опционально)"),
    JSON("JSON", "JSON", "data.json и schema.json (опционально)")
}

@Serializable
data class ProjectRecord(
    val id: String,
    val name: String,
    val language: String,
    val locationUri: String,
    val modifiedAtMillis: Long,
    val isFavorite: Boolean = false,
    val templateType: ProjectTemplateType = ProjectTemplateType.EMPTY
)

data class FileNode(
    val id: String,
    val name: String,
    val relativePath: String,
    val isDirectory: Boolean,
    val sizeBytes: Long,
    val lastModifiedMillis: Long,
    val children: List<FileNode> = emptyList()
)

data class FileHistoryEntry(
    val id: Long = 0,
    val projectId: String,
    val relativePath: String,
    val content: String,
    val savedAtMillis: Long,
    val note: String
)

data class UnsavedDraft(
    val fileKey: String,
    val projectId: String,
    val relativePath: String,
    val content: String,
    val updatedAtMillis: Long
)

enum class FileSortMode {
    NAME_ASC,
    NAME_DESC,
    MODIFIED_DESC,
    SIZE_DESC
}
""",
        f"{base}/domain/model/EditorModels.kt": """package com.koto.studio.domain.model

data class EditorTab(
    val id: String,
    val projectId: String,
    val relativePath: String,
    val fileName: String,
    val language: CodeLanguage,
    val content: String,
    val savedContent: String,
    val cursorLine: Int = 1,
    val cursorColumn: Int = 1,
    val scrollOffsetY: Int = 0,
    val isLargeFile: Boolean = false,
    val lastDiskModifiedMillis: Long = 0L,
    val hasExternalConflict: Boolean = false
) {
    val isDirty: Boolean get() = content != savedContent
}

data class FindOptions(
    val query: String,
    val replacement: String = "",
    val caseSensitive: Boolean = false,
    val wholeWord: Boolean = false,
    val useRegex: Boolean = false
)

data class TextMatchRange(
    val start: Int,
    val end: Int,
    val line: Int
)

data class FoldRegion(
    val startLine: Int,
    val endLine: Int,
    val label: String
)

data class SyntaxSpan(
    val start: Int,
    val end: Int,
    val tokenType: SyntaxTokenType
)

enum class SyntaxTokenType {
    KEYWORD,
    TYPE,
    STRING,
    NUMBER,
    COMMENT,
    FUNCTION,
    ANNOTATION,
    OPERATOR,
    TAG,
    ATTRIBUTE,
    PUNCTUATION
}
""",
        f"{base}/domain/model/DiagnosticModels.kt": """package com.koto.studio.domain.model

enum class DiagnosticSeverity {
    ERROR,
    WARNING,
    INFO
}

data class DiagnosticItem(
    val id: String,
    val fileName: String,
    val relativePath: String,
    val line: Int,
    val column: Int,
    val severity: DiagnosticSeverity,
    val message: String,
    val source: String
)

data class JsConsoleMessage(
    val level: String,
    val message: String,
    val line: Int,
    val sourceId: String,
    val timestampMillis: Long = System.currentTimeMillis()
)
""",
        f"{base}/domain/model/SettingsModels.kt": """package com.koto.studio.domain.model

import kotlinx.serialization.Serializable

@Serializable
enum class AppThemeMode(val displayName: String, val description: String) {
    DARK("Koto Graphite", "Фирменная графитовая тема (#111318) со спокойным акцентом"),
    AMOLED("Koto AMOLED", "Глубокий чёрный (#000000) для OLED-экранов"),
    LIGHT("Koto Silver", "Светлая профессиональная тема для яркого освещения"),
    NORD("Nord", "Холодные спокойные арктические оттенки"),
    SYSTEM("Системная", "Автоматически повторяет светлую или тёмную тему Android")
}

@Serializable
enum class AccentColorOption(val displayName: String, val hex: String, val lightHex: String) {
    BLUE("Синий", "#79B8FF", "#0969DA"),
    TEAL("Бирюзовый", "#56D4DD", "#0E7490"),
    GREEN("Зелёный", "#3FB950", "#1A7F37"),
    AMBER("Янтарный", "#E3B341", "#9A6700"),
    SILVER("Серебряный", "#B1BAC4", "#4B5563")
}

@Serializable
enum class UiDensityOption(val displayName: String, val scale: Float) {
    COMPACT("Компактный", 0.92f),
    STANDARD("Стандартный", 1.0f),
    LARGE("Крупный", 1.08f)
}

@Serializable
enum class TerminalColorScheme(val displayName: String) {
    GRAPHITE("Графитовая"),
    HIGH_CONTRAST("Контрастная"),
    LIGHT("Светлая")
}

@Serializable
enum class SyntaxColorScheme(val displayName: String) {
    KOTO_GRAPHITE("Koto Graphite"),
    NORD_SILVER("Nord"),
    MINIMAL_MONO("Koto Silver")
}

@Serializable
enum class EditorFontFamily(val displayName: String) {
    JETBRAINS_MONO("JetBrains Mono (fallback: system mono)"),
    SOURCE_CODE_PRO("Source Code Pro (fallback: system mono)"),
    SYSTEM_MONO("Системный моноширинный")
}

@Serializable
data class StudioSettings(
    val themeMode: AppThemeMode = AppThemeMode.DARK,
    val accentColor: AccentColorOption = AccentColorOption.BLUE,
    val uiDensity: UiDensityOption = UiDensityOption.STANDARD,
    val animationsEnabled: Boolean = true,
    val fontSizeSp: Int = 14,
    val fontFamily: EditorFontFamily = EditorFontFamily.JETBRAINS_MONO,
    val colorScheme: SyntaxColorScheme = SyntaxColorScheme.KOTO_GRAPHITE,
    val pinchZoomEnabled: Boolean = true,
    val tabSize: Int = 4,
    val autoIndent: Boolean = true,
    val autoSave: Boolean = true,
    val autoSaveIntervalSec: Int = 5,
    val wordWrap: Boolean = false,
    val showLineNumbers: Boolean = true,
    val syntaxHighlightingEnabled: Boolean = true,
    val highlightCurrentLine: Boolean = true,
    val autocompleteEnabled: Boolean = true,
    val autoClosePairs: Boolean = true,
    val restoreTabsOnLaunch: Boolean = true,
    val showIndentGuides: Boolean = true,
    val showKeyboardToolbar: Boolean = false,
    val pinKeyboardToolbar: Boolean = false,
    val keyboardSymbolsOrder: String = DEFAULT_KEYBOARD_SYMBOLS,
    val terminalFontSizeSp: Int = 12,
    val terminalColorScheme: TerminalColorScheme = TerminalColorScheme.GRAPHITE,
    val terminalAutoScroll: Boolean = true,
    val terminalClearBeforeRun: Boolean = false,
    val terminalKeepHistory: Boolean = true,
    val terminalAutoOpenOnRun: Boolean = true,
    val autoCollapseConsoleOnIme: Boolean = true,
    val autoCloseDrawerOnSelect: Boolean = true,
    val saveBeforeRun: Boolean = true,
    val defaultRunArgs: String = "",
    val defaultWorkingDir: String = "",
    val highRefreshRateMode: Boolean = true,
    val largeFileThresholdKb: Int = 512,
    val glassOpacity: Float = 0.78f,
    val glassBlurDp: Float = 18f,
    val glassRefractionIntensity: Float = 0.65f,
    val reducedGlassEffects: Boolean = false,
    val showHiddenFiles: Boolean = false,
    val gitAuthorName: String = "Koto Developer",
    val gitAuthorEmail: String = "",
    val lastOpenedProjectId: String = "",
    val lastOpenedFilePath: String = "",
    val autoOpenLastProject: Boolean = false,
    val confirmDeleteToTrash: Boolean = true
) {
    companion object {
        const val DEFAULT_KEYBOARD_SYMBOLS = "Tab,Undo,Redo,←,→,⌫,(,),{,},[,],:,\\\",',_,#"
    }
}
""",
        f"{base}/domain/repository/Repositories.kt": """package com.koto.studio.domain.repository

import com.koto.studio.domain.model.FileHistoryEntry
import com.koto.studio.domain.model.ProjectRecord
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.domain.model.UnsavedDraft
import kotlinx.coroutines.flow.Flow

interface ProjectRepository {
    fun observeProjects(): Flow<List<ProjectRecord>>
    suspend fun getById(id: String): ProjectRecord?
    suspend fun upsert(project: ProjectRecord)
    suspend fun rename(id: String, newName: String)
    suspend fun toggleFavorite(id: String, favorite: Boolean)
    suspend fun removeFromRecents(id: String)
}

interface FileHistoryRepository {
    suspend fun recordSave(entry: FileHistoryEntry)
    suspend fun getHistory(projectId: String, relativePath: String): List<FileHistoryEntry>
    suspend fun saveDraft(draft: UnsavedDraft)
    suspend fun getDrafts(projectId: String): List<UnsavedDraft>
    suspend fun clearDraft(fileKey: String)
}

interface SettingsRepository {
    val settings: Flow<StudioSettings>
    suspend fun update(transform: (StudioSettings) -> StudioSettings)
}
""",
        f"{base}/data/local/Entities.kt": """package com.koto.studio.data.local

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "projects")
data class ProjectEntity(
    @PrimaryKey val id: String,
    val name: String,
    val language: String,
    val locationUri: String,
    val modifiedAtMillis: Long,
    val isFavorite: Boolean,
    val templateType: String
)

@Entity(tableName = "file_history")
data class FileHistoryEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val projectId: String,
    val relativePath: String,
    val content: String,
    val savedAtMillis: Long,
    val note: String
)

@Entity(tableName = "unsaved_drafts")
data class UnsavedDraftEntity(
    @PrimaryKey val fileKey: String,
    val projectId: String,
    val relativePath: String,
    val content: String,
    val updatedAtMillis: Long
)
""",
        f"{base}/data/local/Daos.kt": """package com.koto.studio.data.local

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import kotlinx.coroutines.flow.Flow

@Dao
interface ProjectDao {
    @Query("SELECT * FROM projects ORDER BY isFavorite DESC, modifiedAtMillis DESC")
    fun observeAll(): Flow<List<ProjectEntity>>

    @Query("SELECT * FROM projects WHERE id = :id LIMIT 1")
    suspend fun findById(id: String): ProjectEntity?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsert(entity: ProjectEntity)

    @Query("UPDATE projects SET name = :name WHERE id = :id")
    suspend fun rename(id: String, name: String)

    @Query("UPDATE projects SET isFavorite = :favorite WHERE id = :id")
    suspend fun setFavorite(id: String, favorite: Boolean)

    @Query("DELETE FROM projects WHERE id = :id")
    suspend fun deleteById(id: String)
}

@Dao
interface FileHistoryDao {
    @Insert
    suspend fun insert(entity: FileHistoryEntity)

    @Query(
        "SELECT * FROM file_history WHERE projectId = :projectId AND relativePath = :path " +
            "ORDER BY savedAtMillis DESC LIMIT 30"
    )
    suspend fun getForFile(projectId: String, path: String): List<FileHistoryEntity>
}

@Dao
interface UnsavedDraftDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsert(entity: UnsavedDraftEntity)

    @Query("SELECT * FROM unsaved_drafts WHERE projectId = :projectId")
    suspend fun getForProject(projectId: String): List<UnsavedDraftEntity>

    @Query("DELETE FROM unsaved_drafts WHERE fileKey = :fileKey")
    suspend fun deleteByKey(fileKey: String)
}
""",
        f"{base}/data/local/KotoDatabase.kt": """package com.koto.studio.data.local

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase

@Database(
    entities = [ProjectEntity::class, FileHistoryEntity::class, UnsavedDraftEntity::class],
    version = 1,
    exportSchema = false
)
abstract class KotoDatabase : RoomDatabase() {
    abstract fun projectDao(): ProjectDao
    abstract fun fileHistoryDao(): FileHistoryDao
    abstract fun unsavedDraftDao(): UnsavedDraftDao

    companion object {
        fun create(context: Context): KotoDatabase =
            Room.databaseBuilder(
                context.applicationContext,
                KotoDatabase::class.java,
                "koto_studio.db"
            ).fallbackToDestructiveMigration().build()
    }
}
""",
        f"{base}/data/local/SettingsDataStore.kt": """package com.koto.studio.data.local

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.floatPreferencesKey
import androidx.datastore.preferences.core.intPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import com.koto.studio.domain.model.AccentColorOption
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.EditorFontFamily
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.domain.model.SyntaxColorScheme
import com.koto.studio.domain.model.TerminalColorScheme
import com.koto.studio.domain.model.UiDensityOption
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map

private val Context.kotoSettingsDataStore: DataStore<Preferences> by preferencesDataStore(
    name = "koto_studio_settings"
)

class SettingsDataStore(private val context: Context) {
    private object Keys {
        val THEME = stringPreferencesKey("theme_mode")
        val ACCENT = stringPreferencesKey("accent_color")
        val UI_DENSITY = stringPreferencesKey("ui_density")
        val ANIMATIONS = booleanPreferencesKey("animations_enabled")
        val FONT_SIZE = intPreferencesKey("font_size_sp")
        val FONT_FAMILY = stringPreferencesKey("font_family")
        val COLOR_SCHEME = stringPreferencesKey("color_scheme")
        val PINCH_ZOOM = booleanPreferencesKey("pinch_zoom_enabled")
        val TAB_SIZE = intPreferencesKey("tab_size")
        val AUTO_INDENT = booleanPreferencesKey("auto_indent")
        val AUTO_SAVE = booleanPreferencesKey("auto_save")
        val AUTO_SAVE_SEC = intPreferencesKey("auto_save_interval_sec")
        val WORD_WRAP = booleanPreferencesKey("word_wrap")
        val LINE_NUMBERS = booleanPreferencesKey("show_line_numbers")
        val SYNTAX_HL = booleanPreferencesKey("syntax_highlighting_enabled")
        val HIGHLIGHT_LINE = booleanPreferencesKey("highlight_current_line")
        val AUTOCOMPLETE = booleanPreferencesKey("autocomplete_enabled")
        val AUTO_CLOSE_PAIRS = booleanPreferencesKey("auto_close_pairs")
        val RESTORE_TABS = booleanPreferencesKey("restore_tabs")
        val INDENT_GUIDES = booleanPreferencesKey("show_indent_guides")
        val SHOW_KB_BAR = booleanPreferencesKey("show_keyboard_toolbar")
        val PIN_KB_BAR = booleanPreferencesKey("pin_keyboard_toolbar")
        val KB_SYMBOLS = stringPreferencesKey("keyboard_symbols_order")
        val TERM_FONT = intPreferencesKey("terminal_font_size_sp")
        val TERM_SCHEME = stringPreferencesKey("terminal_color_scheme")
        val TERM_AUTO_SCROLL = booleanPreferencesKey("terminal_auto_scroll")
        val TERM_CLEAR_ON_RUN = booleanPreferencesKey("terminal_clear_before_run")
        val TERM_KEEP_HISTORY = booleanPreferencesKey("terminal_keep_history")
        val TERM_AUTO_OPEN = booleanPreferencesKey("terminal_auto_open_on_run")
        val AUTO_COLLAPSE_IME = booleanPreferencesKey("auto_collapse_console_on_ime")
        val AUTO_CLOSE_DRAWER = booleanPreferencesKey("auto_close_drawer_on_select")
        val SAVE_BEFORE_RUN = booleanPreferencesKey("save_before_run")
        val DEFAULT_RUN_ARGS = stringPreferencesKey("default_run_args")
        val DEFAULT_WORK_DIR = stringPreferencesKey("default_working_dir")
        val HIGH_REFRESH = booleanPreferencesKey("high_refresh_rate_mode")
        val LARGE_THRESHOLD_KB = intPreferencesKey("large_file_threshold_kb")
        val GLASS_OPACITY = floatPreferencesKey("glass_opacity")
        val GLASS_BLUR = floatPreferencesKey("glass_blur_dp")
        val GLASS_REFRACTION = floatPreferencesKey("glass_refraction")
        val REDUCED_GLASS = booleanPreferencesKey("reduced_glass_effects")
        val SHOW_HIDDEN = booleanPreferencesKey("show_hidden_files")
        val GIT_AUTHOR_NAME = stringPreferencesKey("git_author_name")
        val GIT_AUTHOR_EMAIL = stringPreferencesKey("git_author_email")
        val LAST_PROJECT_ID = stringPreferencesKey("last_opened_project_id")
        val LAST_FILE_PATH = stringPreferencesKey("last_opened_file_path")
        val AUTO_OPEN_LAST = booleanPreferencesKey("auto_open_last_project")
        val CONFIRM_TRASH = booleanPreferencesKey("confirm_delete_to_trash")
    }

    val settingsFlow: Flow<StudioSettings> = context.kotoSettingsDataStore.data.map { prefs ->
        StudioSettings(
            themeMode = prefs[Keys.THEME]?.let { runCatching { AppThemeMode.valueOf(it) }.getOrNull() }
                ?: AppThemeMode.DARK,
            accentColor = prefs[Keys.ACCENT]?.let { runCatching { AccentColorOption.valueOf(it) }.getOrNull() }
                ?: AccentColorOption.BLUE,
            uiDensity = prefs[Keys.UI_DENSITY]?.let { runCatching { UiDensityOption.valueOf(it) }.getOrNull() }
                ?: UiDensityOption.STANDARD,
            animationsEnabled = prefs[Keys.ANIMATIONS] ?: true,
            fontSizeSp = (prefs[Keys.FONT_SIZE] ?: 14).coerceIn(10, 28),
            fontFamily = prefs[Keys.FONT_FAMILY]?.let { runCatching { EditorFontFamily.valueOf(it) }.getOrNull() }
                ?: EditorFontFamily.JETBRAINS_MONO,
            colorScheme = prefs[Keys.COLOR_SCHEME]?.let { runCatching { SyntaxColorScheme.valueOf(it) }.getOrNull() }
                ?: SyntaxColorScheme.KOTO_GRAPHITE,
            pinchZoomEnabled = prefs[Keys.PINCH_ZOOM] ?: true,
            tabSize = (prefs[Keys.TAB_SIZE] ?: 4).coerceIn(2, 8),
            autoIndent = prefs[Keys.AUTO_INDENT] ?: true,
            autoSave = prefs[Keys.AUTO_SAVE] ?: true,
            autoSaveIntervalSec = (prefs[Keys.AUTO_SAVE_SEC] ?: 5).coerceIn(1, 60),
            wordWrap = prefs[Keys.WORD_WRAP] ?: false,
            showLineNumbers = prefs[Keys.LINE_NUMBERS] ?: true,
            syntaxHighlightingEnabled = prefs[Keys.SYNTAX_HL] ?: true,
            highlightCurrentLine = prefs[Keys.HIGHLIGHT_LINE] ?: true,
            autocompleteEnabled = prefs[Keys.AUTOCOMPLETE] ?: true,
            autoClosePairs = prefs[Keys.AUTO_CLOSE_PAIRS] ?: true,
            restoreTabsOnLaunch = prefs[Keys.RESTORE_TABS] ?: true,
            showIndentGuides = prefs[Keys.INDENT_GUIDES] ?: true,
            showKeyboardToolbar = prefs[Keys.SHOW_KB_BAR] ?: false,
            pinKeyboardToolbar = prefs[Keys.PIN_KB_BAR] ?: false,
            keyboardSymbolsOrder = prefs[Keys.KB_SYMBOLS]?.takeIf { it.isNotBlank() }
                ?: StudioSettings.DEFAULT_KEYBOARD_SYMBOLS,
            terminalFontSizeSp = (prefs[Keys.TERM_FONT] ?: 12).coerceIn(9, 20),
            terminalColorScheme = prefs[Keys.TERM_SCHEME]?.let { runCatching { TerminalColorScheme.valueOf(it) }.getOrNull() }
                ?: TerminalColorScheme.GRAPHITE,
            terminalAutoScroll = prefs[Keys.TERM_AUTO_SCROLL] ?: true,
            terminalClearBeforeRun = prefs[Keys.TERM_CLEAR_ON_RUN] ?: false,
            terminalKeepHistory = prefs[Keys.TERM_KEEP_HISTORY] ?: true,
            terminalAutoOpenOnRun = prefs[Keys.TERM_AUTO_OPEN] ?: true,
            autoCollapseConsoleOnIme = prefs[Keys.AUTO_COLLAPSE_IME] ?: true,
            autoCloseDrawerOnSelect = prefs[Keys.AUTO_CLOSE_DRAWER] ?: true,
            saveBeforeRun = prefs[Keys.SAVE_BEFORE_RUN] ?: true,
            defaultRunArgs = prefs[Keys.DEFAULT_RUN_ARGS].orEmpty(),
            defaultWorkingDir = prefs[Keys.DEFAULT_WORK_DIR].orEmpty(),
            highRefreshRateMode = prefs[Keys.HIGH_REFRESH] ?: true,
            largeFileThresholdKb = (prefs[Keys.LARGE_THRESHOLD_KB] ?: 512).coerceIn(128, 4096),
            glassOpacity = (prefs[Keys.GLASS_OPACITY] ?: 0.78f).coerceIn(0.45f, 0.96f),
            glassBlurDp = (prefs[Keys.GLASS_BLUR] ?: 18f).coerceIn(0f, 30f),
            glassRefractionIntensity = (prefs[Keys.GLASS_REFRACTION] ?: 0.65f).coerceIn(0f, 1f),
            reducedGlassEffects = prefs[Keys.REDUCED_GLASS] ?: false,
            showHiddenFiles = prefs[Keys.SHOW_HIDDEN] ?: false,
            gitAuthorName = prefs[Keys.GIT_AUTHOR_NAME]?.takeIf { it.isNotBlank() } ?: "Koto Developer",
            gitAuthorEmail = prefs[Keys.GIT_AUTHOR_EMAIL].orEmpty(),
            lastOpenedProjectId = prefs[Keys.LAST_PROJECT_ID].orEmpty(),
            lastOpenedFilePath = prefs[Keys.LAST_FILE_PATH].orEmpty(),
            autoOpenLastProject = prefs[Keys.AUTO_OPEN_LAST] ?: false,
            confirmDeleteToTrash = prefs[Keys.CONFIRM_TRASH] ?: true
        )
    }

    suspend fun save(settings: StudioSettings) {
        context.kotoSettingsDataStore.edit { prefs ->
            prefs[Keys.THEME] = settings.themeMode.name
            prefs[Keys.ACCENT] = settings.accentColor.name
            prefs[Keys.UI_DENSITY] = settings.uiDensity.name
            prefs[Keys.ANIMATIONS] = settings.animationsEnabled
            prefs[Keys.FONT_SIZE] = settings.fontSizeSp.coerceIn(10, 28)
            prefs[Keys.FONT_FAMILY] = settings.fontFamily.name
            prefs[Keys.COLOR_SCHEME] = settings.colorScheme.name
            prefs[Keys.PINCH_ZOOM] = settings.pinchZoomEnabled
            prefs[Keys.TAB_SIZE] = settings.tabSize.coerceIn(2, 8)
            prefs[Keys.AUTO_INDENT] = settings.autoIndent
            prefs[Keys.AUTO_SAVE] = settings.autoSave
            prefs[Keys.AUTO_SAVE_SEC] = settings.autoSaveIntervalSec.coerceIn(1, 60)
            prefs[Keys.WORD_WRAP] = settings.wordWrap
            prefs[Keys.LINE_NUMBERS] = settings.showLineNumbers
            prefs[Keys.SYNTAX_HL] = settings.syntaxHighlightingEnabled
            prefs[Keys.HIGHLIGHT_LINE] = settings.highlightCurrentLine
            prefs[Keys.AUTOCOMPLETE] = settings.autocompleteEnabled
            prefs[Keys.AUTO_CLOSE_PAIRS] = settings.autoClosePairs
            prefs[Keys.RESTORE_TABS] = settings.restoreTabsOnLaunch
            prefs[Keys.INDENT_GUIDES] = settings.showIndentGuides
            prefs[Keys.SHOW_KB_BAR] = settings.showKeyboardToolbar
            prefs[Keys.PIN_KB_BAR] = settings.pinKeyboardToolbar
            prefs[Keys.KB_SYMBOLS] = settings.keyboardSymbolsOrder
            prefs[Keys.TERM_FONT] = settings.terminalFontSizeSp.coerceIn(9, 20)
            prefs[Keys.TERM_SCHEME] = settings.terminalColorScheme.name
            prefs[Keys.TERM_AUTO_SCROLL] = settings.terminalAutoScroll
            prefs[Keys.TERM_CLEAR_ON_RUN] = settings.terminalClearBeforeRun
            prefs[Keys.TERM_KEEP_HISTORY] = settings.terminalKeepHistory
            prefs[Keys.TERM_AUTO_OPEN] = settings.terminalAutoOpenOnRun
            prefs[Keys.AUTO_COLLAPSE_IME] = settings.autoCollapseConsoleOnIme
            prefs[Keys.AUTO_CLOSE_DRAWER] = settings.autoCloseDrawerOnSelect
            prefs[Keys.SAVE_BEFORE_RUN] = settings.saveBeforeRun
            prefs[Keys.DEFAULT_RUN_ARGS] = settings.defaultRunArgs
            prefs[Keys.DEFAULT_WORK_DIR] = settings.defaultWorkingDir
            prefs[Keys.HIGH_REFRESH] = settings.highRefreshRateMode
            prefs[Keys.LARGE_THRESHOLD_KB] = settings.largeFileThresholdKb.coerceIn(128, 4096)
            prefs[Keys.GLASS_OPACITY] = settings.glassOpacity.coerceIn(0.45f, 0.96f)
            prefs[Keys.GLASS_BLUR] = settings.glassBlurDp.coerceIn(0f, 30f)
            prefs[Keys.GLASS_REFRACTION] = settings.glassRefractionIntensity.coerceIn(0f, 1f)
            prefs[Keys.REDUCED_GLASS] = settings.reducedGlassEffects
            prefs[Keys.SHOW_HIDDEN] = settings.showHiddenFiles
            prefs[Keys.GIT_AUTHOR_NAME] = settings.gitAuthorName
            prefs[Keys.GIT_AUTHOR_EMAIL] = settings.gitAuthorEmail
            prefs[Keys.LAST_PROJECT_ID] = settings.lastOpenedProjectId
            prefs[Keys.LAST_FILE_PATH] = settings.lastOpenedFilePath
            prefs[Keys.AUTO_OPEN_LAST] = settings.autoOpenLastProject
            prefs[Keys.CONFIRM_TRASH] = settings.confirmDeleteToTrash
        }
    }
}
""",
        f"{base}/data/repository/ProjectRepositoryImpl.kt": """package com.koto.studio.data.repository

import com.koto.studio.data.local.ProjectDao
import com.koto.studio.data.local.ProjectEntity
import com.koto.studio.domain.model.ProjectRecord
import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.domain.repository.ProjectRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map

class ProjectRepositoryImpl(
    private val dao: ProjectDao
) : ProjectRepository {

    override fun observeProjects(): Flow<List<ProjectRecord>> =
        dao.observeAll().map { list -> list.map { it.toDomain() } }

    override suspend fun getById(id: String): ProjectRecord? = dao.findById(id)?.toDomain()

    override suspend fun upsert(project: ProjectRecord) {
        dao.upsert(project.toEntity())
    }

    override suspend fun rename(id: String, newName: String) {
        dao.rename(id, newName.trim())
    }

    override suspend fun toggleFavorite(id: String, favorite: Boolean) {
        dao.setFavorite(id, favorite)
    }

    override suspend fun removeFromRecents(id: String) {
        dao.deleteById(id)
    }

    private fun ProjectEntity.toDomain() = ProjectRecord(
        id = id,
        name = name,
        language = language,
        locationUri = locationUri,
        modifiedAtMillis = modifiedAtMillis,
        isFavorite = isFavorite,
        templateType = runCatching { ProjectTemplateType.valueOf(templateType) }
            .getOrDefault(ProjectTemplateType.EMPTY)
    )

    private fun ProjectRecord.toEntity() = ProjectEntity(
        id = id,
        name = name,
        language = language,
        locationUri = locationUri,
        modifiedAtMillis = modifiedAtMillis,
        isFavorite = isFavorite,
        templateType = templateType.name
    )
}
""",
        f"{base}/data/repository/FileHistoryRepositoryImpl.kt": """package com.koto.studio.data.repository

import com.koto.studio.data.local.FileHistoryDao
import com.koto.studio.data.local.FileHistoryEntity
import com.koto.studio.data.local.UnsavedDraftDao
import com.koto.studio.data.local.UnsavedDraftEntity
import com.koto.studio.domain.model.FileHistoryEntry
import com.koto.studio.domain.model.UnsavedDraft
import com.koto.studio.domain.repository.FileHistoryRepository

class FileHistoryRepositoryImpl(
    private val historyDao: FileHistoryDao,
    private val draftDao: UnsavedDraftDao
) : FileHistoryRepository {

    override suspend fun recordSave(entry: FileHistoryEntry) {
        historyDao.insert(
            FileHistoryEntity(
                projectId = entry.projectId,
                relativePath = entry.relativePath,
                content = entry.content,
                savedAtMillis = entry.savedAtMillis,
                note = entry.note
            )
        )
    }

    override suspend fun getHistory(projectId: String, relativePath: String): List<FileHistoryEntry> =
        historyDao.getForFile(projectId, relativePath).map {
            FileHistoryEntry(it.id, it.projectId, it.relativePath, it.content, it.savedAtMillis, it.note)
        }

    override suspend fun saveDraft(draft: UnsavedDraft) {
        draftDao.upsert(
            UnsavedDraftEntity(
                fileKey = draft.fileKey,
                projectId = draft.projectId,
                relativePath = draft.relativePath,
                content = draft.content,
                updatedAtMillis = draft.updatedAtMillis
            )
        )
    }

    override suspend fun getDrafts(projectId: String): List<UnsavedDraft> =
        draftDao.getForProject(projectId).map {
            UnsavedDraft(it.fileKey, it.projectId, it.relativePath, it.content, it.updatedAtMillis)
        }

    override suspend fun clearDraft(fileKey: String) {
        draftDao.deleteByKey(fileKey)
    }
}
""",
        f"{base}/data/repository/SettingsRepositoryImpl.kt": """package com.koto.studio.data.repository

import com.koto.studio.data.local.SettingsDataStore
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.domain.repository.SettingsRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.first

class SettingsRepositoryImpl(
    private val dataStore: SettingsDataStore
) : SettingsRepository {
    override val settings: Flow<StudioSettings> = dataStore.settingsFlow

    override suspend fun update(transform: (StudioSettings) -> StudioSettings) {
        val next = transform(dataStore.settingsFlow.first())
        dataStore.save(next)
    }
}
""",
        f"{base}/editor/LanguageDetector.kt": """package com.koto.studio.editor

import com.koto.studio.domain.model.CodeLanguage

object LanguageDetector {
    fun detectFromFileName(fileName: String): CodeLanguage {
        val lower = fileName.trim().lowercase()
        if (lower == "dockerfile" || lower.endsWith(".dockerfile") || lower.startsWith("dockerfile.")) return CodeLanguage.DOCKERFILE
        if (lower == "makefile") return CodeLanguage.BASH
        if (lower.endsWith(".gradle.kts")) return CodeLanguage.KOTLIN
        val dotIndex = lower.lastIndexOf('.')
        if (dotIndex < 0 || dotIndex == lower.lastIndex) return CodeLanguage.PLAIN_TEXT
        val ext = lower.substring(dotIndex + 1)
        return CodeLanguage.entries.firstOrNull { ext in it.extensions } ?: CodeLanguage.PLAIN_TEXT
    }
}
""",
        f"{base}/editor/KotoSyntaxTokenizer.kt": """package com.koto.studio.editor

import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.SyntaxSpan
import com.koto.studio.domain.model.SyntaxTokenType

/**
 * Pure Kotlin tokenizer used for syntax highlighting across all 19 languages.
 * Runs asynchronously on Dispatchers.Default and never blocks the UI thread.
 */
object KotoSyntaxTokenizer {
    private val KEYWORDS_MAP: Map<CodeLanguage, Set<String>> = mapOf(
        CodeLanguage.KOTLIN to setOf(
            "package", "import", "class", "interface", "object", "fun", "val", "var", "if", "else",
            "when", "for", "while", "do", "return", "break", "continue", "data", "sealed", "enum",
            "override", "private", "public", "protected", "internal", "suspend", "inline", "companion",
            "true", "false", "null", "try", "catch", "finally", "throw", "in", "is", "as", "by"
        ),
        CodeLanguage.JAVA to setOf(
            "package", "import", "class", "interface", "enum", "public", "private", "protected",
            "static", "final", "void", "return", "if", "else", "switch", "case", "for", "while",
            "new", "try", "catch", "finally", "throw", "extends", "implements", "true", "false", "null"
        ),
        CodeLanguage.PYTHON to setOf(
            "def", "class", "import", "from", "as", "if", "elif", "else", "for", "while", "return",
            "try", "except", "finally", "with", "yield", "lambda", "pass", "break", "continue",
            "True", "False", "None", "and", "or", "not", "in", "is", "async", "await"
        ),
        CodeLanguage.JAVASCRIPT to setOf(
            "const", "let", "var", "function", "return", "if", "else", "for", "while", "switch",
            "case", "break", "continue", "class", "extends", "import", "export", "from", "default",
            "async", "await", "try", "catch", "finally", "throw", "new", "true", "false", "null", "undefined"
        ),
        CodeLanguage.TYPESCRIPT to setOf(
            "const", "let", "var", "function", "return", "if", "else", "for", "while", "interface",
            "type", "enum", "class", "extends", "implements", "import", "export", "from", "default",
            "async", "await", "try", "catch", "finally", "throw", "new", "true", "false", "null", "readonly"
        ),
        CodeLanguage.RUST to setOf(
            "fn", "let", "mut", "struct", "enum", "impl", "trait", "pub", "use", "mod", "match",
            "if", "else", "for", "while", "loop", "return", "async", "await", "where", "true", "false"
        ),
        CodeLanguage.GO to setOf(
            "package", "import", "func", "type", "struct", "interface", "var", "const", "if", "else",
            "for", "range", "switch", "case", "return", "defer", "go", "chan", "select", "true", "false", "nil"
        ),
        CodeLanguage.C to setOf(
            "int", "char", "float", "double", "void", "struct", "typedef", "const", "static", "if",
            "else", "for", "while", "switch", "case", "return", "break", "continue", "sizeof", "NULL"
        ),
        CodeLanguage.CPP to setOf(
            "int", "char", "float", "double", "bool", "void", "auto", "class", "struct", "namespace",
            "using", "template", "typename", "const", "constexpr", "static", "virtual", "override",
            "if", "else", "for", "while", "return", "new", "delete", "nullptr", "true", "false"
        ),
        CodeLanguage.PHP to setOf(
            "php", "function", "class", "public", "private", "protected", "return", "if", "else",
            "foreach", "for", "while", "use", "namespace", "new", "echo", "true", "false", "null"
        ),
        CodeLanguage.SQL to setOf(
            "SELECT", "FROM", "WHERE", "INSERT", "INTO", "VALUES", "UPDATE", "SET", "DELETE",
            "CREATE", "TABLE", "PRIMARY", "KEY", "JOIN", "LEFT", "INNER", "ON", "ORDER", "BY",
            "GROUP", "LIMIT", "AS", "AND", "OR", "NOT", "NULL", "select", "from", "where"
        ),
        CodeLanguage.BASH to setOf(
            "if", "then", "elif", "else", "fi", "for", "in", "do", "done", "while", "case", "esac",
            "function", "export", "local", "echo", "exit", "return", "set", "cd", "mkdir", "chmod"
        ),
        CodeLanguage.GRADLE to setOf(
            "plugins", "android", "defaultConfig", "buildTypes", "dependencies", "implementation",
            "testImplementation", "repositories", "mavenCentral", "google", "id", "version", "apply"
        )
    )

    private val IDENT_REGEX = Regex("\\\\b[A-Za-z_][A-Za-z0-9_]*\\\\b")
    private val NUMBER_REGEX = Regex("\\\\b\\\\d+(?:\\\\.\\\\d+)?[fFLu]?\\\\b")
    private val STRING_REGEX = Regex("\\\"(?:\\\\\\\\.|[^\\\"\\\\\\\\])*\\\"|'(?:\\\\\\\\.|[^'\\\\\\\\])*'")
    private val LINE_COMMENT_REGEX = Regex("(//|#|--).*")
    private val ANNOTATION_REGEX = Regex("@[A-Za-z_][A-Za-z0-9_]*")

    fun tokenize(code: String, language: CodeLanguage): List<SyntaxSpan> {
        if (!language.supportsSyntaxHighlighting || code.isEmpty()) return emptyList()
        val spans = mutableListOf<SyntaxSpan>()
        val keywords = KEYWORDS_MAP[language].orEmpty()

        val lines = code.split('\\n')
        var offset = 0
        for (line in lines) {
            val commentPrefix = language.lineCommentPrefix
            val commentMatch = if (commentPrefix != null) {
                val idx = line.indexOf(commentPrefix)
                if (idx >= 0) idx else -1
            } else -1

            val activeSegment = if (commentMatch >= 0) line.substring(0, commentMatch) else line
            if (commentMatch >= 0) {
                spans.add(SyntaxSpan(offset + commentMatch, offset + line.length, SyntaxTokenType.COMMENT))
            } else if (language == CodeLanguage.XML || language == CodeLanguage.HTML) {
                Regex("<!--.*?-->").findAll(line).forEach {
                    spans.add(SyntaxSpan(offset + it.range.first, offset + it.range.last + 1, SyntaxTokenType.COMMENT))
                }
            }

            STRING_REGEX.findAll(activeSegment).forEach {
                spans.add(SyntaxSpan(offset + it.range.first, offset + it.range.last + 1, SyntaxTokenType.STRING))
            }
            ANNOTATION_REGEX.findAll(activeSegment).forEach {
                spans.add(SyntaxSpan(offset + it.range.first, offset + it.range.last + 1, SyntaxTokenType.ANNOTATION))
            }
            NUMBER_REGEX.findAll(activeSegment).forEach {
                spans.add(SyntaxSpan(offset + it.range.first, offset + it.range.last + 1, SyntaxTokenType.NUMBER))
            }
            if (keywords.isNotEmpty()) {
                IDENT_REGEX.findAll(activeSegment).forEach { match ->
                    if (match.value in keywords) {
                        spans.add(SyntaxSpan(offset + match.range.first, offset + match.range.last + 1, SyntaxTokenType.KEYWORD))
                    } else if (match.value.first().isUpperCase() && match.value.length > 1) {
                        spans.add(SyntaxSpan(offset + match.range.first, offset + match.range.last + 1, SyntaxTokenType.TYPE))
                    }
                }
            }
            if (language == CodeLanguage.HTML || language == CodeLanguage.XML) {
                Regex("</?[A-Za-z][A-Za-z0-9:_-]*").findAll(activeSegment).forEach {
                    spans.add(SyntaxSpan(offset + it.range.first, offset + it.range.last + 1, SyntaxTokenType.TAG))
                }
            }
            if (language == CodeLanguage.MARKDOWN && line.trimStart().startsWith("#")) {
                spans.add(SyntaxSpan(offset, offset + line.length, SyntaxTokenType.KEYWORD))
            }
            offset += line.length + 1
        }
        return spans.sortedBy { it.start }
    }
}
""",
        f"{base}/editor/BracketMatcher.kt": """package com.koto.studio.editor

object BracketMatcher {
    private val PAIRS = mapOf('(' to ')', '{' to '}', '[' to ']')
    private val REVERSE = PAIRS.entries.associate { (k, v) -> v to k }

    fun findMatchingBracket(text: String, cursorIndex: Int): Pair<Int, Int>? {
        if (text.isEmpty()) return null
        val checkIndex = when {
            cursorIndex in text.indices && (text[cursorIndex] in PAIRS || text[cursorIndex] in REVERSE) -> cursorIndex
            cursorIndex - 1 in text.indices && (text[cursorIndex - 1] in PAIRS || text[cursorIndex - 1] in REVERSE) -> cursorIndex - 1
            else -> return null
        }
        val ch = text[checkIndex]
        if (ch in PAIRS) {
            val close = PAIRS.getValue(ch)
            var depth = 0
            for (i in checkIndex until text.length) {
                when (text[i]) {
                    ch -> depth++
                    close -> {
                        depth--
                        if (depth == 0) return checkIndex to i
                    }
                }
            }
        } else if (ch in REVERSE) {
            val open = REVERSE.getValue(ch)
            var depth = 0
            for (i in checkIndex downTo 0) {
                when (text[i]) {
                    ch -> depth++
                    open -> {
                        depth--
                        if (depth == 0) return i to checkIndex
                    }
                }
            }
        }
        return null
    }
}
""",
        f"{base}/editor/CodeFoldingEngine.kt": """package com.koto.studio.editor

import com.koto.studio.domain.model.FoldRegion

object CodeFoldingEngine {
    fun detectBraceRegions(text: String): List<FoldRegion> {
        val lines = text.split('\\n')
        val stack = ArrayDeque<Pair<Int, String>>()
        val regions = mutableListOf<FoldRegion>()
        lines.forEachIndexed { index, raw ->
            val lineNumber = index + 1
            val trimmed = raw.trim()
            if (trimmed.contains('{') && !trimmed.contains('}')) {
                stack.addLast(lineNumber to trimmed.take(40))
            } else if (trimmed.contains('}') && !trimmed.contains('{')) {
                val open = stack.removeLastOrNull()
                if (open != null && lineNumber > open.first + 1) {
                    regions.add(FoldRegion(open.first, lineNumber, open.second))
                }
            }
        }
        return regions.sortedBy { it.startLine }
    }
}
""",
        f"{base}/editor/AutoEditEngine.kt": """package com.koto.studio.editor

object AutoEditEngine {
    private val AUTO_CLOSE_MAP = mapOf(
        '(' to ')',
        '{' to '}',
        '[' to ']',
        '"' to '"',
        '\\'' to '\\'',
        '`' to '`'
    )

    fun closingCharFor(typed: Char): Char? = AUTO_CLOSE_MAP[typed]

    fun computeNewLineIndent(currentLine: String, tabSize: Int, autoIndent: Boolean): String {
        if (!autoIndent) return ""
        val baseIndent = currentLine.takeWhile { it == ' ' || it == '\\t' }
        val trimmed = currentLine.trimEnd()
        val opensBlock = trimmed.endsWith('{') || trimmed.endsWith(':') || trimmed.endsWith('(')
        return if (opensBlock) baseIndent + " ".repeat(tabSize) else baseIndent
    }
}
""",
        f"{base}/editor/CommentToggler.kt": """package com.koto.studio.editor

import com.koto.studio.domain.model.CodeLanguage

object CommentToggler {
    fun toggleLines(text: String, startLine: Int, endLine: Int, language: CodeLanguage): String {
        val prefix = language.lineCommentPrefix ?: return text
        val lines = text.split('\\n').toMutableList()
        val safeStart = (startLine - 1).coerceIn(0, lines.lastIndex)
        val safeEnd = (endLine - 1).coerceIn(safeStart, lines.lastIndex)
        val targetSlice = lines.subList(safeStart, safeEnd + 1)
        val shouldUncomment = targetSlice.filter { it.isNotBlank() }.all { it.trimStart().startsWith(prefix) }

        for (i in safeStart..safeEnd) {
            val line = lines[i]
            if (line.isBlank()) continue
            lines[i] = if (shouldUncomment) {
                val idx = line.indexOf(prefix)
                if (idx >= 0) {
                    val after = line.substring(idx + prefix.length).removePrefix(" ")
                    line.substring(0, idx) + after
                } else line
            } else {
                val indent = line.takeWhile { it == ' ' || it == '\\t' }
                "$indent$prefix ${line.substring(indent.length)}"
            }
        }
        return lines.joinToString("\\n")
    }
}
""",
        f"{base}/editor/FindReplaceEngine.kt": """package com.koto.studio.editor

import com.koto.studio.domain.model.FindOptions
import com.koto.studio.domain.model.TextMatchRange

object FindReplaceEngine {
    fun findAll(text: String, options: FindOptions): List<TextMatchRange> {
        if (options.query.isEmpty()) return emptyList()
        val regex = buildRegex(options) ?: return emptyList()
        return regex.findAll(text).map { match ->
            val line = text.substring(0, match.range.first).count { it == '\\n' } + 1
            TextMatchRange(start = match.range.first, end = match.range.last + 1, line = line)
        }.toList()
    }

    fun replaceAll(text: String, options: FindOptions): Pair<String, Int> {
        if (options.query.isEmpty()) return text to 0
        val regex = buildRegex(options) ?: return text to 0
        var count = 0
        val updated = regex.replace(text) {
            count++
            if (options.useRegex) options.replacement else Regex.escapeReplacement(options.replacement)
        }
        return updated to count
    }

    private fun buildRegex(options: FindOptions): Regex? = runCatching {
        val pattern = when {
            options.useRegex -> options.query
            options.wholeWord -> "\\\\b${Regex.escape(options.query)}\\\\b"
            else -> Regex.escape(options.query)
        }
        val regexOpts = if (options.caseSensitive) emptySet() else setOf(RegexOption.IGNORE_CASE)
        Regex(pattern, regexOpts)
    }.getOrNull()
}
""",
        f"{base}/editor/UndoRedoStack.kt": """package com.koto.studio.editor

class UndoRedoStack(private val maxHistory: Int = 150) {
    private val undoDeque = ArrayDeque<String>()
    private val redoDeque = ArrayDeque<String>()

    val canUndo: Boolean get() = undoDeque.isNotEmpty()
    val canRedo: Boolean get() = redoDeque.isNotEmpty()

    fun pushSnapshot(previousState: String) {
        if (undoDeque.lastOrNull() == previousState) return
        if (undoDeque.size >= maxHistory) undoDeque.removeFirst()
        undoDeque.addLast(previousState)
        redoDeque.clear()
    }

    fun undo(currentState: String): String? {
        val prev = undoDeque.removeLastOrNull() ?: return null
        redoDeque.addLast(currentState)
        return prev
    }

    fun redo(currentState: String): String? {
        val next = redoDeque.removeLastOrNull() ?: return null
        undoDeque.addLast(currentState)
        return next
    }

    fun clear() {
        undoDeque.clear()
        redoDeque.clear()
    }
}
""",
        f"{base}/editor/LargeFileReader.kt": """package com.koto.studio.editor

import com.koto.studio.core.PerformanceGuard
import java.io.BufferedReader
import java.io.File
import java.io.FileInputStream
import java.io.InputStreamReader
import java.nio.charset.StandardCharsets

data class LoadedDocument(
    val text: String,
    val lineCount: Int,
    val isTruncated: Boolean,
    val sizeBytes: Long
)

object LargeFileReader {
    fun readSafely(file: File, maxBytes: Long = PerformanceGuard.MAX_DIRECT_OPEN_BYTES): LoadedDocument {
        val size = file.length()
        val limit = maxBytes.coerceAtLeast(1024L)
        val sb = StringBuilder()
        var bytesRead = 0L
        var lines = 0
        var truncated = false

        BufferedReader(InputStreamReader(FileInputStream(file), StandardCharsets.UTF_8), 32 * 1024).use { reader ->
            var line = reader.readLine()
            while (line != null) {
                val estimated = line.toByteArray(StandardCharsets.UTF_8).size + 1L
                if (bytesRead + estimated > limit) {
                    truncated = true
                    break
                }
                if (lines > 0) sb.append('\\n')
                sb.append(line)
                bytesRead += estimated
                lines++
                line = reader.readLine()
            }
        }
        return LoadedDocument(sb.toString(), maxOf(lines, 1), truncated, size)
    }

    fun readLineWindow(text: String, startLine: Int, windowSize: Int = 200): List<String> {
        val all = text.split('\\n')
        val from = (startLine - 1).coerceIn(0, all.lastIndex)
        val to = (from + windowSize).coerceAtMost(all.size)
        return all.subList(from, to)
    }
}
""",
        f"{base}/editor/EditorTabManager.kt": """package com.koto.studio.editor

import com.koto.studio.core.PerformanceGuard
import com.koto.studio.domain.model.EditorTab

class EditorTabManager(private val maxLargeTabs: Int = PerformanceGuard.MAX_OPEN_LARGE_TABS) {
    fun addOrActivate(tabs: List<EditorTab>, incoming: EditorTab): List<EditorTab> {
        val existingIndex = tabs.indexOfFirst { it.id == incoming.id }
        if (existingIndex >= 0) return tabs
        val updated = tabs.toMutableList()
        if (incoming.isLargeFile) {
            val largeCount = updated.count { it.isLargeFile }
            if (largeCount >= maxLargeTabs) {
                val evictIndex = updated.indexOfFirst { it.isLargeFile && !it.isDirty }
                if (evictIndex >= 0) updated.removeAt(evictIndex)
            }
        }
        updated.add(incoming)
        return updated
    }
}
""",
        f"{base}/editor/SoraCodeEditorHost.kt": """package com.koto.studio.editor

import android.graphics.Color
import android.graphics.Typeface
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.Modifier
import androidx.compose.ui.viewinterop.AndroidView
import com.koto.studio.domain.model.AccentColorOption
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.EditorFontFamily
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.domain.model.SyntaxColorScheme
import io.github.rosemoe.sora.event.ContentChangeEvent
import io.github.rosemoe.sora.event.SelectionChangeEvent
import io.github.rosemoe.sora.lang.EmptyLanguage
import io.github.rosemoe.sora.langs.java.JavaLanguage
import io.github.rosemoe.sora.langs.textmate.TextMateColorScheme
import io.github.rosemoe.sora.langs.textmate.TextMateLanguage
import io.github.rosemoe.sora.langs.textmate.registry.ThemeRegistry
import io.github.rosemoe.sora.widget.CodeEditor
import io.github.rosemoe.sora.widget.schemes.EditorColorScheme

/**
 * Production AndroidView wrapper around Rosemoe Sora Editor 0.23.6.
 * Fixes stale Compose text resets so Backspace, Delete, Selection, Undo/Redo,
 * and cursor movement work natively without interruption.
 */
@Composable
fun SoraCodeEditorHost(
    text: String,
    language: CodeLanguage,
    settings: StudioSettings,
    fileKey: String,
    initialCursorLine: Int = 1,
    initialCursorColumn: Int = 1,
    modifier: Modifier = Modifier,
    onTextChanged: (String, String) -> Unit,
    onCursorChanged: (String, Int, Int) -> Unit = { _, _, _ -> },
    onEditorReady: (CodeEditor) -> Unit = {}
) {
    val systemDark = isSystemInDarkTheme()
    val effectiveMode = if (settings.themeMode == AppThemeMode.SYSTEM) {
        if (systemDark) AppThemeMode.DARK else AppThemeMode.LIGHT
    } else settings.themeMode

    val currentFileKey by rememberUpdatedState(fileKey)
    val currentOnTextChanged by rememberUpdatedState(onTextChanged)
    val currentOnCursorChanged by rememberUpdatedState(onCursorChanged)

    val lastBoundKey = remember { arrayOf("") }
    val lastEmittedText = remember { arrayOf("") }
    val lastLangSignature = remember { arrayOf("") }
    val lastThemeSignature = remember { arrayOf("") }
    val lastEditorOptsSignature = remember { arrayOf("") }
    val ignoreChange = remember { booleanArrayOf(false) }

    AndroidView(
        modifier = modifier,
        factory = { context ->
            TextMateManager.ensureInitialized(context)
            CodeEditor(context).apply {
                typefaceText = resolveTypeface(settings.fontFamily)
                setTextSize(settings.fontSizeSp.toFloat())
                setWordwrap(settings.wordWrap)
                setLineNumberEnabled(settings.showLineNumbers)
                setTabWidth(settings.tabSize.coerceIn(2, 8))
                setScalable(settings.pinchZoomEnabled)
                setHighlightCurrentLine(settings.highlightCurrentLine)
                setBlockLineEnabled(settings.showIndentGuides)
                subscribeEvent(ContentChangeEvent::class.java) { _, _ ->
                    if (!ignoreChange[0]) {
                        val updated = this.text.toString()
                        lastEmittedText[0] = updated
                        currentOnTextChanged(currentFileKey, updated)
                    }
                }
                subscribeEvent(SelectionChangeEvent::class.java) { _, _ ->
                    if (!ignoreChange[0]) {
                        val line = (this.cursor.leftLine + 1).coerceAtLeast(1)
                        val col = (this.cursor.leftColumn + 1).coerceAtLeast(1)
                        currentOnCursorChanged(currentFileKey, line, col)
                    }
                }
                applyKotoTheme(effectiveMode, settings.accentColor, settings.colorScheme, settings.highlightCurrentLine)
                onEditorReady(this)
            }
        },
        update = { editor ->
            // Apply editor options only when changed (prevents layout thrashing on every keystroke)
            val optsSig = "${settings.fontFamily.name}:${settings.fontSizeSp}:${settings.wordWrap}:${settings.showLineNumbers}:${settings.tabSize}:${settings.pinchZoomEnabled}:${settings.highlightCurrentLine}:${settings.showIndentGuides}"
            if (lastEditorOptsSignature[0] != optsSig) {
                editor.typefaceText = resolveTypeface(settings.fontFamily)
                editor.setTextSize(settings.fontSizeSp.toFloat())
                editor.setWordwrap(settings.wordWrap)
                editor.setLineNumberEnabled(settings.showLineNumbers)
                editor.setTabWidth(settings.tabSize.coerceIn(2, 8))
                editor.setScalable(settings.pinchZoomEnabled)
                editor.setHighlightCurrentLine(settings.highlightCurrentLine)
                editor.setBlockLineEnabled(settings.showIndentGuides)
                lastEditorOptsSignature[0] = optsSig
            }

            val themeSignature = "${effectiveMode.name}:${settings.accentColor.name}:${settings.colorScheme.name}:${settings.highlightCurrentLine}:${TextMateManager.isReady}"
            if (lastThemeSignature[0] != themeSignature) {
                editor.applyKotoTheme(effectiveMode, settings.accentColor, settings.colorScheme, settings.highlightCurrentLine)
                lastThemeSignature[0] = themeSignature
            }

            val langSignature = "${language.name}:${settings.syntaxHighlightingEnabled}:${settings.autocompleteEnabled}:${TextMateManager.isReady}"
            if (lastLangSignature[0] != langSignature) {
                val scope = TextMateManager.scopeForLanguage(language)
                val languageInstance = when {
                    !settings.syntaxHighlightingEnabled -> EmptyLanguage()
                    language == CodeLanguage.JAVA -> JavaLanguage()
                    scope != null && TextMateManager.isReady ->
                        runCatching { TextMateLanguage.create(scope, settings.autocompleteEnabled) }
                            .getOrElse { EmptyLanguage() }
                    else -> EmptyLanguage()
                }
                editor.setEditorLanguage(languageInstance)
                lastLangSignature[0] = langSignature
            }

            if (lastBoundKey[0] != fileKey) {
                ignoreChange[0] = true
                editor.setText(text)
                lastEmittedText[0] = text
                val lineCount = editor.text.lineCount.coerceAtLeast(1)
                val targetLine = (initialCursorLine - 1).coerceIn(0, lineCount - 1)
                val maxCol = editor.text.getColumnCount(targetLine).coerceAtLeast(0)
                val targetCol = (initialCursorColumn - 1).coerceIn(0, maxCol)
                runCatching { editor.setSelection(targetLine, targetCol) }
                ignoreChange[0] = false
                lastBoundKey[0] = fileKey
            } else if (text != lastEmittedText[0] && editor.text.toString() != text) {
                // Only sync external programmatic changes (Find/Replace, Comment Toggle, Indent).
                // Never overwrite editor buffer with stale echo frames from typing/backspace!
                val prevLine = editor.cursor.leftLine
                val prevCol = editor.cursor.leftColumn
                ignoreChange[0] = true
                editor.setText(text)
                lastEmittedText[0] = text
                val lineCount = editor.text.lineCount.coerceAtLeast(1)
                val safeLine = prevLine.coerceIn(0, lineCount - 1)
                val maxCol = editor.text.getColumnCount(safeLine).coerceAtLeast(0)
                runCatching { editor.setSelection(safeLine, prevCol.coerceIn(0, maxCol)) }
                ignoreChange[0] = false
            }
        }
    )

    DisposableEffect(fileKey) {
        onDispose {
            // Sora handles internal buffer cleanup when detached.
        }
    }
}

private fun resolveTypeface(family: EditorFontFamily): Typeface = when (family) {
    EditorFontFamily.JETBRAINS_MONO,
    EditorFontFamily.SOURCE_CODE_PRO,
    EditorFontFamily.SYSTEM_MONO -> Typeface.MONOSPACE
}

private fun CodeEditor.applyKotoTheme(
    themeMode: AppThemeMode,
    accentOption: AccentColorOption,
    colorSchemePref: SyntaxColorScheme,
    highlightCurrentLine: Boolean
) {
    if (TextMateManager.isReady) {
        TextMateManager.selectTheme(themeMode, colorSchemePref)
        runCatching {
            this.colorScheme = TextMateColorScheme.create(ThemeRegistry.getInstance())
        }
    }
    val scheme = colorScheme
    val accentHex = if (themeMode == AppThemeMode.LIGHT) accentOption.lightHex else accentOption.hex
    val accentColor = Color.parseColor(accentHex)
    when (themeMode) {
        AppThemeMode.DARK, AppThemeMode.SYSTEM -> {
            scheme.setColor(EditorColorScheme.WHOLE_BACKGROUND, Color.parseColor("#111318"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER_BACKGROUND, Color.parseColor("#111318"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER, Color.parseColor("#5E6B7D"))
            scheme.setColor(EditorColorScheme.TEXT_NORMAL, Color.parseColor("#E6EDF3"))
            scheme.setColor(
                EditorColorScheme.CURRENT_LINE,
                if (highlightCurrentLine) Color.parseColor("#1A2029") else Color.TRANSPARENT
            )
            scheme.setColor(EditorColorScheme.SELECTION_INSERT, accentColor)
        }
        AppThemeMode.AMOLED -> {
            scheme.setColor(EditorColorScheme.WHOLE_BACKGROUND, Color.parseColor("#000000"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER_BACKGROUND, Color.parseColor("#000000"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER, Color.parseColor("#5A616C"))
            scheme.setColor(EditorColorScheme.TEXT_NORMAL, Color.parseColor("#F1F1F1"))
            scheme.setColor(
                EditorColorScheme.CURRENT_LINE,
                if (highlightCurrentLine) Color.parseColor("#101318") else Color.TRANSPARENT
            )
            scheme.setColor(EditorColorScheme.SELECTION_INSERT, accentColor)
        }
        AppThemeMode.LIGHT -> {
            scheme.setColor(EditorColorScheme.WHOLE_BACKGROUND, Color.parseColor("#F8FAFC"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER_BACKGROUND, Color.parseColor("#F1F5F9"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER, Color.parseColor("#6E7781"))
            scheme.setColor(EditorColorScheme.TEXT_NORMAL, Color.parseColor("#1F2328"))
            scheme.setColor(
                EditorColorScheme.CURRENT_LINE,
                if (highlightCurrentLine) Color.parseColor("#EEF2F7") else Color.TRANSPARENT
            )
            scheme.setColor(EditorColorScheme.SELECTION_INSERT, accentColor)
        }
        AppThemeMode.NORD -> {
            scheme.setColor(EditorColorScheme.WHOLE_BACKGROUND, Color.parseColor("#2E3440"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER_BACKGROUND, Color.parseColor("#2E3440"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER, Color.parseColor("#616E88"))
            scheme.setColor(EditorColorScheme.TEXT_NORMAL, Color.parseColor("#ECEFF4"))
            scheme.setColor(
                EditorColorScheme.CURRENT_LINE,
                if (highlightCurrentLine) Color.parseColor("#3B4252") else Color.TRANSPARENT
            )
            scheme.setColor(EditorColorScheme.SELECTION_INSERT, accentColor)
        }
    }
}
""",
        f"{base}/projects/ProjectTemplates.kt": """package com.koto.studio.projects

import com.koto.studio.domain.model.ProjectTemplateType

object ProjectTemplates {
    fun generateFiles(type: ProjectTemplateType, projectName: String): Map<String, String> {
        val safeName = projectName.trim().ifEmpty { "KotoProject" }
        return when (type) {
            ProjectTemplateType.EMPTY -> emptyMap()
            ProjectTemplateType.PYTHON -> mapOf(
                "main.py" to "def main():\\n    name = input(\\"Как вас зовут? \\")\\n    print(f\\"Привет из $safeName, {name}!\\")\\n\\nif __name__ == \\"__main__\\":\\n    main()\\n",
                "requirements.txt" to "# Добавьте pure-Python зависимости (например: colorama)\\n# requests, rich и sympy уже встроены в APK (Chaquopy 17.2).\\n",
                "README.md" to "# $safeName (Python 3.12)\\n\\nНажмите кнопку Run в верхней панели Koto Studio — скрипт выполнится на встроенном CPython 3.12 (Chaquopy ARM64) с интерактивным `input()`.\\n"
            )
            ProjectTemplateType.WEB -> mapOf(
                "index.html" to "<!doctype html>\\n<html lang=\\"ru\\">\\n<head>\\n  <meta charset=\\"UTF-8\\" />\\n  <meta name=\\"viewport\\" content=\\"width=device-width, initial-scale=1.0\\" />\\n  <title>$safeName</title>\\n  <link rel=\\"stylesheet\\" href=\\"styles.css\\" />\\n</head>\\n<body>\\n  <main class=\\"card\\">\\n    <h1>$safeName</h1>\\n    <p>Интерактивный веб-проект в Koto Studio.</p>\\n    <button id=\\"actionBtn\\">Нажать</button>\\n    <p id=\\"output\\"></p>\\n  </main>\\n  <script src=\\"app.js\\"></script>\\n</body>\\n</html>\\n",
                "styles.css" to "body { margin: 0; font-family: system-ui, sans-serif; background: #0c0e11; color: #eef1f5; display: grid; place-items: center; min-height: 100vh; }\\n.card { padding: 24px; border: 1px solid rgba(255,255,255,0.12); border-radius: 12px; max-width: 420px; background: #14171c; }\\nbutton { margin-top: 12px; padding: 10px 18px; border: 0; border-radius: 8px; background: #d8dee8; color: #0c0e11; font-weight: 600; }\\n",
                "app.js" to "let count = 0;\\ndocument.getElementById('actionBtn').addEventListener('click', () => {\\n  count += 1;\\n  document.getElementById('output').textContent = 'Нажатий: ' + count;\\n});\\n",
                "README.md" to "# $safeName (Web)\\n\\nОткройте встроенный Web Preview в Koto Studio для запуска `index.html`.\\n"
            )
            ProjectTemplateType.KOTLIN -> mapOf(
                "src/main/kotlin/Main.kt" to "fun main() {\\n    println(\\"Привет из $safeName (Kotlin)!\\")\\n}\\n",
                "build.gradle.kts" to "plugins {\\n    kotlin(\\"jvm\\") version \\"2.0.21\\"\\n    application\\n}\\n\\napplication {\\n    mainClass.set(\\"MainKt\\")\\n}\\n",
                "README.md" to "# $safeName (Kotlin)\\n\\nЛокальная компиляция Kotlin внутри APK пока не встроена. Соберите через Gradle на ПК или в CI.\\n"
            )
            ProjectTemplateType.JAVA -> mapOf(
                "src/Main.java" to "public class Main {\\n    public static void main(String[] args) {\\n        System.out.println(\\"Hello from $safeName!\\");\\n    }\\n}\\n",
                "README.md" to "# $safeName (Java)\\n\\nЗапуск на ПК: `javac src/Main.java && java -cp src Main`.\\n"
            )
            ProjectTemplateType.NODE_JS -> mapOf(
                "package.json" to "{\\n  \\"name\\": \\"${safeName.lowercase().replace(' ', '-')}\\",\\n  \\"version\\": \\"0.1.0\\",\\n  \\"main\\": \\"index.js\\",\\n  \\"scripts\\": {\\n    \\"start\\": \\"node index.js\\"\\n  }\\n}\\n",
                "index.js" to "console.log('Node.js проект $safeName запущен');\\n",
                ".gitignore" to "node_modules/\\n.env\\n",
                "README.md" to "# $safeName (Node.js)\\n\\nЗапуск: `npm start` (требуется Node.js).\\n"
            )
            ProjectTemplateType.ANDROID_KOTLIN -> mapOf(
                "app/src/main/java/com/example/app/MainActivity.kt" to "package com.example.app\\n\\nimport android.os.Bundle\\nimport androidx.activity.ComponentActivity\\n\\nclass MainActivity : ComponentActivity() {\\n    override fun onCreate(savedInstanceState: Bundle?) {\\n        super.onCreate(savedInstanceState)\\n    }\\n}\\n",
                "settings.gradle.kts" to "rootProject.name = \\"$safeName\\"\\ninclude(\\":app\\")\\n",
                "README.md" to "# $safeName (Android Kotlin)\\n\\nСборка APK выполняется через Android Gradle Plugin на ПК или в GitHub Actions.\\n"
            )
            ProjectTemplateType.CPP -> mapOf(
                "main.cpp" to "#include <iostream>\\n\\nint main() {\\n    std::cout << \\"Hello from $safeName!\\" << std::endl;\\n    return 0;\\n}\\n",
                "CMakeLists.txt" to "cmake_minimum_required(VERSION 3.20)\\nproject($safeName)\\nset(CMAKE_CXX_STANDARD 20)\\nadd_executable(app main.cpp)\\n",
                "README.md" to "# $safeName (C++)\\n\\nСборка на ПК: `cmake -B build && cmake --build build`.\\n"
            )
            ProjectTemplateType.JSON -> mapOf(
                "data.json" to "{\\n  \\"name\\": \\"$safeName\\",\\n  \\"version\\": 1,\\n  \\"items\\": []\\n}\\n",
                "schema.json" to "{\\n  \\"type\\": \\"object\\",\\n  \\"required\\": [\\"name\\", \\"version\\"]\\n}\\n",
                "README.md" to "# $safeName (JSON)\\n\\nВстроенная диагностика Koto Studio проверяет корректность JSON в реальном времени.\\n"
            )
        }
    }
}
""",
        f"{base}/projects/SafeZipManager.kt": """package com.koto.studio.projects

import com.koto.studio.core.FileSafetyUtils
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream
import java.io.InputStream
import java.io.OutputStream
import java.util.zip.ZipEntry
import java.util.zip.ZipInputStream
import java.util.zip.ZipOutputStream

/**
 * Safe ZIP import/export guarding against Zip Slip (directory traversal) and zip bombs.
 */
object SafeZipManager {
    private const val MAX_EXTRACTED_BYTES = 250L * 1024L * 1024L // 250 MB safety cap
    private const val MAX_ENTRIES = 10_000

    fun extractSafely(zipInput: InputStream, targetDir: File): Int {
        if (!targetDir.exists()) targetDir.mkdirs()
        var extractedCount = 0
        var totalBytes = 0L
        val buffer = ByteArray(8 * 1024)

        ZipInputStream(zipInput).use { zis ->
            var entry: ZipEntry? = zis.nextEntry
            while (entry != null) {
                extractedCount++
                require(extractedCount <= MAX_ENTRIES) { "Архив содержит слишком много файлов" }

                val outFile = FileSafetyUtils.resolveSafeChild(targetDir, entry.name)
                if (entry.isDirectory) {
                    outFile.mkdirs()
                } else {
                    outFile.parentFile?.mkdirs()
                    FileOutputStream(outFile).use { fos ->
                        var read = zis.read(buffer)
                        while (read > 0) {
                            totalBytes += read
                            require(totalBytes <= MAX_EXTRACTED_BYTES) { "Превышен лимит распаковки архива" }
                            fos.write(buffer, 0, read)
                            read = zis.read(buffer)
                        }
                    }
                }
                zis.closeEntry()
                entry = zis.nextEntry
            }
        }
        return extractedCount
    }

    fun exportDirectory(sourceDir: File, output: OutputStream): Int {
        var count = 0
        val base = sourceDir.canonicalFile
        ZipOutputStream(output).use { zos ->
            base.walkTopDown().filter { it.isFile }.forEach { file ->
                val rel = file.canonicalFile.relativeTo(base).path.replace('\\\\', '/')
                zos.putNextEntry(ZipEntry(rel))
                FileInputStream(file).use { it.copyTo(zos) }
                zos.closeEntry()
                count++
            }
        }
        return count
    }
}
""",
        f"{base}/projects/ConflictDetector.kt": """package com.koto.studio.projects

enum class FileConflictState {
    NO_CONFLICT,
    EXTERNAL_MODIFIED,
    DELETED_EXTERNALLY
}

object ConflictDetector {
    fun evaluate(knownLastModifiedMillis: Long, currentDiskModifiedMillis: Long?, fileExists: Boolean): FileConflictState {
        if (!fileExists) return FileConflictState.DELETED_EXTERNALLY
        if (currentDiskModifiedMillis == null || knownLastModifiedMillis <= 0L) return FileConflictState.NO_CONFLICT
        return if (currentDiskModifiedMillis > knownLastModifiedMillis) {
            FileConflictState.EXTERNAL_MODIFIED
        } else {
            FileConflictState.NO_CONFLICT
        }
    }
}
""",
        f"{base}/projects/ProjectManager.kt": """package com.koto.studio.projects

import android.content.Context
import com.koto.studio.core.AppResult
import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.core.runAppCatching
import com.koto.studio.domain.model.FileHistoryEntry
import com.koto.studio.domain.model.ProjectRecord
import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.domain.repository.FileHistoryRepository
import com.koto.studio.domain.repository.ProjectRepository
import com.koto.studio.git.GitWorkspaceManager
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream
import java.util.UUID

class ProjectManager(
    private val context: Context,
    private val projectRepository: ProjectRepository,
    private val historyRepository: FileHistoryRepository,
    private val gitManager: GitWorkspaceManager = GitWorkspaceManager()
) {
    private val projectsRoot: File by lazy {
        File(context.filesDir, "projects").apply { mkdirs() }
    }
    private val backupsRoot: File by lazy {
        File(context.filesDir, "backups").apply { mkdirs() }
    }

    suspend fun createProject(
        name: String,
        template: ProjectTemplateType = ProjectTemplateType.EMPTY,
        initGit: Boolean = false,
        customParentDir: File? = null
    ): AppResult<ProjectRecord> =
        runAppCatching {
            require(FileSafetyUtils.isValidFileName(name)) { "Недопустимое имя проекта" }
            val id = UUID.randomUUID().toString()
            val baseParent = customParentDir ?: projectsRoot
            if (!baseParent.exists()) baseParent.mkdirs()
            val dir = FileSafetyUtils.resolveSafeChild(baseParent, id)
            dir.mkdirs()

            // Default EMPTY creates a truly empty polyglot project with zero generated boilerplate files.
            val files = ProjectTemplates.generateFiles(template, name)
            files.forEach { (relPath, content) ->
                val target = FileSafetyUtils.resolveSafeChild(dir, relPath)
                target.parentFile?.mkdirs()
                target.writeText(content)
            }

            if (initGit) {
                gitManager.initRepository(dir, "main")
            }

            val record = ProjectRecord(
                id = id,
                name = name.trim(),
                language = template.primaryLanguage,
                locationUri = dir.absolutePath,
                modifiedAtMillis = System.currentTimeMillis(),
                templateType = template
            )
            projectRepository.upsert(record)
            record
        }

    fun getProjectsRootDir(): File = projectsRoot

    suspend fun saveFileWithHistory(
        projectId: String,
        projectDir: File,
        relativePath: String,
        content: String,
        note: String = "Сохранено в редакторе"
    ): AppResult<Unit> = runAppCatching {
        val target = FileSafetyUtils.resolveSafeChild(projectDir, relativePath)
        target.parentFile?.mkdirs()
        target.writeText(content)
        historyRepository.recordSave(
            FileHistoryEntry(
                projectId = projectId,
                relativePath = relativePath,
                content = content,
                savedAtMillis = System.currentTimeMillis(),
                note = note
            )
        )
        historyRepository.clearDraft("$projectId::$relativePath")
    }

    fun createBackup(project: ProjectRecord): AppResult<File> = runAppCatching {
        val sourceDir = File(project.locationUri)
        require(sourceDir.exists()) { "Папка проекта не найдена" }
        val backupFile = File(backupsRoot, "${project.id}_${System.currentTimeMillis()}.zip")
        FileOutputStream(backupFile).use { fos ->
            SafeZipManager.exportDirectory(sourceDir, fos)
        }
        backupFile
    }

    fun restoreBackup(backupZip: File, targetDir: File): AppResult<Int> = runAppCatching {
        require(backupZip.exists()) { "Файл резервной копии не найден" }
        FileInputStream(backupZip).use { fis ->
            SafeZipManager.extractSafely(fis, targetDir)
        }
    }
}
""",
        f"{base}/filesystem/FileNodeSorter.kt": """package com.koto.studio.filesystem

import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.FileSortMode

object FileNodeSorter {
    fun sort(nodes: List<FileNode>, mode: FileSortMode): List<FileNode> {
        val comparator = when (mode) {
            FileSortMode.NAME_ASC -> compareBy<FileNode> { !it.isDirectory }.thenBy { it.name.lowercase() }
            FileSortMode.NAME_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.name.lowercase() }
            FileSortMode.MODIFIED_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.lastModifiedMillis }
            FileSortMode.SIZE_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.sizeBytes }
        }
        return nodes.sortedWith(comparator).map { node ->
            if (node.isDirectory) node.copy(children = sort(node.children, mode)) else node
        }
    }
}
""",
        f"{base}/filesystem/SafFileTreeManager.kt": """package com.koto.studio.filesystem

import android.content.Context
import android.content.Intent
import android.net.Uri
import androidx.documentfile.provider.DocumentFile
import com.koto.studio.core.AppResult
import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.core.runAppCatching
import com.koto.studio.domain.model.FileNode
import java.io.File

/**
 * Manages project folder trees using Storage Access Framework (SAF) and internal app dirs.
 * Properly handles revoked permissions, missing files, and unsupported provider operations.
 */
class SafFileTreeManager(private val context: Context) {

    fun persistTreePermission(treeUri: Uri): AppResult<Unit> = runAppCatching {
        val flags = Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_WRITE_URI_PERMISSION
        context.contentResolver.takePersistableUriPermission(treeUri, flags)
    }

    fun hasPersistedPermission(treeUri: Uri): Boolean =
        context.contentResolver.persistedUriPermissions.any {
            it.uri == treeUri && it.isReadPermission
        }

    fun listLocalDirectoryLazy(dir: File, rootDir: File = dir): AppResult<List<FileNode>> = runAppCatching {
        require(dir.exists() && dir.isDirectory) { "Директория недоступна: ${dir.name}" }
        val entries = dir.listFiles().orEmpty()
        entries.map { file ->
            val rel = file.canonicalFile.relativeTo(rootDir.canonicalFile).path.replace('\\\\', '/')
            FileNode(
                id = rel,
                name = file.name,
                relativePath = rel,
                isDirectory = file.isDirectory,
                sizeBytes = if (file.isFile) file.length() else 0L,
                lastModifiedMillis = file.lastModified()
            )
        }
    }

    fun listSafChildrenLazy(treeUri: Uri, parentPath: String = ""): AppResult<List<FileNode>> = runAppCatching {
        require(hasPersistedPermission(treeUri)) { "Доступ к папке был отозван системой" }
        val root = DocumentFile.fromTreeUri(context, treeUri)
            ?: error("Не удалось открыть выбранную папку")
        root.listFiles().mapNotNull { doc ->
            val name = doc.name ?: return@mapNotNull null
            val rel = if (parentPath.isEmpty()) name else "$parentPath/$name"
            FileNode(
                id = doc.uri.toString(),
                name = name,
                relativePath = rel,
                isDirectory = doc.isDirectory,
                sizeBytes = doc.length(),
                lastModifiedMillis = doc.lastModified()
            )
        }
    }

    fun createLocalFile(rootDir: File, relativePath: String, content: String = ""): AppResult<File> =
        runAppCatching {
            val target = FileSafetyUtils.resolveSafeChild(rootDir, relativePath)
            target.parentFile?.mkdirs()
            target.writeText(content)
            target
        }

    fun deleteLocalRecursively(rootDir: File, relativePath: String): AppResult<Unit> =
        runAppCatching {
            val target = FileSafetyUtils.resolveSafeChild(rootDir, relativePath)
            require(target != rootDir.canonicalFile) { "Нельзя удалить корневую папку проекта" }
            target.deleteRecursively()
        }
}
""",
        f"{base}/filesystem/ProjectSearchEngine.kt": """package com.koto.studio.filesystem

import com.koto.studio.core.PerformanceGuard
import java.io.File

data class ContentSearchHit(
    val relativePath: String,
    val fileName: String,
    val line: Int,
    val snippet: String
)

object ProjectSearchEngine {
    fun searchByName(rootDir: File, query: String): List<String> {
        val needle = query.trim().lowercase()
        if (needle.isEmpty() || !rootDir.exists()) return emptyList()
        val base = rootDir.canonicalFile
        return base.walkTopDown()
            .filter { it.isFile && it.name.lowercase().contains(needle) }
            .map { it.canonicalFile.relativeTo(base).path.replace('\\\\', '/') }
            .take(200)
            .toList()
    }

    fun searchInContent(rootDir: File, query: String): List<ContentSearchHit> {
        val needle = query.trim()
        if (needle.isEmpty() || !rootDir.exists()) return emptyList()
        val base = rootDir.canonicalFile
        val results = mutableListOf<ContentSearchHit>()
        base.walkTopDown()
            .filter { it.isFile && it.length() <= PerformanceGuard.SEARCH_MAX_FILE_BYTES }
            .forEach { file ->
                if (results.size >= 300) return@forEach
                val rel = file.canonicalFile.relativeTo(base).path.replace('\\\\', '/')
                runCatching {
                    file.readLines().forEachIndexed { index, line ->
                        if (results.size < 300 && line.contains(needle, ignoreCase = true)) {
                            results.add(ContentSearchHit(rel, file.name, index + 1, line.trim().take(120)))
                        }
                    }
                }
            }
        return results
    }
}
""",
        f"{base}/preview/WebPreviewHost.kt": """package com.koto.studio.preview

import android.annotation.SuppressLint
import android.webkit.ConsoleMessage
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.viewinterop.AndroidView
import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.domain.model.JsConsoleMessage
import java.io.File
import java.io.FileInputStream
import java.net.URLConnection

/**
 * Isolated Web Preview for HTML/CSS/JS projects.
 * Security hardening:
 * - Zero privileged @JavascriptInterface bridges attached.
 * - allowContentAccess / allowFileAccessFromFileURLs disabled.
 * - Intercepts only relative assets inside the selected project directory.
 */
@SuppressLint("SetJavaScriptEnabled")
@Composable
fun WebPreviewHost(
    projectDir: File,
    entryFileName: String = "index.html",
    reloadToken: Int,
    zoomPercent: Int,
    modifier: Modifier = Modifier,
    onConsoleMessage: (JsConsoleMessage) -> Unit
) {
    val origin = "https://preview.koto.local"

    AndroidView(
        modifier = modifier,
        factory = { context ->
            WebView(context).apply {
                settings.javaScriptEnabled = true
                settings.domStorageEnabled = false
                settings.allowFileAccess = false
                settings.allowContentAccess = false
                @Suppress("DEPRECATION")
                settings.allowFileAccessFromFileURLs = false
                @Suppress("DEPRECATION")
                settings.allowUniversalAccessFromFileURLs = false
                settings.mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW
                settings.cacheMode = WebSettings.LOAD_NO_CACHE
                settings.builtInZoomControls = false
                settings.textZoom = zoomPercent

                webChromeClient = object : WebChromeClient() {
                    override fun onConsoleMessage(msg: ConsoleMessage): Boolean {
                        onConsoleMessage(
                            JsConsoleMessage(
                                level = msg.messageLevel().name,
                                message = msg.message().orEmpty(),
                                line = msg.lineNumber(),
                                sourceId = msg.sourceId().orEmpty()
                            )
                        )
                        return true
                    }
                }

                webViewClient = object : WebViewClient() {
                    override fun shouldInterceptRequest(
                        view: WebView,
                        request: WebResourceRequest
                    ): WebResourceResponse? {
                        val url = request.url
                        if (url.scheme != "https" || url.host != "preview.koto.local") {
                            return WebResourceResponse("text/plain", "UTF-8", 403, "Blocked", emptyMap(), "".byteInputStream())
                        }
                        val relPath = (url.path ?: "/$entryFileName").removePrefix("/").ifEmpty { entryFileName }
                        return runCatching {
                            val file = FileSafetyUtils.resolveSafeChild(projectDir, relPath)
                            if (!file.exists() || !file.isFile) {
                                WebResourceResponse("text/plain", "UTF-8", 404, "Not Found", emptyMap(), "Not Found".byteInputStream())
                            } else {
                                val mime = URLConnection.guessContentTypeFromName(file.name) ?: "application/octet-stream"
                                WebResourceResponse(mime, "UTF-8", FileInputStream(file))
                            }
                        }.getOrElse {
                            WebResourceResponse("text/plain", "UTF-8", 403, "Forbidden", emptyMap(), "Blocked".byteInputStream())
                        }
                    }
                }
            }
        },
        update = { webView ->
            webView.settings.textZoom = zoomPercent
            val targetUrl = "$origin/$entryFileName?v=$reloadToken"
            if (webView.tag != targetUrl) {
                webView.tag = targetUrl
                webView.loadUrl(targetUrl)
            }
        }
    )
}
""",
        f"{base}/diagnostics/DiagnosticsEngine.kt": """package com.koto.studio.diagnostics

import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.DiagnosticItem
import com.koto.studio.domain.model.DiagnosticSeverity
import kotlinx.serialization.json.Json

/**
 * Performs genuine lightweight static checks without fabricating fake errors.
 * Checks JSON syntax, balanced brackets/quotes, XML/HTML tag nesting, and YAML indentation.
 */
object DiagnosticsEngine {
    private val jsonParser = Json { isLenient = false }

    fun analyze(
        relativePath: String,
        fileName: String,
        language: CodeLanguage,
        content: String
    ): List<DiagnosticItem> {
        val items = mutableListOf<DiagnosticItem>()
        when (language) {
            CodeLanguage.JSON -> items.addAll(checkJson(relativePath, fileName, content))
            CodeLanguage.XML, CodeLanguage.HTML -> items.addAll(checkMarkupBalance(relativePath, fileName, content))
            CodeLanguage.YAML -> items.addAll(checkYamlIndent(relativePath, fileName, content))
            CodeLanguage.PLAIN_TEXT, CodeLanguage.MARKDOWN -> Unit
            else -> items.addAll(checkBalancedBrackets(relativePath, fileName, content))
        }
        return items
    }

    private fun checkJson(path: String, fileName: String, content: String): List<DiagnosticItem> {
        if (content.isBlank()) return emptyList()
        return try {
            jsonParser.parseToJsonElement(content)
            emptyList()
        } catch (ex: Exception) {
            val message = ex.message ?: "Некорректный JSON"
            val lineMatch = Regex("line (\\\\d+)").find(message)
            val line = lineMatch?.groupValues?.get(1)?.toIntOrNull() ?: 1
            listOf(
                DiagnosticItem(
                    id = "$path:$line:json",
                    fileName = fileName,
                    relativePath = path,
                    line = line,
                    column = 1,
                    severity = DiagnosticSeverity.ERROR,
                    message = message.take(180),
                    source = "JSON Validator"
                )
            )
        }
    }

    private fun checkBalancedBrackets(path: String, fileName: String, content: String): List<DiagnosticItem> {
        val stack = ArrayDeque<Pair<Char, Int>>()
        val pairs = mapOf('(' to ')', '{' to '}', '[' to ']')
        val reverse = pairs.entries.associate { (k, v) -> v to k }
        val issues = mutableListOf<DiagnosticItem>()
        val lines = content.split('\\n')
        var inString: Char? = null

        lines.forEachIndexed { idx, line ->
            val lineNum = idx + 1
            var i = 0
            while (i < line.length) {
                val c = line[i]
                if (inString == null && i + 1 < line.length && c == '/' && line[i + 1] == '/') break
                if (c == '"' || c == '\\'') {
                    if (inString == null) inString = c
                    else if (inString == c && (i == 0 || line[i - 1] != '\\\\')) inString = null
                } else if (inString == null) {
                    if (c in pairs) stack.addLast(c to lineNum)
                    else if (c in reverse) {
                        val expected = reverse.getValue(c)
                        val popped = stack.removeLastOrNull()
                        if (popped == null || popped.first != expected) {
                            issues.add(
                                DiagnosticItem(
                                    id = "$path:$lineNum:bracket:$i",
                                    fileName = fileName,
                                    relativePath = path,
                                    line = lineNum,
                                    column = i + 1,
                                    severity = DiagnosticSeverity.ERROR,
                                    message = "Неожиданная закрывающая скобка '$c'",
                                    source = "Bracket Analyzer"
                                )
                            )
                        }
                    }
                }
                i++
            }
        }
        stack.forEach { (open, lineNum) ->
            issues.add(
                DiagnosticItem(
                    id = "$path:$lineNum:unclosed:$open",
                    fileName = fileName,
                    relativePath = path,
                    line = lineNum,
                    column = 1,
                    severity = DiagnosticSeverity.ERROR,
                    message = "Незакрытая скобка '$open'",
                    source = "Bracket Analyzer"
                )
            )
        }
        return issues
    }

    private fun checkMarkupBalance(path: String, fileName: String, content: String): List<DiagnosticItem> {
        val voidTags = setOf("meta", "link", "br", "hr", "img", "input", "source", "area", "base", "col", "embed", "wbr")
        val stack = ArrayDeque<Pair<String, Int>>()
        val issues = mutableListOf<DiagnosticItem>()
        val tagRegex = Regex("<(/?)([a-zA-Z][a-zA-Z0-9:-]*)(?:\\\\s[^>]*)?(/?)>")
        tagRegex.findAll(content).forEach { match ->
            val isClose = match.groupValues[1] == "/"
            val tag = match.groupValues[2].lowercase()
            val isSelfClose = match.groupValues[3] == "/" || tag in voidTags
            val lineNum = content.substring(0, match.range.first).count { it == '\\n' } + 1
            if (isSelfClose) return@forEach
            if (!isClose) {
                stack.addLast(tag to lineNum)
            } else {
                val top = stack.removeLastOrNull()
                if (top == null || top.first != tag) {
                    issues.add(
                        DiagnosticItem(
                            id = "$path:$lineNum:tag:$tag",
                            fileName = fileName,
                            relativePath = path,
                            line = lineNum,
                            column = 1,
                            severity = DiagnosticSeverity.WARNING,
                            message = "Несоответствие закрывающего тега </$tag>",
                            source = "Markup Checker"
                        )
                    )
                }
            }
        }
        stack.forEach { (tag, lineNum) ->
            issues.add(
                DiagnosticItem(
                    id = "$path:$lineNum:unclosedtag:$tag",
                    fileName = fileName,
                    relativePath = path,
                    line = lineNum,
                    column = 1,
                    severity = DiagnosticSeverity.WARNING,
                    message = "Незакрытый тег <$tag>",
                    source = "Markup Checker"
                )
            )
        }
        return issues
    }

    private fun checkYamlIndent(path: String, fileName: String, content: String): List<DiagnosticItem> {
        val issues = mutableListOf<DiagnosticItem>()
        content.split('\\n').forEachIndexed { idx, line ->
            if (line.startsWith('\\t')) {
                issues.add(
                    DiagnosticItem(
                        id = "$path:${idx + 1}:yamltab",
                        fileName = fileName,
                        relativePath = path,
                        line = idx + 1,
                        column = 1,
                        severity = DiagnosticSeverity.ERROR,
                        message = "YAML не допускает табуляцию в отступах — используйте пробелы",
                        source = "YAML Checker"
                    )
                )
            }
        }
        return issues
    }
}
""",
        f"{base}/integration/AiContracts.kt": """package com.koto.studio.integration

import kotlinx.coroutines.flow.Flow

/**
 * Architectural contracts for future AI model integrations (cloud APIs, local GGUF, agents).
 * No active AI calls or fake buttons are surfaced in Koto Studio 0.1.
 */
data class AiRequest(
    val prompt: String,
    val modelId: String,
    val contextFiles: List<String> = emptyList(),
    val maxTokens: Int = 2048
)

data class AiResponse(
    val text: String,
    val modelId: String,
    val tokensUsed: Int? = null,
    val patches: List<CodePatch> = emptyList()
)

interface AiProvider {
    val providerId: String
    val supportsStreaming: Boolean
    suspend fun complete(request: AiRequest): AiResponse
    fun stream(request: AiRequest): Flow<String>
}

interface CodeContextProvider {
    suspend fun buildContext(activeFilePath: String, selection: String?): String
}

interface ProjectIndexer {
    suspend fun indexProject(projectId: String)
    suspend fun querySymbols(query: String): List<String>
}

sealed interface FileOperation {
    data class Create(val relativePath: String, val content: String) : FileOperation
    data class Replace(val relativePath: String, val updatedContent: String) : FileOperation
    data class Delete(val relativePath: String) : FileOperation
}

data class CodePatch(
    val relativePath: String,
    val originalContent: String,
    val patchedContent: String,
    val summary: String
)

interface DiffEngine {
    fun unifiedDiff(original: String, updated: String, filePath: String): String
    fun applyPatch(original: String, patch: CodePatch): String
}

interface ToolRegistry {
    fun listToolNames(): List<String>
    suspend fun execute(name: String, arguments: Map<String, String>): String
}

interface TaskExecutor {
    suspend fun executeOperations(operations: List<FileOperation>): Boolean
}
""",
        f"{base}/integration/KotoBridgeContract.kt": """package com.koto.studio.integration

/**
 * IPC contract reserving secure future interoperability between Koto Companion and Koto Studio.
 * Companion hosts personal assistant, mascot, voice & models.
 * Studio hosts code editor, projects, static analysis & software engineering.
 */
object KotoBridgeContract {
    const val ACTION_MODEL_REQUEST = "com.koto.bridge.ACTION_MODEL_REQUEST"
    const val PERMISSION_BRIDGE = "com.koto.bridge.permission.INVOKE_MODEL"
    const val PROTOCOL_VERSION = 1

    const val EXTRA_REQUEST_ID = "extra_request_id"
    const val EXTRA_PAYLOAD_JSON = "extra_payload_json"
    const val EXTRA_SOURCE_PACKAGE = "extra_source_package"
}
""",
    }
