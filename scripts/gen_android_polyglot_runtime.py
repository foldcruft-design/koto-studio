"""Generates polyglot language provider registry, run configurations, stdlib classifier, install history, and Git workspace manager."""

from typing import Dict


def get_polyglot_runtime_files() -> Dict[str, str]:
    base = "app/src/main/java/com/koto/studio"
    return {
        f"{base}/runtime/LanguageProviderRegistry.kt": """package com.koto.studio.runtime

import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.RuntimeKind

/**
 * Splits every language capability into 3 independent axes:
 * Editing, Analysis & Diagnostics, and Execution.
 * Keeps runtime support completely honest — never pretends an unsupported compiler exists.
 */
data class LanguageCapabilities(
    val language: CodeLanguage,
    val displayName: String,
    val editingSupported: Boolean,
    val editingDetails: String,
    val analysisSupported: Boolean,
    val analysisDetails: String,
    val executionSupported: Boolean,
    val executionKind: RuntimeKind,
    val runtimeVersionLabel: String,
    val limitationNote: String
)

object LanguageProviderRegistry {
    private val providers: List<LanguageCapabilities> = listOf(
        LanguageCapabilities(
            language = CodeLanguage.PYTHON,
            displayName = "Python",
            editingSupported = true,
            editingDetails = "Подсветка TextMate, отступы, поиск, комментарии, автосохранение",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок, трассировка ошибок CPython при запуске",
            executionSupported = true,
            executionKind = RuntimeKind.PYTHON_CHAQUOPY,
            runtimeVersionLabel = "CPython 3.12 (Chaquopy 17.2)",
            limitationNote = "Работают pure-Python пакеты и встроенные requests/rich/sympy. Tk/GUI-модули (tkinter) не запускаются как окна; для базового turtle доступен Turtle Canvas."
        ),
        LanguageCapabilities(
            language = CodeLanguage.HTML,
            displayName = "HTML",
            editingSupported = true,
            editingDetails = "Подсветка TextMate, теги, комментарии, автозакрытие скобок",
            analysisSupported = true,
            analysisDetails = "Проверка парности тегов и вложенности",
            executionSupported = true,
            executionKind = RuntimeKind.WEB_PREVIEW,
            runtimeVersionLabel = "Android WebView Preview",
            limitationNote = "Изолированный локальный предпросмотр без доступа к файлам вне проекта."
        ),
        LanguageCapabilities(
            language = CodeLanguage.CSS,
            displayName = "CSS",
            editingSupported = true,
            editingDetails = "Подсветка TextMate, свойства и селекторы",
            analysisSupported = true,
            analysisDetails = "Проверка парности скобок",
            executionSupported = true,
            executionKind = RuntimeKind.WEB_PREVIEW,
            runtimeVersionLabel = "Android WebView Preview",
            limitationNote = "Рендерится вместе с HTML-страницей проекта."
        ),
        LanguageCapabilities(
            language = CodeLanguage.JAVASCRIPT,
            displayName = "JavaScript",
            editingSupported = true,
            editingDetails = "Подсветка TextMate, шаблонные строки, комментарии",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок и консоль WebView",
            executionSupported = true,
            executionKind = RuntimeKind.WEB_PREVIEW,
            runtimeVersionLabel = "WebView JS Engine (браузерный)",
            limitationNote = "Node.js CLI и npm не встроены в APK; выполняется браузерный JavaScript в предпросмотре."
        ),
        LanguageCapabilities(
            language = CodeLanguage.TYPESCRIPT,
            displayName = "TypeScript",
            editingSupported = true,
            editingDetails = "Подсветка TextMate и навигация по файлам",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "Компилятор tsc и Node.js отсутствуют в APK. Выполняйте сборку на ПК или в CI."
        ),
        LanguageCapabilities(
            language = CodeLanguage.KOTLIN,
            displayName = "Kotlin",
            editingSupported = true,
            editingDetails = "Подсветка TextMate, автоотступы, комментарии",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "Компилятор kotlinc и ART/DEX toolchain недоступны внутри APK. Собирайте через Gradle / GitHub Actions."
        ),
        LanguageCapabilities(
            language = CodeLanguage.JAVA,
            displayName = "Java",
            editingSupported = true,
            editingDetails = "Sora JavaLanguage с подсветкой и автоотступами",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "JDK (javac/d8) не встроен в APK. Собирайте через Gradle / CI."
        ),
        LanguageCapabilities(
            language = CodeLanguage.C,
            displayName = "C",
            editingSupported = true,
            editingDetails = "Подсветка TextMate и препроцессор",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "Компилятор Clang/NDK не встроен в APK."
        ),
        LanguageCapabilities(
            language = CodeLanguage.CPP,
            displayName = "C++",
            editingSupported = true,
            editingDetails = "Подсветка TextMate, C++20 ключевые слова",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "Компилятор Clang++/LLVM ARM64 не встроен в APK."
        ),
        LanguageCapabilities(
            language = CodeLanguage.RUST,
            displayName = "Rust",
            editingSupported = true,
            editingDetails = "Подсветка TextMate и атрибутов",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "Инструментарий cargo/rustc не встроен в APK."
        ),
        LanguageCapabilities(
            language = CodeLanguage.GO,
            displayName = "Go",
            editingSupported = true,
            editingDetails = "Подсветка TextMate и raw-строк",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "Компилятор Go для ARM64 не встроен в APK."
        ),
        LanguageCapabilities(
            language = CodeLanguage.LUA,
            displayName = "Lua",
            editingSupported = true,
            editingDetails = "Подсветка TextMate, комментарии --",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "Интерпретатор Lua не встроен в текущую версию APK."
        ),
        LanguageCapabilities(
            language = CodeLanguage.SQL,
            displayName = "SQL",
            editingSupported = true,
            editingDetails = "Подсветка TextMate для DDL/DML",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Редактирование",
            limitationNote = "Выполняйте SQL-запросы во внешней СУБД."
        ),
        LanguageCapabilities(
            language = CodeLanguage.BASH,
            displayName = "Shell",
            editingSupported = true,
            editingDetails = "Подсветка TextMate, переменные окружения",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "Выполнение произвольных shell-скриптов ограничено песочницей Android."
        ),
        LanguageCapabilities(
            language = CodeLanguage.JSON,
            displayName = "JSON",
            editingSupported = true,
            editingDetails = "Подсветка TextMate для ключей и значений",
            analysisSupported = true,
            analysisDetails = "Строгая валидация синтаксиса JSON",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Данные",
            limitationNote = "Формат данных; исполнение не требуется."
        ),
        LanguageCapabilities(
            language = CodeLanguage.XML,
            displayName = "XML / SVG",
            editingSupported = true,
            editingDetails = "Подсветка TextMate для тегов и атрибутов",
            analysisSupported = true,
            analysisDetails = "Проверка вложенности тегов",
            executionSupported = true,
            executionKind = RuntimeKind.WEB_PREVIEW,
            runtimeVersionLabel = "SVG Preview (WebView)",
            limitationNote = "Файлы .svg открываются в предпросмотре; XML-конфиги только редактируются."
        ),
        LanguageCapabilities(
            language = CodeLanguage.YAML,
            displayName = "YAML",
            editingSupported = true,
            editingDetails = "Подсветка TextMate и отступы",
            analysisSupported = true,
            analysisDetails = "Проверка запрещённой табуляции в отступах",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Конфигурация",
            limitationNote = "Формат конфигурации; исполнение не требуется."
        ),
        LanguageCapabilities(
            language = CodeLanguage.MARKDOWN,
            displayName = "Markdown",
            editingSupported = true,
            editingDetails = "Подсветка заголовков, кода и ссылок",
            analysisSupported = false,
            analysisDetails = "Свободная разметка",
            executionSupported = true,
            executionKind = RuntimeKind.WEB_PREVIEW,
            runtimeVersionLabel = "Встроенный предпросмотр Markdown",
            limitationNote = "Отображается в разделе «Предпросмотр»."
        ),
        LanguageCapabilities(
            language = CodeLanguage.DOCKERFILE,
            displayName = "Dockerfile",
            editingSupported = true,
            editingDetails = "Подсветка TextMate инструкций FROM/RUN/COPY/CMD",
            analysisSupported = true,
            analysisDetails = "Базовая проверка строк и скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Конфигурация",
            limitationNote = "Docker daemon недоступен внутри Android."
        ),
        LanguageCapabilities(
            language = CodeLanguage.PHP,
            displayName = "PHP",
            editingSupported = true,
            editingDetails = "Подсветка TextMate",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "PHP CLI для ARM64 не встроен в APK."
        ),
        LanguageCapabilities(
            language = CodeLanguage.GRADLE,
            displayName = "Gradle",
            editingSupported = true,
            editingDetails = "Подсветка синтаксиса скриптов сборки",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Сборка на ПК / CI",
            limitationNote = "Используйте GitHub Actions или ПК с JDK для Gradle."
        ),
        LanguageCapabilities(
            language = CodeLanguage.PLAIN_TEXT,
            displayName = "Plain Text",
            editingSupported = true,
            editingDetails = "Быстрое редактирование без подсветки",
            analysisSupported = false,
            analysisDetails = "Нет анализа для обычного текста",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Текст",
            limitationNote = "Не исполняемый файл."
        )
    )

    fun all(): List<LanguageCapabilities> = providers

    fun forLanguage(language: CodeLanguage): LanguageCapabilities =
        providers.firstOrNull { it.language == language } ?: providers.last()

    fun detectPrimaryLanguages(fileNames: List<String>, maxCount: Int = 3): List<CodeLanguage> {
        val counts = mutableMapOf<CodeLanguage, Int>()
        fileNames.forEach { name ->
            val lang = com.koto.studio.editor.LanguageDetector.detectFromFileName(name)
            if (lang != CodeLanguage.PLAIN_TEXT) {
                counts[lang] = (counts[lang] ?: 0) + 1
            }
        }
        return counts.entries
            .sortedByDescending { it.value }
            .take(maxCount)
            .map { it.key }
    }
}
""",
        f"{base}/runtime/RunConfigurationStore.kt": """package com.koto.studio.runtime

import com.koto.studio.domain.model.RuntimeKind
import com.koto.studio.editor.LanguageDetector
import kotlinx.serialization.Serializable
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import java.io.File
import java.util.UUID

@Serializable
enum class RunTargetMode(val displayName: String) {
    CURRENT_FILE("Текущий открытый файл"),
    ENTRY_FILE("Фиксированный файл входа")
}

@Serializable
data class RunConfigurationV2(
    val id: String = UUID.randomUUID().toString(),
    val name: String,
    val mode: RunTargetMode = RunTargetMode.ENTRY_FILE,
    val entryRelativePath: String = "",
    val arguments: String = "",
    val workingDirectoryRelative: String = "",
    val envVars: Map<String, String> = emptyMap(),
    val runtimeKind: RuntimeKind = RuntimeKind.PYTHON_CHAQUOPY
)

/**
 * Persists multiple named run configurations per project in `.koto-config/run-configs.json`.
 */
class RunConfigurationStore {
    private val json = Json { prettyPrint = true; ignoreUnknownKeys = true }

    private fun configFile(projectDir: File): File =
        File(projectDir, ".koto-config/run-configs.json")

    fun load(projectDir: File): List<RunConfigurationV2> {
        val file = configFile(projectDir)
        if (!file.exists()) return emptyList()
        return runCatching {
            json.decodeFromString<List<RunConfigurationV2>>(file.readText())
        }.getOrDefault(emptyList())
    }

    fun saveAll(projectDir: File, configs: List<RunConfigurationV2>) {
        val file = configFile(projectDir)
        file.parentFile?.mkdirs()
        file.writeText(json.encodeToString(configs))
    }

    fun upsert(projectDir: File, config: RunConfigurationV2): List<RunConfigurationV2> {
        val current = load(projectDir).toMutableList()
        val idx = current.indexOfFirst { it.id == config.id }
        if (idx >= 0) current[idx] = config else current.add(config)
        saveAll(projectDir, current)
        return current
    }

    fun delete(projectDir: File, configId: String): List<RunConfigurationV2> {
        val next = load(projectDir).filterNot { it.id == configId }
        saveAll(projectDir, next)
        return next
    }

    fun ensureDefaultConfigs(projectDir: File): List<RunConfigurationV2> {
        val existing = load(projectDir)
        if (existing.isNotEmpty()) return existing
        return listOf(
            RunConfigurationV2(
                id = "default-current-file",
                name = "Текущий файл",
                mode = RunTargetMode.CURRENT_FILE,
                entryRelativePath = "",
                runtimeKind = RuntimeKind.PYTHON_CHAQUOPY
            )
        )
    }

    fun resolveEffectiveEntry(
        config: RunConfigurationV2,
        activeRelativePath: String?
    ): String = when (config.mode) {
        RunTargetMode.CURRENT_FILE -> activeRelativePath?.takeIf { it.isNotBlank() } ?: config.entryRelativePath
        RunTargetMode.ENTRY_FILE -> config.entryRelativePath.ifBlank { activeRelativePath.orEmpty() }
    }

    fun parseEnvVars(rawLines: String): Map<String, String> {
        val map = linkedMapOf<String, String>()
        rawLines.lineSequence().forEach { raw ->
            val line = raw.trim()
            if (line.isEmpty() || line.startsWith("#")) return@forEach
            val eq = line.indexOf('=')
            if (eq > 0) {
                val key = line.substring(0, eq).trim()
                val value = line.substring(eq + 1).trim()
                if (key.isNotEmpty()) map[key] = value
            }
        }
        return map
    }

    fun formatEnvVars(envVars: Map<String, String>): String =
        envVars.entries.joinToString("\\n") { (k, v) -> "$k=$v" }

    fun inferRuntime(entryRelativePath: String): RuntimeKind {
        val lang = LanguageDetector.detectFromFileName(entryRelativePath)
        return LanguageProviderRegistry.forLanguage(lang).executionKind
    }
}
""",
        f"{base}/packages/StdlibClassifier.kt": """package com.koto.studio.packages

/**
 * Identifies Python 3.12 standard library modules so the package manager never
 * mistakenly searches PyPI for built-in or Tk-dependent stdlib modules like `turtle`.
 */
data class StdlibModuleInfo(
    val name: String,
    val description: String,
    val requiresTkGui: Boolean = false,
    val hasTurtleCanvasShim: Boolean = false
)

object StdlibClassifier {
    private val MODULES: Map<String, StdlibModuleInfo> = listOf(
        StdlibModuleInfo("turtle", "Графика черепашки. В обычном Python зависит от Tk/GUI и НЕ устанавливается через PyPI. В Koto Studio встроен облегчённый Turtle Canvas (forward, backward, left, right, penup, pendown, color, pensize, circle, goto, циклы, fill).", requiresTkGui = true, hasTurtleCanvasShim = true),
        StdlibModuleInfo("tkinter", "Стандартная GUI-библиотека Python на базе Tcl/Tk. Недоступна на Android без X11/Tk и не устанавливается с PyPI.", requiresTkGui = true),
        StdlibModuleInfo("math", "Математические функции и константы (sqrt, sin, cos, pi)."),
        StdlibModuleInfo("json", "Чтение и запись формата JSON."),
        StdlibModuleInfo("re", "Регулярные выражения."),
        StdlibModuleInfo("datetime", "Работа с датами, временем и интервалами."),
        StdlibModuleInfo("random", "Генерация псевдослучайных чисел."),
        StdlibModuleInfo("os", "Файловая система, пути и переменные окружения."),
        StdlibModuleInfo("sys", "Параметры интерпретатора Python, argv и потоки."),
        StdlibModuleInfo("pathlib", "Объектно-ориентированная работа с путями."),
        StdlibModuleInfo("collections", "Контейнеры deque, Counter, defaultdict, namedtuple."),
        StdlibModuleInfo("itertools", "Эффективные итераторы и комбинаторика."),
        StdlibModuleInfo("functools", "Утилиты высшего порядка (lru_cache, partial, reduce)."),
        StdlibModuleInfo("typing", "Аннотации типов."),
        StdlibModuleInfo("dataclasses", "Декоратор @dataclass для структур данных."),
        StdlibModuleInfo("csv", "Чтение и запись CSV-таблиц."),
        StdlibModuleInfo("sqlite3", "Встроенная база данных SQLite."),
        StdlibModuleInfo("urllib", "Базовые HTTP-запросы и разбор URL."),
        StdlibModuleInfo("hashlib", "Хэш-функции SHA-256, MD5 и др."),
        StdlibModuleInfo("base64", "Кодирование и декодирование Base64."),
        StdlibModuleInfo("time", "Измерение времени и задержки sleep."),
        StdlibModuleInfo("statistics", "Статистические расчёты (mean, median, stdev)."),
        StdlibModuleInfo("decimal", "Точная десятичная арифметика."),
        StdlibModuleInfo("fractions", "Рациональные дроби."),
        StdlibModuleInfo("enum", "Перечисления Enum."),
        StdlibModuleInfo("abc", "Абстрактные базовые классы."),
        StdlibModuleInfo("unittest", "Модульное тестирование."),
        StdlibModuleInfo("logging", "Журналирование событий."),
        StdlibModuleInfo("threading", "Потоки выполнения."),
        StdlibModuleInfo("asyncio", "Асинхронный ввод-вывод."),
        StdlibModuleInfo("http", "HTTP-клиент и константы протокола."),
        StdlibModuleInfo("socket", "Низкоуровневые сетевые сокеты."),
        StdlibModuleInfo("zipfile", "Работа с ZIP-архивами."),
        StdlibModuleInfo("io", "Потоковые буферы StringIO/BytesIO."),
        StdlibModuleInfo("copy", "Поверхностное и глубокое копирование."),
        StdlibModuleInfo("string", "Константы и шаблоны строк."),
        StdlibModuleInfo("textwrap", "Перенос и форматирование текста."),
        StdlibModuleInfo("struct", "Упаковка бинарных структур."),
        StdlibModuleInfo("argparse", "Разбор аргументов командной строки."),
        StdlibModuleInfo("shutil", "Копирование и перемещение файлов."),
        StdlibModuleInfo("tempfile", "Временные файлы и каталоги."),
        StdlibModuleInfo("glob", "Поиск файлов по маске."),
        StdlibModuleInfo("difflib", "Сравнение строк и unified diff."),
        StdlibModuleInfo("heapq", "Очередь с приоритетами (куча)."),
        StdlibModuleInfo("bisect", "Бинарный поиск в отсортированных списках."),
        StdlibModuleInfo("pprint", "Красивая печать структур данных."),
        StdlibModuleInfo("secrets", "Криптографически стойкие токены.")
    ).associateBy { it.name }

    fun classify(rawName: String): StdlibModuleInfo? {
        val key = rawName.trim().lowercase().replace('-', '_')
        return MODULES[key]
    }

    fun allModules(): List<StdlibModuleInfo> = MODULES.values.sortedBy { it.name }
}
""",
        f"{base}/packages/InstallHistoryStore.kt": """package com.koto.studio.packages

import kotlinx.serialization.Serializable
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import java.io.File

@Serializable
enum class PackageHistoryAction(val label: String) {
    INSTALL("Установка"),
    UPDATE("Обновление"),
    UNINSTALL("Удаление"),
    ERROR("Ошибка"),
    STDLIB_INFO("Встроенный модуль")
}

@Serializable
data class PackageHistoryEntry(
    val id: Long = System.currentTimeMillis(),
    val packageName: String,
    val version: String,
    val action: PackageHistoryAction,
    val message: String,
    val timestampMillis: Long = System.currentTimeMillis()
)

class InstallHistoryStore {
    private val json = Json { prettyPrint = true; ignoreUnknownKeys = true }

    private fun historyFile(projectDir: File): File =
        File(projectDir, ".koto-venv/install_history.json")

    fun load(projectDir: File): List<PackageHistoryEntry> {
        val file = historyFile(projectDir)
        if (!file.exists()) return emptyList()
        return runCatching {
            json.decodeFromString<List<PackageHistoryEntry>>(file.readText())
                .sortedByDescending { it.timestampMillis }
        }.getOrDefault(emptyList())
    }

    fun record(
        projectDir: File,
        packageName: String,
        version: String,
        action: PackageHistoryAction,
        message: String
    ) {
        val current = load(projectDir).toMutableList()
        current.add(
            0,
            PackageHistoryEntry(
                id = System.nanoTime(),
                packageName = packageName,
                version = version,
                action = action,
                message = message
            )
        )
        val trimmed = current.take(100)
        val file = historyFile(projectDir)
        file.parentFile?.mkdirs()
        file.writeText(json.encodeToString(trimmed))
    }
}
""",
        f"{base}/git/GitWorkspaceManager.kt": """package com.koto.studio.git

import com.koto.studio.core.AppResult
import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.core.runAppCatching
import com.koto.studio.projects.SafeZipManager
import kotlinx.serialization.Serializable
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest
import java.util.UUID

@Serializable
data class GitCommitRecord(
    val id: String,
    val branch: String,
    val message: String,
    val author: String,
    val timestampMillis: Long,
    val changedFiles: List<String>
)

@Serializable
data class GitSnapshotState(
    val currentBranch: String = "main",
    val branches: List<String> = listOf("main"),
    val stagedPaths: List<String> = emptyList(),
    val lastCommittedHashes: Map<String, String> = emptyMap(),
    val commits: List<GitCommitRecord> = emptyList()
)

enum class GitFileStatusKind(val shortLabel: String) {
    ADDED("A"),
    MODIFIED("M"),
    DELETED("D"),
    UNTRACKED("?")
}

data class GitFileChange(
    val relativePath: String,
    val kind: GitFileStatusKind,
    val staged: Boolean
)

data class GitRepoStatus(
    val isInitialized: Boolean,
    val branch: String,
    val branches: List<String>,
    val changes: List<GitFileChange>,
    val commits: List<GitCommitRecord>,
    val hasRemoteHint: String? = null
)

/**
 * Lightweight local Git workspace manager.
 * - Creates standard `.git/HEAD`, `.git/config`, `.git/refs/heads/<branch>` structure.
 * - Tracks SHA-256 working-tree diffs, staging, branches, and commit snapshots locally.
 * - Supports honest HTTPS archive download/clone for public GitHub/GitLab repositories
 *   without faking native git packfile transport or credentials.
 */
class GitWorkspaceManager {
    private val json = Json { prettyPrint = true; ignoreUnknownKeys = true }
    private val ignoredPrefixes = listOf(".git/", ".koto-venv/", ".koto-trash/", ".koto-config/")

    private fun gitDir(projectDir: File): File = File(projectDir, ".git")
    private fun stateFile(projectDir: File): File = File(projectDir, ".git/koto-state.json")

    fun isInitialized(projectDir: File): Boolean = File(gitDir(projectDir), "HEAD").exists()

    fun initRepository(projectDir: File, defaultBranch: String = "main"): AppResult<Unit> = runAppCatching {
        val gDir = gitDir(projectDir)
        File(gDir, "refs/heads").mkdirs()
        File(gDir, "objects").mkdirs()
        File(gDir, "HEAD").writeText("ref: refs/heads/$defaultBranch\\n")
        val cfg = File(gDir, "config")
        if (!cfg.exists()) {
            cfg.writeText(
                "[core]\\n\\trepositoryformatversion = 0\\n\\tfilemode = false\\n\\tbare = false\\n"
            )
        }
        val state = GitSnapshotState(currentBranch = defaultBranch, branches = listOf(defaultBranch))
        saveState(projectDir, state)
        val gitignore = File(projectDir, ".gitignore")
        if (!gitignore.exists()) {
            gitignore.writeText(".koto-venv/\\n.koto-trash/\\n__pycache__/\\n*.pyc\\n.DS_Store\\n")
        }
    }

    fun getStatus(projectDir: File): GitRepoStatus {
        if (!isInitialized(projectDir)) {
            return GitRepoStatus(
                isInitialized = false,
                branch = "main",
                branches = emptyList(),
                changes = emptyList(),
                commits = emptyList()
            )
        }
        val state = loadState(projectDir)
        val currentHashes = scanWorkingTreeHashes(projectDir)
        val prevHashes = state.lastCommittedHashes
        val stagedSet = state.stagedPaths.toSet()

        val changes = mutableListOf<GitFileChange>()
        currentHashes.forEach { (rel, hash) ->
            val oldHash = prevHashes[rel]
            when {
                oldHash == null -> changes.add(
                    GitFileChange(
                        rel,
                        if (rel in stagedSet) GitFileStatusKind.ADDED else GitFileStatusKind.UNTRACKED,
                        rel in stagedSet
                    )
                )
                oldHash != hash -> changes.add(
                    GitFileChange(rel, GitFileStatusKind.MODIFIED, rel in stagedSet)
                )
            }
        }
        prevHashes.keys.filter { it !in currentHashes }.forEach { deleted ->
            changes.add(GitFileChange(deleted, GitFileStatusKind.DELETED, deleted in stagedSet))
        }

        val remoteHint = readOriginRemote(projectDir)
        return GitRepoStatus(
            isInitialized = true,
            branch = state.currentBranch,
            branches = state.branches,
            changes = changes.sortedBy { it.relativePath.lowercase() },
            commits = state.commits.sortedByDescending { it.timestampMillis },
            hasRemoteHint = remoteHint
        )
    }

    fun toggleStage(projectDir: File, relativePath: String): AppResult<Unit> = runAppCatching {
        val state = loadState(projectDir)
        val next = state.stagedPaths.toMutableList()
        if (relativePath in next) next.remove(relativePath) else next.add(relativePath)
        saveState(projectDir, state.copy(stagedPaths = next))
    }

    fun stageAll(projectDir: File): AppResult<Unit> = runAppCatching {
        val status = getStatus(projectDir)
        val state = loadState(projectDir)
        saveState(projectDir, state.copy(stagedPaths = status.changes.map { it.relativePath }))
    }

    fun createBranch(projectDir: File, branchName: String): AppResult<Unit> = runAppCatching {
        val clean = branchName.trim().replace(" ", "-")
        require(clean.isNotEmpty() && !clean.contains("..") && !clean.contains("/.")) {
            "Недопустимое имя ветки"
        }
        val state = loadState(projectDir)
        val branches = (state.branches + clean).distinct()
        File(gitDir(projectDir), "HEAD").writeText("ref: refs/heads/$clean\\n")
        saveState(projectDir, state.copy(currentBranch = clean, branches = branches))
    }

    fun switchBranch(projectDir: File, branchName: String): AppResult<Unit> = runAppCatching {
        val state = loadState(projectDir)
        require(branchName in state.branches) { "Ветка не найдена: $branchName" }
        File(gitDir(projectDir), "HEAD").writeText("ref: refs/heads/$branchName\\n")
        saveState(projectDir, state.copy(currentBranch = branchName))
    }

    fun commit(projectDir: File, message: String, author: String): AppResult<GitCommitRecord> = runAppCatching {
        val cleanMsg = message.trim()
        require(cleanMsg.isNotEmpty()) { "Введите сообщение коммита" }
        val status = getStatus(projectDir)
        val state = loadState(projectDir)
        val targets = if (state.stagedPaths.isNotEmpty()) state.stagedPaths else status.changes.map { it.relativePath }
        require(targets.isNotEmpty()) { "Нет изменений для коммита" }

        val currentHashes = scanWorkingTreeHashes(projectDir)
        val newCommitted = state.lastCommittedHashes.toMutableMap()
        targets.forEach { rel ->
            val h = currentHashes[rel]
            if (h != null) newCommitted[rel] = h else newCommitted.remove(rel)
        }
        val commitId = sha256Short("${System.nanoTime()}:$cleanMsg:${state.currentBranch}")
        val record = GitCommitRecord(
            id = commitId,
            branch = state.currentBranch,
            message = cleanMsg,
            author = author.ifBlank { "Koto User" },
            timestampMillis = System.currentTimeMillis(),
            changedFiles = targets
        )
        val refFile = File(gitDir(projectDir), "refs/heads/${state.currentBranch}")
        refFile.parentFile?.mkdirs()
        refFile.writeText("$commitId\\n")
        saveState(
            projectDir,
            state.copy(
                stagedPaths = emptyList(),
                lastCommittedHashes = newCommitted,
                commits = listOf(record) + state.commits.take(99)
            )
        )
        record
    }

    /**
     * Clones a public GitHub or GitLab repository via its HTTPS ZIP archive endpoint.
     * Honestly rejects private/SSH/unsupported hosts instead of faking git protocol support.
     */
    fun clonePublicHttpsRepository(repoUrl: String, targetDir: File): AppResult<Int> = runAppCatching {
        val zipInfo = resolveArchiveDownload(repoUrl)
            ?: error("Прямое клонирование поддерживает публичные HTTPS-ссылки GitHub/GitLab. Для остальных хостов и SSH импортируйте ZIP-архив.")
        val tempRoot = File(targetDir.parentFile ?: targetDir, ".koto_clone_${UUID.randomUUID()}")
        try {
            val conn = (URL(zipInfo.first).openConnection() as HttpURLConnection).apply {
                connectTimeout = 15_000
                readTimeout = 30_000
                instanceFollowRedirects = true
                setRequestProperty("User-Agent", "KotoStudio/2.0 Android")
            }
            try {
                val code = conn.responseCode
                require(code in 200..299) { "Не удалось загрузить репозиторий (HTTP $code). Проверьте ссылку и публичность репозитория." }
                conn.inputStream.use { input ->
                    SafeZipManager.extractSafely(input, tempRoot)
                }
            } finally {
                conn.disconnect()
            }
            val innerRoot = tempRoot.listFiles()?.singleOrNull { it.isDirectory } ?: tempRoot
            targetDir.mkdirs()
            var copied = 0
            innerRoot.walkTopDown().filter { it.isFile }.forEach { src ->
                val rel = src.canonicalFile.relativeTo(innerRoot.canonicalFile).path.replace('\\\\', '/')
                val dst = FileSafetyUtils.resolveSafeChild(targetDir, rel)
                dst.parentFile?.mkdirs()
                src.copyTo(dst, overwrite = true)
                copied++
            }
            initRepository(targetDir, zipInfo.second)
            val cfg = File(gitDir(targetDir), "config")
            cfg.appendText("\\n[remote \\\"origin\\\"]\\n\\turl = ${repoUrl.trim()}\\n")
            copied
        } finally {
            tempRoot.deleteRecursively()
        }
    }

    fun resolveArchiveDownload(rawUrl: String): Pair<String, String>? {
        val clean = rawUrl.trim().removeSuffix("/").removeSuffix(".git")
        val ghRegex = Regex("^https://github\\\\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)$")
        ghRegex.matchEntire(clean)?.let { m ->
            val owner = m.groupValues[1]
            val repo = m.groupValues[2]
            return "https://api.github.com/repos/$owner/$repo/zipball" to "main"
        }
        val glRegex = Regex("^https://gitlab\\\\.com/([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+)$")
        glRegex.matchEntire(clean)?.let { m ->
            val path = m.groupValues[1]
            val repoName = path.substringAfterLast('/')
            return "https://gitlab.com/$path/-/archive/main/$repoName-main.zip" to "main"
        }
        return null
    }

    private fun readOriginRemote(projectDir: File): String? {
        val cfg = File(gitDir(projectDir), "config")
        if (!cfg.exists()) return null
        val line = cfg.readLines().firstOrNull { it.trim().startsWith("url =") } ?: return null
        return line.substringAfter("=").trim().takeIf { it.isNotBlank() }
    }

    private fun scanWorkingTreeHashes(projectDir: File): Map<String, String> {
        if (!projectDir.exists()) return emptyMap()
        val base = projectDir.canonicalFile
        val map = linkedMapOf<String, String>()
        base.walkTopDown()
            .onEnter { dir ->
                if (dir == base) return@onEnter true
                val rel = dir.canonicalFile.relativeTo(base).path.replace('\\\\', '/') + "/"
                ignoredPrefixes.none { rel.startsWith(it) }
            }
            .filter { it.isFile }
            .forEach { file ->
                val rel = file.canonicalFile.relativeTo(base).path.replace('\\\\', '/')
                if (ignoredPrefixes.any { rel.startsWith(it) }) return@forEach
                if (file.length() <= 5 * 1024 * 1024L) {
                    map[rel] = sha256Short(file.readBytes())
                }
            }
        return map
    }

    private fun loadState(projectDir: File): GitSnapshotState {
        val file = stateFile(projectDir)
        if (!file.exists()) return GitSnapshotState()
        return runCatching {
            json.decodeFromString<GitSnapshotState>(file.readText())
        }.getOrDefault(GitSnapshotState())
    }

    private fun saveState(projectDir: File, state: GitSnapshotState) {
        val file = stateFile(projectDir)
        file.parentFile?.mkdirs()
        file.writeText(json.encodeToString(state))
    }

    private fun sha256Short(text: String): String = sha256Short(text.toByteArray(Charsets.UTF_8))

    private fun sha256Short(bytes: ByteArray): String {
        val digest = MessageDigest.getInstance("SHA-256").digest(bytes)
        return digest.take(4).joinToString("") { "%02x".format(it) }
    }
}
""",
    }
