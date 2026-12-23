"""Generates real Python runtime (Chaquopy), RunManager, PyPI Package Manager, TextMate Manager, and entry-file/session helpers for Koto Studio 0.2."""

from typing import Dict


def get_v2_kotlin_files() -> Dict[str, str]:
    base = "app/src/main/java/com/koto/studio"
    return {
        f"{base}/domain/model/RuntimeModels.kt": """package com.koto.studio.domain.model

import kotlinx.serialization.Serializable

@Serializable
enum class ConsoleStreamType {
    STDOUT,
    STDERR,
    STDIN_ECHO,
    SYSTEM,
    BUILD
}

@Serializable
data class ConsoleEntry(
    val id: Long,
    val stream: ConsoleStreamType,
    val text: String,
    val timestampMillis: Long = System.currentTimeMillis()
)

@Serializable
enum class RunState {
    IDLE,
    STARTING,
    RUNNING,
    WAITING_FOR_INPUT,
    STOPPING,
    FINISHED,
    FAILED
}

@Serializable
enum class RuntimeKind(val displayName: String) {
    PYTHON_CHAQUOPY("Python 3.12 (Chaquopy ARM64)"),
    WEB_PREVIEW("Web Preview (HTML/CSS/JS)"),
    UNAVAILABLE("Среда исполнения отсутствует")
}

@Serializable
data class RunConfiguration(
    val projectId: String,
    val entryRelativePath: String,
    val arguments: String = "",
    val workingDirectoryRelative: String = "",
    val runtimeKind: RuntimeKind = RuntimeKind.PYTHON_CHAQUOPY
)

@Serializable
enum class PackageCompatibility {
    PURE_PYTHON_RUNTIME_OK,
    BUNDLED_IN_APK,
    NATIVE_BUILD_TIME_ONLY,
    UNKNOWN
}

@Serializable
data class PyPiPackageInfo(
    val name: String,
    val latestVersion: String,
    val summary: String,
    val availableVersions: List<String> = emptyList(),
    val requiresDist: List<String> = emptyList(),
    val compatibility: PackageCompatibility = PackageCompatibility.UNKNOWN,
    val wheelUrl: String? = null,
    val wheelFileName: String? = null,
    val wheelSha256: String? = null,
    val compatibilityNote: String = ""
)

@Serializable
data class InstalledPackageRecord(
    val name: String,
    val version: String,
    val source: String, // "runtime-pypi" or "bundled-chaquopy"
    val installedAtMillis: Long = System.currentTimeMillis(),
    val files: List<String> = emptyList(),
    val dependencies: List<String> = emptyList()
)

@Serializable
data class PackageOperationState(
    val busy: Boolean = false,
    val packageName: String = "",
    val stage: String = "",
    val progressPercent: Int = 0,
    val lastError: String? = null,
    val lastLog: String? = null
)

@Serializable
data class ProjectSessionState(
    val openRelativePaths: List<String> = emptyList(),
    val activeRelativePath: String? = null,
    val cursorByPath: Map<String, String> = emptyMap() // "line:column"
)
""",
        f"{base}/python/PythonRuntimeManager.kt": """package com.koto.studio.python

import android.content.Context
import com.chaquo.python.PyObject
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform
import com.koto.studio.domain.model.ConsoleEntry
import com.koto.studio.domain.model.ConsoleStreamType
import com.koto.studio.domain.model.RunState
import com.koto.studio.preview.KOTO_TURTLE_PREFIX
import com.koto.studio.preview.TurtleCommand
import com.koto.studio.preview.TurtleCommandParser
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.io.File
import java.util.concurrent.LinkedBlockingQueue
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.atomic.AtomicLong

/**
 * Callback bridge passed into Chaquopy's koto_runner.py.
 * Kept from R8 shrinking via proguard-rules.pro.
 */
class PythonExecutionSink(
    private val cancelled: AtomicBoolean,
    private val inputQueue: LinkedBlockingQueue<String>,
    private val onStdoutCallback: (String) -> Unit,
    private val onStderrCallback: (String) -> Unit,
    private val onWaitingInputCallback: (String) -> Unit
) {
    fun onStdout(text: String) {
        onStdoutCallback(text)
    }

    fun onStderr(text: String) {
        onStderrCallback(text)
    }

    fun onRequestInput(prompt: String): String? {
        onWaitingInputCallback(prompt)
        while (!cancelled.get()) {
            val line = try {
                inputQueue.poll(120, TimeUnit.MILLISECONDS)
            } catch (_: InterruptedException) {
                return null
            }
            if (line != null) return line
        }
        return null
    }

    fun isCancelled(): Boolean = cancelled.get()
}

/**
 * Real embedded CPython 3.12 runtime powered by Chaquopy (ARM64 + x86_64).
 * Zero regex simulation: executes real .py files with real stdout, stderr,
 * interactive input(), multi-file imports, UTF-8, argv, cwd, env vars, traceback,
 * Turtle Canvas command stream, and stop/restart.
 */
class PythonRuntimeManager(private val context: Context) {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val entryId = AtomicLong(1L)
    private val cancelled = AtomicBoolean(false)
    private val inputQueue = LinkedBlockingQueue<String>()
    private var activeJob: Job? = null
    private var lastRequest: Triple<File, File, List<String>>? = null
    private var lastSitePackages: File? = null
    private var lastEnvVars: Map<String, String> = emptyMap()

    private val _state = MutableStateFlow(RunState.IDLE)
    val state: StateFlow<RunState> = _state.asStateFlow()

    private val _console = MutableStateFlow<List<ConsoleEntry>>(emptyList())
    val console: StateFlow<List<ConsoleEntry>> = _console.asStateFlow()

    private val _turtleCommands = MutableStateFlow<List<TurtleCommand>>(emptyList())
    val turtleCommands: StateFlow<List<TurtleCommand>> = _turtleCommands.asStateFlow()

    private val _pendingPrompt = MutableStateFlow<String?>(null)
    val pendingPrompt: StateFlow<String?> = _pendingPrompt.asStateFlow()

    private val _lastExitCode = MutableStateFlow<Int?>(null)
    val lastExitCode: StateFlow<Int?> = _lastExitCode.asStateFlow()

    @Synchronized
    private fun ensurePythonStarted(): Python {
        if (!Python.isStarted()) {
            Python.start(AndroidPlatform(context.applicationContext))
        }
        return Python.getInstance()
    }

    fun getRuntimeVersionInfo(): String = runCatching {
        val py = ensurePythonStarted()
        val info: PyObject = py.getModule("koto_runner").callAttr("get_runtime_info")
        val version = info.callAttr("get", "version")?.toString()?.lineSequence()?.firstOrNull().orEmpty()
        "Python $version (Chaquopy 17.2)"
    }.getOrElse { ex ->
        "Python недоступен: ${ex.message}"
    }

    fun runScript(
        scriptFile: File,
        workingDir: File,
        sitePackagesDir: File?,
        arguments: List<String>,
        envVars: Map<String, String> = emptyMap()
    ) {
        stop()
        lastRequest = Triple(scriptFile, workingDir, arguments)
        lastSitePackages = sitePackagesDir
        lastEnvVars = envVars
        cancelled.set(false)
        inputQueue.clear()
        _pendingPrompt.value = null
        _lastExitCode.value = null
        _turtleCommands.value = emptyList()

        if (!scriptFile.exists()) {
            append(ConsoleStreamType.STDERR, "Файл не найден: ${scriptFile.absolutePath}\\n")
            _state.value = RunState.FAILED
            return
        }

        _state.value = RunState.STARTING
        append(
            ConsoleStreamType.SYSTEM,
            "[Run] ${scriptFile.name}${if (arguments.isNotEmpty()) " " + arguments.joinToString(" ") else ""}\\n"
        )

        val stdoutBuffer = StringBuilder()
        activeJob = scope.launch {
            _state.value = RunState.RUNNING
            val sink = PythonExecutionSink(
                cancelled = cancelled,
                inputQueue = inputQueue,
                onStdoutCallback = { text ->
                    synchronized(stdoutBuffer) {
                        stdoutBuffer.append(text)
                        while (true) {
                            val nl = stdoutBuffer.indexOf("\\n")
                            if (nl < 0) break
                            val line = stdoutBuffer.substring(0, nl)
                            stdoutBuffer.delete(0, nl + 1)
                            if (line.startsWith(KOTO_TURTLE_PREFIX)) {
                                val cmd = TurtleCommandParser.parseLine(line)
                                if (cmd != null) {
                                    if (cmd.op == "clear") {
                                        _turtleCommands.value = emptyList()
                                    } else {
                                        _turtleCommands.update { (it + cmd).takeLast(5000) }
                                    }
                                }
                            } else {
                                append(ConsoleStreamType.STDOUT, line + "\\n")
                            }
                        }
                        val pending = stdoutBuffer.toString()
                        val mightBeTurtle = pending.startsWith(KOTO_TURTLE_PREFIX) || KOTO_TURTLE_PREFIX.startsWith(pending)
                        if (pending.isNotEmpty() && !mightBeTurtle) {
                            append(ConsoleStreamType.STDOUT, pending)
                            stdoutBuffer.clear()
                        }
                    }
                },
                onStderrCallback = { text -> append(ConsoleStreamType.STDERR, text) },
                onWaitingInputCallback = { prompt ->
                    _pendingPrompt.value = prompt
                    _state.value = RunState.WAITING_FOR_INPUT
                }
            )
            val exitCode = try {
                val py = ensurePythonStarted()
                val runner = py.getModule("koto_runner")
                val pyArgs = py.builtins.callAttr("list")
                arguments.forEach { pyArgs.callAttr("append", it) }
                val pyEnv = py.builtins.callAttr("dict")
                envVars.forEach { (k, v) -> pyEnv.callAttr("__setitem__", k, v) }
                val res = runner.callAttr(
                    "run_script",
                    scriptFile.absolutePath,
                    workingDir.absolutePath,
                    sitePackagesDir?.absolutePath ?: "",
                    pyArgs,
                    sink,
                    pyEnv
                )
                res.toInt()
            } catch (t: Throwable) {
                append(ConsoleStreamType.STDERR, "Ошибка среды Python: ${t.message ?: t.javaClass.simpleName}\\n")
                1
            } finally {
                _pendingPrompt.value = null
            }

            _lastExitCode.value = exitCode
            _state.value = when {
                exitCode == 0 -> RunState.FINISHED
                cancelled.get() || exitCode == 130 -> RunState.IDLE
                else -> RunState.FAILED
            }
            append(ConsoleStreamType.SYSTEM, "\\n[Процесс завершился с кодом $exitCode]\\n")
        }
    }

    fun submitInput(line: String) {
        if (_state.value != RunState.WAITING_FOR_INPUT && _state.value != RunState.RUNNING) return
        append(ConsoleStreamType.STDIN_ECHO, "$line\\n")
        _pendingPrompt.value = null
        _state.value = RunState.RUNNING
        inputQueue.offer(line)
    }

    fun stop() {
        val job = activeJob
        if (job != null && job.isActive) {
            _state.value = RunState.STOPPING
            cancelled.set(true)
            inputQueue.offer("")
            job.cancel()
        }
        _pendingPrompt.value = null
    }

    fun restart() {
        val req = lastRequest ?: return
        runScript(req.first, req.second, lastSitePackages, req.third, lastEnvVars)
    }

    fun clearTurtleCommands() {
        _turtleCommands.value = emptyList()
    }

    fun clearConsole() {
        _console.value = emptyList()
    }

    fun appendSystemMessage(text: String) {
        append(ConsoleStreamType.SYSTEM, text)
    }

    fun appendBuildMessage(text: String) {
        append(ConsoleStreamType.BUILD, text)
    }

    fun exportPlainText(): String = _console.value.joinToString(separator = "") { it.text }

    private fun append(stream: ConsoleStreamType, text: String) {
        val entry = ConsoleEntry(id = entryId.getAndIncrement(), stream = stream, text = text)
        _console.update { current ->
            val next = current + entry
            if (next.size > 1500) next.takeLast(1200) else next
        }
    }
}
""",
        f"{base}/runtime/EntryFileSelector.kt": """package com.koto.studio.runtime

import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.ProjectTemplateType

/**
 * Picks the best source file to open automatically when a project is launched.
 */
object EntryFileSelector {
    private val GENERAL_PRIORITY = listOf(
        "main.py",
        "app.py",
        "index.html",
        "Main.kt",
        "MainActivity.kt",
        "Main.java",
        "index.js",
        "index.ts",
        "main.cpp",
        "main.c",
        "main.rs",
        "main.go",
        "data.json",
        "README.md"
    )

    fun selectBestEntry(
        files: List<FileNode>,
        templateType: ProjectTemplateType
    ): FileNode? {
        val flat = flattenFiles(files)
        if (flat.isEmpty()) return null

        val preferredNames = when (templateType) {
            ProjectTemplateType.PYTHON -> listOf("main.py", "app.py") + GENERAL_PRIORITY
            ProjectTemplateType.WEB -> listOf("index.html", "app.js", "styles.css") + GENERAL_PRIORITY
            ProjectTemplateType.NODE_JS -> listOf("index.js", "app.js", "package.json") + GENERAL_PRIORITY
            ProjectTemplateType.KOTLIN, ProjectTemplateType.ANDROID_KOTLIN ->
                listOf("Main.kt", "MainActivity.kt") + GENERAL_PRIORITY
            ProjectTemplateType.JAVA -> listOf("Main.java") + GENERAL_PRIORITY
            ProjectTemplateType.CPP -> listOf("main.cpp", "main.c") + GENERAL_PRIORITY
            ProjectTemplateType.JSON -> listOf("data.json") + GENERAL_PRIORITY
            ProjectTemplateType.EMPTY -> GENERAL_PRIORITY
        }

        for (target in preferredNames) {
            val match = flat.firstOrNull { it.name.equals(target, ignoreCase = true) }
            if (match != null) return match
        }
        return flat.firstOrNull { !it.name.startsWith(".") } ?: flat.firstOrNull()
    }

    private fun flattenFiles(nodes: List<FileNode>): List<FileNode> {
        val result = mutableListOf<FileNode>()
        for (node in nodes) {
            if (node.isDirectory) {
                result.addAll(flattenFiles(node.children))
            } else {
                result.add(node)
            }
        }
        return result
    }
}
""",
        f"{base}/runtime/RunManager.kt": """package com.koto.studio.runtime

import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.RunConfiguration
import com.koto.studio.domain.model.RuntimeKind
import com.koto.studio.editor.LanguageDetector
import com.koto.studio.python.PythonRuntimeManager
import java.io.File

sealed interface RunDispatchResult {
    data object StartedPython : RunDispatchResult
    data class OpenWebPreview(val entryFileName: String) : RunDispatchResult
    data class MissingRuntime(val language: CodeLanguage, val requiredComponent: String) : RunDispatchResult
}

/**
 * Routes the Run action strictly by language/configuration instead of always opening Web Preview.
 */
class RunManager(
    private val pythonRuntime: PythonRuntimeManager
) {
    fun resolveRuntime(language: CodeLanguage): RuntimeKind = when (language) {
        CodeLanguage.PYTHON -> RuntimeKind.PYTHON_CHAQUOPY
        CodeLanguage.HTML, CodeLanguage.CSS, CodeLanguage.JAVASCRIPT -> RuntimeKind.WEB_PREVIEW
        else -> RuntimeKind.UNAVAILABLE
    }

    fun buildDefaultConfig(projectId: String, entryRelativePath: String): RunConfiguration {
        val lang = LanguageDetector.detectFromFileName(entryRelativePath)
        return RunConfiguration(
            projectId = projectId,
            entryRelativePath = entryRelativePath,
            runtimeKind = resolveRuntime(lang)
        )
    }

    fun parseArguments(raw: String): List<String> {
        if (raw.isBlank()) return emptyList()
        val result = mutableListOf<String>()
        val current = StringBuilder()
        var quote: Char? = null
        for (ch in raw.trim()) {
            when {
                quote != null -> {
                    if (ch == quote) quote = null else current.append(ch)
                }
                ch == '"' || ch == '\\'' -> quote = ch
                ch.isWhitespace() -> {
                    if (current.isNotEmpty()) {
                        result.add(current.toString())
                        current.clear()
                    }
                }
                else -> current.append(ch)
            }
        }
        if (current.isNotEmpty()) result.add(current.toString())
        return result
    }

    fun execute(projectDir: File, config: RunConfiguration, envVars: Map<String, String> = emptyMap()): RunDispatchResult {
        val language = LanguageDetector.detectFromFileName(config.entryRelativePath)
        return when (resolveRuntime(language)) {
            RuntimeKind.PYTHON_CHAQUOPY -> {
                val entryFile = FileSafetyUtils.resolveSafeChild(projectDir, config.entryRelativePath)
                val cwd = if (config.workingDirectoryRelative.isBlank()) {
                    projectDir
                } else {
                    FileSafetyUtils.resolveSafeChild(projectDir, config.workingDirectoryRelative)
                }
                val sitePackages = File(projectDir, ".koto-venv/site-packages")
                pythonRuntime.runScript(
                    scriptFile = entryFile,
                    workingDir = cwd,
                    sitePackagesDir = sitePackages,
                    arguments = parseArguments(config.arguments),
                    envVars = envVars
                )
                RunDispatchResult.StartedPython
            }
            RuntimeKind.WEB_PREVIEW -> {
                val entry = if (config.entryRelativePath.endsWith(".html", ignoreCase = true) ||
                    config.entryRelativePath.endsWith(".svg", ignoreCase = true) ||
                    config.entryRelativePath.endsWith(".md", ignoreCase = true)
                ) {
                    config.entryRelativePath
                } else {
                    "index.html"
                }
                RunDispatchResult.OpenWebPreview(entry)
            }
            RuntimeKind.UNAVAILABLE -> {
                val cap = LanguageProviderRegistry.forLanguage(language)
                pythonRuntime.appendBuildMessage("[Run] ${cap.displayName}: ${cap.limitationNote}\\n")
                RunDispatchResult.MissingRuntime(language, cap.limitationNote)
            }
        }
    }

    fun executeV2(
        projectId: String,
        projectDir: File,
        config: RunConfigurationV2,
        activeRelativePath: String?
    ): RunDispatchResult {
        val effective = when (config.mode) {
            RunTargetMode.CURRENT_FILE -> activeRelativePath?.takeIf { it.isNotBlank() } ?: config.entryRelativePath
            RunTargetMode.ENTRY_FILE -> config.entryRelativePath.ifBlank { activeRelativePath.orEmpty() }
        }
        val legacy = RunConfiguration(
            projectId = projectId,
            entryRelativePath = effective,
            arguments = config.arguments,
            workingDirectoryRelative = config.workingDirectoryRelative,
            runtimeKind = resolveRuntime(LanguageDetector.detectFromFileName(effective))
        )
        return execute(projectDir, legacy, config.envVars)
    }
}
""",
        f"{base}/packages/RequirementsParser.kt": """package com.koto.studio.packages

data class RequirementSpec(
    val name: String,
    val pinnedVersion: String? = null,
    val rawLine: String
)

/**
 * Parses standard requirements.txt lines, ignoring comments, blank lines, and pip flags.
 */
object RequirementsParser {
    private val SPEC_REGEX = Regex("^([A-Za-z0-9][A-Za-z0-9._-]*)(?:\\\\[[^]]*])?(?:==([A-Za-z0-9._+-]+)|[<>!=~]=?.*)?$")

    fun parse(content: String): List<RequirementSpec> =
        content.lineSequence()
            .map { it.substringBefore('#').trim() }
            .filter { it.isNotEmpty() && !it.startsWith("-") }
            .mapNotNull { line -> parseSingle(line) }
            .toList()

    fun parseSingle(raw: String): RequirementSpec? {
        val clean = raw.substringBefore(';').trim()
        if (clean.isEmpty()) return null
        val match = SPEC_REGEX.matchEntire(clean) ?: return null
        val name = match.groupValues[1].trim()
        val pinned = match.groupValues.getOrNull(2)?.takeIf { it.isNotBlank() }
        return RequirementSpec(name = name, pinnedVersion = pinned, rawLine = raw)
    }

    fun normalizeName(name: String): String =
        name.trim().lowercase().replace(Regex("[-_.]+"), "-")
}
""",
        f"{base}/packages/PyPiClient.kt": """package com.koto.studio.packages

import com.koto.studio.core.AppResult
import com.koto.studio.core.runAppCatching
import com.koto.studio.domain.model.PackageCompatibility
import com.koto.studio.domain.model.PyPiPackageInfo
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import java.io.InputStream
import java.net.HttpURLConnection
import java.net.URL

/**
 * Real PyPI REST JSON client (https://pypi.org/pypi/{pkg}/json).
 * Honestly classifies pure-Python wheels vs native C/C++ ARM64 wheels.
 */
object PyPiClient {
    private val json = Json { ignoreUnknownKeys = true }

    // Packages bundled offline in Chaquopy Gradle build (app/build.gradle.kts).
    val BUNDLED_IN_APK = setOf("requests", "rich", "sympy")

    // Well-known packages requiring native C/C++ compilation or Chaquopy prebuilt ARM64 wheels.
    val NATIVE_ARM64_PACKAGES = setOf("numpy", "pillow", "matplotlib", "scipy", "pandas", "opencv-python", "cryptography")

    fun fetchPackage(rawName: String, requestedVersion: String? = null): AppResult<PyPiPackageInfo> =
        runAppCatching {
            val normalized = RequirementsParser.normalizeName(rawName)
            require(normalized.isNotEmpty()) { "Введите имя пакета" }

            val stdlib = StdlibClassifier.classify(rawName)
            if (stdlib != null) {
                return@runAppCatching PyPiPackageInfo(
                    name = stdlib.name,
                    latestVersion = "stdlib (Python 3.12)",
                    summary = stdlib.description,
                    compatibility = PackageCompatibility.BUNDLED_IN_APK,
                    compatibilityNote = if (stdlib.hasTurtleCanvasShim) {
                        "Стандартный модуль (Tk недоступен на Android). В Koto Studio работает встроенный Turtle Canvas."
                    } else if (stdlib.requiresTkGui) {
                        "Требуется Tcl/Tk GUI — не поддерживается на Android и не устанавливается через PyPI."
                    } else {
                        "Встроен в стандартную библиотеку Python 3.12 — установка не требуется."
                    }
                )
            }

            val endpoint = if (requestedVersion.isNullOrBlank()) {
                "https://pypi.org/pypi/$normalized/json"
            } else {
                "https://pypi.org/pypi/$normalized/$requestedVersion/json"
            }

            val body = httpGetText(endpoint)
            val root = json.parseToJsonElement(body).jsonObject
            val info = root["info"]?.jsonObject ?: error("Некорректный ответ PyPI")
            val pkgName = info["name"]?.jsonPrimitive?.content ?: normalized
            val version = info["version"]?.jsonPrimitive?.content.orEmpty()
            val summary = info["summary"]?.jsonPrimitive?.content.orEmpty()

            val requiresDist = info["requires_dist"]?.jsonArray
                ?.mapNotNull { it.jsonPrimitive.content }
                ?.filter { !it.contains("extra ==") }
                .orEmpty()

            val releases = root["releases"]?.jsonObject?.keys
                ?.filter { it.isNotBlank() }
                ?.toList()
                ?.sortedDescending()
                ?.take(20)
                ?: listOf(version)

            val urlsArray = root["urls"]?.jsonArray.orEmpty()
            val pureWheel = urlsArray.map { it.jsonObject }.firstOrNull { entry ->
                val filename = entry["filename"]?.jsonPrimitive?.content.orEmpty()
                filename.endsWith("py3-none-any.whl") || filename.endsWith("py2.py3-none-any.whl")
            }

            val wheelUrl = pureWheel?.get("url")?.jsonPrimitive?.content
            val wheelFileName = pureWheel?.get("filename")?.jsonPrimitive?.content
            val wheelSha256 = pureWheel?.get("digests")?.jsonObject?.get("sha256")?.jsonPrimitive?.content

            val (compatibility, note) = when {
                normalized in BUNDLED_IN_APK ->
                    PackageCompatibility.BUNDLED_IN_APK to "Уже встроен в APK (Chaquopy 17.2)."
                pureWheel != null ->
                    PackageCompatibility.PURE_PYTHON_RUNTIME_OK to "Совместим: pure-Python wheel (устанавливается напрямую в проект)."
                normalized in NATIVE_ARM64_PACKAGES ->
                    PackageCompatibility.NATIVE_BUILD_TIME_ONLY to "Требуется нативная ARM64 сборка (C/C++). Нельзя установить как pure-Python wheel во время работы."
                else ->
                    PackageCompatibility.NATIVE_BUILD_TIME_ONLY to "Совместимый pure-Python wheel не найден на PyPI."
            }

            PyPiPackageInfo(
                name = pkgName,
                latestVersion = version,
                summary = summary,
                availableVersions = releases,
                requiresDist = requiresDist,
                compatibility = compatibility,
                wheelUrl = wheelUrl,
                wheelFileName = wheelFileName,
                wheelSha256 = wheelSha256,
                compatibilityNote = note
            )
        }

    fun downloadWheel(url: String, onProgress: (Int) -> Unit, consume: (InputStream) -> Unit) {
        val conn = (URL(url).openConnection() as HttpURLConnection).apply {
            connectTimeout = 15_000
            readTimeout = 30_000
            requestMethod = "GET"
            setRequestProperty("User-Agent", "KotoStudio/0.2 Android")
        }
        try {
            val code = conn.responseCode
            require(code in 200..299) { "Ошибка загрузки wheel: HTTP $code" }
            val total = conn.contentLengthLong
            conn.inputStream.use { raw ->
                val wrapped = object : InputStream() {
                    var readBytes = 0L
                    var lastPct = -1
                    override fun read(): Int {
                        val b = raw.read()
                        if (b >= 0) track(1)
                        return b
                    }
                    override fun read(b: ByteArray, off: Int, len: Int): Int {
                        val n = raw.read(b, off, len)
                        if (n > 0) track(n.toLong())
                        return n
                    }
                    private fun track(delta: Long) {
                        readBytes += delta
                        if (total > 0) {
                            val pct = ((readBytes * 100) / total).toInt().coerceIn(0, 100)
                            if (pct != lastPct) {
                                lastPct = pct
                                onProgress(pct)
                            }
                        }
                    }
                }
                consume(wrapped)
            }
            onProgress(100)
        } finally {
            conn.disconnect()
        }
    }

    private fun httpGetText(endpoint: String): String {
        val conn = (URL(endpoint).openConnection() as HttpURLConnection).apply {
            connectTimeout = 12_000
            readTimeout = 15_000
            requestMethod = "GET"
            setRequestProperty("Accept", "application/json")
            setRequestProperty("User-Agent", "KotoStudio/0.2 Android")
        }
        try {
            val code = conn.responseCode
            if (code == 404) error("Пакет или версия не найдены на PyPI (404)")
            require(code in 200..299) { "PyPI вернул ошибку HTTP $code" }
            return conn.inputStream.bufferedReader(Charsets.UTF_8).use { it.readText() }
        } finally {
            conn.disconnect()
        }
    }
}
""",
        f"{base}/packages/WheelInstaller.kt": """package com.koto.studio.packages

import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.domain.model.InstalledPackageRecord
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import java.io.File
import java.io.FileOutputStream
import java.io.InputStream
import java.security.MessageDigest
import java.util.zip.ZipEntry
import java.util.zip.ZipInputStream

/**
 * Safely unpacks verified pure-Python .whl files into an isolated per-project
 * `.koto-venv/site-packages` directory with Zip Slip protection and manifest tracking.
 */
object WheelInstaller {
    private val json = Json { prettyPrint = true; ignoreUnknownKeys = true }
    private const val MANIFEST_NAME = "koto_installed_packages.json"

    fun sitePackagesDir(projectDir: File): File =
        File(projectDir, ".koto-venv/site-packages")

    fun listInstalled(projectDir: File): List<InstalledPackageRecord> {
        val bundled = PyPiClient.BUNDLED_IN_APK.map { name ->
            InstalledPackageRecord(
                name = name,
                version = "APK-bundled",
                source = "bundled-chaquopy"
            )
        }
        val manifest = File(sitePackagesDir(projectDir), MANIFEST_NAME)
        val runtime = if (manifest.exists()) {
            runCatching {
                json.decodeFromString<List<InstalledPackageRecord>>(manifest.readText())
            }.getOrDefault(emptyList())
        } else emptyList()
        return bundled + runtime.sortedBy { it.name.lowercase() }
    }

    fun installWheelArchive(
        projectDir: File,
        packageName: String,
        version: String,
        dependencies: List<String>,
        expectedSha256: String?,
        wheelStream: InputStream
    ): InstalledPackageRecord {
        val siteDir = sitePackagesDir(projectDir).apply { mkdirs() }
        val tempFile = File.createTempFile("koto_whl_", ".whl")
        try {
            val digest = MessageDigest.getInstance("SHA-256")
            FileOutputStream(tempFile).use { fos ->
                val buf = ByteArray(8192)
                var read = wheelStream.read(buf)
                while (read > 0) {
                    digest.update(buf, 0, read)
                    fos.write(buf, 0, read)
                    read = wheelStream.read(buf)
                }
            }
            if (!expectedSha256.isNullOrBlank()) {
                val actual = digest.digest().joinToString("") { "%02x".format(it) }
                require(actual.equals(expectedSha256, ignoreCase = true)) {
                    "Контрольная сумма SHA-256 wheel не совпала! Установка прервана."
                }
            }

            // Clean older runtime version if upgrading
            uninstall(projectDir, packageName)

            val extractedFiles = mutableListOf<String>()
            ZipInputStream(tempFile.inputStream()).use { zis ->
                var entry: ZipEntry? = zis.nextEntry
                while (entry != null) {
                    if (!entry.isDirectory) {
                        val outFile = FileSafetyUtils.resolveSafeChild(siteDir, entry.name)
                        outFile.parentFile?.mkdirs()
                        FileOutputStream(outFile).use { out -> zis.copyTo(out) }
                        extractedFiles.add(entry.name)
                    }
                    zis.closeEntry()
                    entry = zis.nextEntry
                }
            }

            val record = InstalledPackageRecord(
                name = packageName,
                version = version,
                source = "runtime-pypi",
                files = extractedFiles,
                dependencies = dependencies
            )
            val current = readRuntimeManifest(siteDir)
                .filterNot { RequirementsParser.normalizeName(it.name) == RequirementsParser.normalizeName(packageName) }
            writeRuntimeManifest(siteDir, current + record)
            return record
        } finally {
            tempFile.delete()
        }
    }

    fun uninstall(projectDir: File, packageName: String): Boolean {
        val siteDir = sitePackagesDir(projectDir)
        if (!siteDir.exists()) return false
        val normalized = RequirementsParser.normalizeName(packageName)
        val current = readRuntimeManifest(siteDir)
        val target = current.firstOrNull { RequirementsParser.normalizeName(it.name) == normalized }
            ?: return false
        target.files.forEach { rel ->
            runCatching {
                val file = FileSafetyUtils.resolveSafeChild(siteDir, rel)
                if (file.exists()) file.delete()
            }
        }
        pruneEmptyDirs(siteDir)
        writeRuntimeManifest(siteDir, current.filterNot { it == target })
        return true
    }

    private fun readRuntimeManifest(siteDir: File): List<InstalledPackageRecord> {
        val manifest = File(siteDir, MANIFEST_NAME)
        if (!manifest.exists()) return emptyList()
        return runCatching {
            json.decodeFromString<List<InstalledPackageRecord>>(manifest.readText())
        }.getOrDefault(emptyList())
    }

    private fun writeRuntimeManifest(siteDir: File, records: List<InstalledPackageRecord>) {
        siteDir.mkdirs()
        File(siteDir, MANIFEST_NAME).writeText(json.encodeToString(records))
    }

    private fun pruneEmptyDirs(root: File) {
        root.walkBottomUp()
            .filter { it.isDirectory && it != root }
            .forEach { dir ->
                if (dir.listFiles().isNullOrEmpty()) dir.delete()
            }
    }
}
""",
        f"{base}/packages/PackageManagerController.kt": """package com.koto.studio.packages

import com.koto.studio.core.AppResult
import com.koto.studio.domain.model.InstalledPackageRecord
import com.koto.studio.domain.model.PackageCompatibility
import com.koto.studio.domain.model.PackageOperationState
import com.koto.studio.domain.model.PyPiPackageInfo
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.File

/**
 * Coordinates real PyPI lookup, recursive pure-Python wheel installation, upgrades,
 * uninstall, and requirements.txt installation for a specific project directory.
 */
class PackageManagerController(
    private val historyStore: InstallHistoryStore = InstallHistoryStore()
) {
    suspend fun search(query: String): AppResult<PyPiPackageInfo> =
        withContext(Dispatchers.IO) { PyPiClient.fetchPackage(query.trim()) }

    suspend fun install(
        projectDir: File,
        packageName: String,
        version: String? = null,
        onProgress: (PackageOperationState) -> Unit,
        visited: MutableSet<String> = mutableSetOf()
    ): AppResult<InstalledPackageRecord> = withContext(Dispatchers.IO) {
        val stdlib = StdlibClassifier.classify(packageName)
        if (stdlib != null) {
            historyStore.record(projectDir, stdlib.name, "stdlib", PackageHistoryAction.STDLIB_INFO, stdlib.description)
            val msg = if (stdlib.hasTurtleCanvasShim) {
                "turtle — модуль stdlib (Tk не поддерживается на Android). Используйте встроенный Turtle Canvas."
            } else {
                "${stdlib.name} входит в стандартную библиотеку Python 3.12 и не требует установки с PyPI."
            }
            onProgress(PackageOperationState(false, stdlib.name, "Встроенный модуль", 100, lastLog = msg))
            return@withContext AppResult.Failure(msg)
        }

        val normalized = RequirementsParser.normalizeName(packageName)
        if (!visited.add(normalized)) {
            return@withContext AppResult.Failure("Циклическая зависимость пропущена: $packageName")
        }
        onProgress(PackageOperationState(true, packageName, "Запрос метаданных PyPI…", 10))
        val infoRes = PyPiClient.fetchPackage(normalized, version)
        if (infoRes is AppResult.Failure) {
            historyStore.record(projectDir, packageName, version.orEmpty(), PackageHistoryAction.ERROR, infoRes.message)
            onProgress(PackageOperationState(false, packageName, "Ошибка", 0, lastError = infoRes.message))
            return@withContext infoRes
        }
        val info = (infoRes as AppResult.Success).value
        when (info.compatibility) {
            PackageCompatibility.BUNDLED_IN_APK -> {
                val rec = InstalledPackageRecord(info.name, "APK-bundled", "bundled-chaquopy")
                onProgress(PackageOperationState(false, info.name, "Готово", 100, lastLog = "${info.name} уже встроен в APK (Chaquopy)."))
                AppResult.Success(rec)
            }
            PackageCompatibility.NATIVE_BUILD_TIME_ONLY, PackageCompatibility.UNKNOWN -> {
                val msg = "${info.name}: ${info.compatibilityNote}"
                historyStore.record(projectDir, info.name, info.latestVersion, PackageHistoryAction.ERROR, msg)
                onProgress(PackageOperationState(false, info.name, "Несовместим для runtime", 0, lastError = msg))
                AppResult.Failure(msg)
            }
            PackageCompatibility.PURE_PYTHON_RUNTIME_OK -> {
                val url = info.wheelUrl ?: return@withContext AppResult.Failure("Не найден URL wheel для ${info.name}")
                try {
                    onProgress(PackageOperationState(true, info.name, "Загрузка ${info.wheelFileName}…", 20))
                    var record: InstalledPackageRecord? = null
                    PyPiClient.downloadWheel(
                        url = url,
                        onProgress = { pct ->
                            onProgress(PackageOperationState(true, info.name, "Загрузка ${info.name} ($pct%)…", 20 + (pct * 60 / 100)))
                        },
                        consume = { stream ->
                            onProgress(PackageOperationState(true, info.name, "Проверка SHA-256 и распаковка…", 85))
                            record = WheelInstaller.installWheelArchive(
                                projectDir = projectDir,
                                packageName = info.name,
                                version = info.latestVersion,
                                dependencies = info.requiresDist.take(20),
                                expectedSha256 = info.wheelSha256,
                                wheelStream = stream
                            )
                        }
                    )
                    // Install pure-Python direct dependencies best-effort
                    for (depRaw in info.requiresDist.take(12)) {
                        val depSpec = RequirementsParser.parseSingle(depRaw) ?: continue
                        val depNorm = RequirementsParser.normalizeName(depSpec.name)
                        if (depNorm !in visited && depNorm !in PyPiClient.BUNDLED_IN_APK) {
                            install(projectDir, depSpec.name, depSpec.pinnedVersion, onProgress, visited)
                        }
                    }
                    val installed = record ?: error("Не удалось сохранить пакет ${info.name}")
                    historyStore.record(
                        projectDir,
                        installed.name,
                        installed.version,
                        PackageHistoryAction.INSTALL,
                        "Установлено (${installed.files.size} файлов)"
                    )
                    onProgress(
                        PackageOperationState(
                            busy = false,
                            packageName = info.name,
                            stage = "Установлено",
                            progressPercent = 100,
                            lastLog = "Установлен ${installed.name}==${installed.version} (${installed.files.size} файлов)"
                        )
                    )
                    AppResult.Success(installed)
                } catch (t: Throwable) {
                    val err = "Ошибка установки ${info.name}: ${t.message ?: t.javaClass.simpleName}"
                    historyStore.record(projectDir, info.name, info.latestVersion, PackageHistoryAction.ERROR, err)
                    onProgress(PackageOperationState(false, info.name, "Ошибка", 0, lastError = err))
                    AppResult.Failure(err, t)
                }
            }
        }
    }

    suspend fun installFromRequirements(
        projectDir: File,
        requirementsFile: File,
        onProgress: (PackageOperationState) -> Unit
    ): List<String> = withContext(Dispatchers.IO) {
        if (!requirementsFile.exists()) return@withContext listOf("requirements.txt не найден")
        val specs = RequirementsParser.parse(requirementsFile.readText())
        val logs = mutableListOf<String>()
        for (spec in specs) {
            val res = install(projectDir, spec.name, spec.pinnedVersion, onProgress)
            when (res) {
                is AppResult.Success -> logs.add("OK: ${spec.name} (${res.value.version})")
                is AppResult.Failure -> logs.add("ERR: ${spec.name} — ${res.message}")
            }
        }
        logs
    }
}
""",
        f"{base}/editor/TextMateManager.kt": """package com.koto.studio.editor

import android.content.Context
import android.util.Log
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.SyntaxColorScheme
import io.github.rosemoe.sora.langs.textmate.registry.FileProviderRegistry
import io.github.rosemoe.sora.langs.textmate.registry.GrammarRegistry
import io.github.rosemoe.sora.langs.textmate.registry.ThemeRegistry
import io.github.rosemoe.sora.langs.textmate.registry.model.ThemeModel
import io.github.rosemoe.sora.langs.textmate.registry.provider.AssetsFileResolver
import org.eclipse.tm4e.core.registry.IThemeSource

/**
 * Loads bundled offline TextMate grammars, language configs, and themes into Sora Editor 0.23.6.
 * Loads themes and grammars in isolated blocks so one asset issue cannot disable Python highlighting.
 */
object TextMateManager {
    private const val TAG = "KotoTextMate"

    @Volatile
    private var initialized = false

    @Volatile
    var lastError: String? = null
        private set

    val isReady: Boolean get() = initialized

    @Synchronized
    fun ensureInitialized(context: Context) {
        if (initialized) return
        val errors = mutableListOf<String>()
        val appAssets = context.applicationContext.assets
        runCatching {
            FileProviderRegistry.getInstance().addFileProvider(AssetsFileResolver(appAssets))
        }.onFailure {
            errors.add("FileProvider: ${it.message}")
            Log.e(TAG, "Failed to register AssetsFileResolver", it)
        }

        val themeRegistry = ThemeRegistry.getInstance()
        listOf(
            "koto-graphite" to true,
            "koto-amoled" to true,
            "nord" to true,
            "koto-silver" to false
        ).forEach { (name, isDark) ->
            runCatching {
                loadThemeAsset(themeRegistry, name, isDark)
            }.onFailure {
                errors.add("Theme $name: ${it.message}")
                Log.e(TAG, "Failed to load theme $name", it)
            }
        }
        runCatching { themeRegistry.setTheme("koto-graphite") }

        runCatching {
            val registry = GrammarRegistry.getInstance()
            registry.loadGrammars("textmate/languages.json")
            initialized = true
        }.onFailure {
            errors.add("Grammars: ${it.message}")
            Log.e(TAG, "Failed to load TextMate grammars", it)
        }

        lastError = if (errors.isEmpty()) null else errors.joinToString("; ")
    }

    private fun loadThemeAsset(registry: ThemeRegistry, name: String, isDark: Boolean) {
        val path = "textmate/themes/$name.json"
        val stream = FileProviderRegistry.getInstance().tryGetInputStream(path)
            ?: error("Asset not found: $path")
        stream.use { input ->
            registry.loadTheme(
                ThemeModel(
                    IThemeSource.fromInputStream(input, path, null),
                    name
                ).apply {
                    this.isDark = isDark
                }
            )
        }
    }

    fun selectTheme(themeMode: AppThemeMode, colorScheme: SyntaxColorScheme): String {
        val target = when (themeMode) {
            AppThemeMode.LIGHT -> "koto-silver"
            AppThemeMode.AMOLED -> "koto-amoled"
            AppThemeMode.NORD -> "nord"
            AppThemeMode.DARK, AppThemeMode.SYSTEM ->
                if (colorScheme == SyntaxColorScheme.NORD_SILVER) "nord"
                else if (colorScheme == SyntaxColorScheme.MINIMAL_MONO) "koto-graphite"
                else "koto-graphite"
        }
        runCatching { ThemeRegistry.getInstance().setTheme(target) }
        return target
    }

    fun scopeForLanguage(language: CodeLanguage): String? = when (language) {
        CodeLanguage.PYTHON -> "source.python"
        CodeLanguage.KOTLIN, CodeLanguage.GRADLE -> "source.kotlin"
        CodeLanguage.JAVASCRIPT -> "source.js"
        CodeLanguage.TYPESCRIPT -> "source.ts"
        CodeLanguage.HTML -> "text.html.basic"
        CodeLanguage.CSS -> "source.css"
        CodeLanguage.C -> "source.c"
        CodeLanguage.CPP -> "source.cpp"
        CodeLanguage.RUST -> "source.rust"
        CodeLanguage.GO -> "source.go"
        CodeLanguage.PHP -> "source.php"
        CodeLanguage.SQL -> "source.sql"
        CodeLanguage.JSON -> "source.json"
        CodeLanguage.XML -> "text.xml"
        CodeLanguage.YAML -> "source.yaml"
        CodeLanguage.MARKDOWN -> "text.html.markdown"
        CodeLanguage.BASH -> "source.shell"
        CodeLanguage.LUA -> "source.lua"
        CodeLanguage.DOCKERFILE -> "source.dockerfile"
        CodeLanguage.JAVA, CodeLanguage.PLAIN_TEXT -> null
    }
}
""",
        f"{base}/filesystem/ProjectFileOps.kt": """package com.koto.studio.filesystem

import com.koto.studio.core.AppResult
import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.core.runAppCatching
import java.io.File

/**
 * Full real local filesystem operations with path-traversal protection.
 */
object ProjectFileOps {
    fun createDirectory(projectDir: File, relativePath: String): AppResult<File> = runAppCatching {
        val target = FileSafetyUtils.resolveSafeChild(projectDir, relativePath)
        require(target.mkdirs() || target.isDirectory) { "Не удалось создать папку: $relativePath" }
        target
    }

    fun rename(projectDir: File, oldRelPath: String, newName: String): AppResult<File> = runAppCatching {
        require(FileSafetyUtils.isValidFileName(newName)) { "Недопустимое имя: $newName" }
        val source = FileSafetyUtils.resolveSafeChild(projectDir, oldRelPath)
        require(source.exists()) { "Файл не найден: $oldRelPath" }
        val parent = source.parentFile ?: projectDir
        val target = File(parent, newName.trim())
        require(!target.exists()) { "Уже существует: $newName" }
        require(source.renameTo(target)) { "Не удалось переименовать" }
        target
    }

    fun copy(projectDir: File, sourceRelPath: String, targetRelPath: String): AppResult<File> = runAppCatching {
        val src = FileSafetyUtils.resolveSafeChild(projectDir, sourceRelPath)
        val dst = FileSafetyUtils.resolveSafeChild(projectDir, targetRelPath)
        require(src.exists()) { "Источник не найден: $sourceRelPath" }
        dst.parentFile?.mkdirs()
        if (src.isDirectory) src.copyRecursively(dst, overwrite = false)
        else src.copyTo(dst, overwrite = false)
        dst
    }

    fun move(projectDir: File, sourceRelPath: String, targetDirRelPath: String): AppResult<File> = runAppCatching {
        val src = FileSafetyUtils.resolveSafeChild(projectDir, sourceRelPath)
        val dstDir = FileSafetyUtils.resolveSafeChild(projectDir, targetDirRelPath)
        require(src.exists()) { "Источник не найден: $sourceRelPath" }
        dstDir.mkdirs()
        val dst = File(dstDir, src.name)
        require(!dst.exists()) { "В папке назначения уже есть ${src.name}" }
        if (!src.renameTo(dst)) {
            if (src.isDirectory) src.copyRecursively(dst, overwrite = false)
            else src.copyTo(dst, overwrite = false)
            src.deleteRecursively()
        }
        dst
    }
}
""",
        f"{base}/settings/ProjectSessionStore.kt": """package com.koto.studio.settings

import android.content.Context
import com.koto.studio.domain.model.ProjectSessionState
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import java.io.File

/**
 * Persists open tabs, activeTabId, and cursor position per project across app restarts.
 */
class ProjectSessionStore(context: Context) {
    private val json = Json { ignoreUnknownKeys = true }
    private val dir = File(context.filesDir, "sessions").apply { mkdirs() }

    fun load(projectId: String): ProjectSessionState {
        val file = File(dir, "${projectId.replace(Regex("[^A-Za-z0-9_-]"), "_")}.json")
        if (!file.exists()) return ProjectSessionState()
        return runCatching {
            json.decodeFromString<ProjectSessionState>(file.readText())
        }.getOrDefault(ProjectSessionState())
    }

    fun save(projectId: String, state: ProjectSessionState) {
        val file = File(dir, "${projectId.replace(Regex("[^A-Za-z0-9_-]"), "_")}.json")
        runCatching {
            file.writeText(json.encodeToString(state))
        }
    }
}
""",
        f"{base}/ui/components/ConsoleAndPackagesPanel.kt": """package com.koto.studio.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectVerticalDragGestures
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material.icons.filled.CloseFullscreen
import androidx.compose.material.icons.filled.ContentCopy
import androidx.compose.material.icons.filled.DeleteOutline
import androidx.compose.material.icons.filled.ExpandLess
import androidx.compose.material.icons.filled.ExpandMore
import androidx.compose.material.icons.filled.OpenInFull
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Stop
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.ConsoleEntry
import com.koto.studio.domain.model.ConsoleStreamType
import com.koto.studio.domain.model.DiagnosticItem
import com.koto.studio.domain.model.DiagnosticSeverity
import androidx.compose.foundation.layout.PaddingValues
import com.koto.studio.domain.model.RunState
import com.koto.studio.domain.model.TerminalColorScheme
import com.koto.studio.ui.theme.KotoPalette

enum class BottomPanelTab(val label: String) {
    OUTPUT("Вывод"),
    TERMINAL("Терминал"),
    PROBLEMS("Ошибки"),
    BUILD("Сборка")
}

enum class ConsoleSheetState {
    COLLAPSED,
    PARTIAL,
    EXPANDED,
    FULLSCREEN
}

@Composable
fun IdeBottomPanel(
    selectedTab: BottomPanelTab,
    sheetState: ConsoleSheetState,
    consoleEntries: List<ConsoleEntry>,
    runState: RunState,
    pendingPrompt: String?,
    diagnostics: List<DiagnosticItem>,
    terminalFontSizeSp: Int = 12,
    terminalColorScheme: TerminalColorScheme = TerminalColorScheme.GRAPHITE,
    autoScroll: Boolean = true,
    onSelectTab: (BottomPanelTab) -> Unit,
    onSetSheetState: (ConsoleSheetState) -> Unit,
    onInputFocusChanged: (Boolean) -> Unit = {},
    onSubmitInput: (String) -> Unit,
    onStopRun: () -> Unit,
    onRestartRun: () -> Unit,
    onClearConsole: () -> Unit,
    onDiagnosticClick: (DiagnosticItem) -> Unit,
    modifier: Modifier = Modifier
) {
    // Hidden completely when collapsed so zero editor space is wasted before Run.
    if (sheetState == ConsoleSheetState.COLLAPSED) return

    val clipboard = LocalClipboardManager.current
    val density = LocalDensity.current
    val screenHeightDp = LocalConfiguration.current.screenHeightDp.toFloat()
    val partialHeightPx = with(density) { (screenHeightDp * 0.30f).coerceIn(170f, 270f).dp.toPx() }
    val expandedHeightPx = with(density) { (screenHeightDp * 0.56f).coerceIn(290f, 520f).dp.toPx() }
    val minHeightPx = with(density) { 120.dp.toPx() }
    var customHeightPx by remember { mutableFloatStateOf(0f) }

    val termSurfaceBg = when (terminalColorScheme) {
        TerminalColorScheme.GRAPHITE -> MaterialTheme.colorScheme.surface
        TerminalColorScheme.HIGH_CONTRAST -> Color(0xFF0A0C10)
        TerminalColorScheme.LIGHT -> Color(0xFFF3F6FA)
    }
    val termViewportBg = when (terminalColorScheme) {
        TerminalColorScheme.GRAPHITE -> MaterialTheme.colorScheme.background
        TerminalColorScheme.HIGH_CONTRAST -> Color(0xFF000000)
        TerminalColorScheme.LIGHT -> Color(0xFFFFFFFF)
    }
    val termFg = when (terminalColorScheme) {
        TerminalColorScheme.GRAPHITE -> MaterialTheme.colorScheme.onSurface
        TerminalColorScheme.HIGH_CONTRAST -> Color(0xFFF5F7FA)
        TerminalColorScheme.LIGHT -> Color(0xFF1F2328)
    }
    val termMuted = when (terminalColorScheme) {
        TerminalColorScheme.GRAPHITE -> MaterialTheme.colorScheme.onSurfaceVariant
        TerminalColorScheme.HIGH_CONTRAST -> Color(0xFFA8B3C2)
        TerminalColorScheme.LIGHT -> Color(0xFF57606A)
    }

    val targetBodyHeightDp = when (sheetState) {
        ConsoleSheetState.COLLAPSED -> 0.dp
        ConsoleSheetState.PARTIAL -> {
            val px = if (customHeightPx > 0f) customHeightPx.coerceIn(minHeightPx, expandedHeightPx) else partialHeightPx
            with(density) { px.toDp() }
        }
        ConsoleSheetState.EXPANDED -> {
            val px = if (customHeightPx > 0f) customHeightPx.coerceIn(minHeightPx, expandedHeightPx) else expandedHeightPx
            with(density) { px.toDp() }
        }
        ConsoleSheetState.FULLSCREEN -> (screenHeightDp * 0.88f).dp
    }

    LaunchedEffect(sheetState) {
        customHeightPx = 0f
    }

    Column(
        modifier = modifier
            .fillMaxWidth()
            .background(termSurfaceBg)
    ) {
        HorizontalDivider(thickness = 1.dp, color = MaterialTheme.colorScheme.outline)

        // Drag handle bar (not needed in fullscreen, but still allows dragging down)
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(14.dp)
                .pointerInput(sheetState) {
                    detectVerticalDragGestures(
                        onDragStart = {
                            customHeightPx = when (sheetState) {
                                ConsoleSheetState.COLLAPSED -> 0f
                                ConsoleSheetState.PARTIAL -> partialHeightPx
                                ConsoleSheetState.EXPANDED -> expandedHeightPx
                                ConsoleSheetState.FULLSCREEN -> expandedHeightPx
                            }
                        },
                        onDragEnd = {
                            val h = customHeightPx
                            when {
                                h < minHeightPx * 0.85f -> onSetSheetState(ConsoleSheetState.COLLAPSED)
                                h > (partialHeightPx + expandedHeightPx) / 2f -> onSetSheetState(ConsoleSheetState.EXPANDED)
                                else -> onSetSheetState(ConsoleSheetState.PARTIAL)
                            }
                            customHeightPx = 0f
                        },
                        onDragCancel = { customHeightPx = 0f },
                        onVerticalDrag = { change, dragAmount ->
                            change.consume()
                            customHeightPx = (customHeightPx - dragAmount).coerceIn(0f, expandedHeightPx)
                        }
                    )
                },
            contentAlignment = Alignment.Center
        ) {
            Box(
                modifier = Modifier
                    .width(40.dp)
                    .height(3.5.dp)
                    .clip(RoundedCornerShape(2.dp))
                    .background(termMuted.copy(alpha = 0.6f))
            )
        }

        // Scrollable tab bar + high-contrast resize/close actions
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 6.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Row(
                modifier = Modifier
                    .weight(1f)
                    .horizontalScroll(rememberScrollState()),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(4.dp)
            ) {
                BottomPanelTab.entries.forEach { tab ->
                    val active = tab == selectedTab
                    val badge = if (tab == BottomPanelTab.PROBLEMS && diagnostics.isNotEmpty()) {
                        " (${diagnostics.size})"
                    } else ""
                    val dotColor = when {
                        tab == BottomPanelTab.PROBLEMS && diagnostics.any { it.severity == DiagnosticSeverity.ERROR } ->
                            KotoPalette.StopRed
                        (tab == BottomPanelTab.OUTPUT || tab == BottomPanelTab.TERMINAL) &&
                            (runState == RunState.RUNNING || runState == RunState.WAITING_FOR_INPUT) ->
                            KotoPalette.RunGreen
                        else -> null
                    }
                    Column(
                        modifier = Modifier
                            .clip(RoundedCornerShape(6.dp))
                            .clickable { onSelectTab(tab) }
                            .padding(horizontal = 10.dp, vertical = 6.dp),
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(4.dp)
                        ) {
                            if (dotColor != null) {
                                Box(
                                    modifier = Modifier
                                        .size(6.dp)
                                        .clip(RoundedCornerShape(3.dp))
                                        .background(dotColor)
                                )
                            }
                            Text(
                                text = tab.label + badge,
                                fontSize = 12.sp,
                                maxLines = 1,
                                softWrap = false,
                                fontWeight = if (active) FontWeight.SemiBold else FontWeight.Medium,
                                color = if (active) MaterialTheme.colorScheme.primary else termMuted
                            )
                        }
                        if (active) {
                            Spacer(Modifier.height(3.dp))
                            Box(
                                modifier = Modifier
                                    .width(24.dp)
                                    .height(2.dp)
                                    .background(MaterialTheme.colorScheme.primary)
                            )
                        }
                    }
                }
            }

            IconButton(
                onClick = {
                    val next = when (sheetState) {
                        ConsoleSheetState.PARTIAL -> ConsoleSheetState.FULLSCREEN
                        ConsoleSheetState.EXPANDED -> ConsoleSheetState.FULLSCREEN
                        ConsoleSheetState.FULLSCREEN -> ConsoleSheetState.PARTIAL
                        ConsoleSheetState.COLLAPSED -> ConsoleSheetState.PARTIAL
                    }
                    onSetSheetState(next)
                },
                modifier = Modifier.size(34.dp)
            ) {
                Icon(
                    imageVector = if (sheetState == ConsoleSheetState.FULLSCREEN) Icons.Default.CloseFullscreen
                    else Icons.Default.OpenInFull,
                    contentDescription = "На весь экран",
                    modifier = Modifier.size(17.dp),
                    tint = termFg
                )
            }
            IconButton(
                onClick = { onSetSheetState(ConsoleSheetState.COLLAPSED) },
                modifier = Modifier.size(34.dp)
            ) {
                Icon(
                    imageVector = Icons.Default.ExpandMore,
                    contentDescription = "Закрыть консоль",
                    modifier = Modifier.size(20.dp),
                    tint = termFg
                )
            }
        }

        // Body content
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(targetBodyHeightDp)
        ) {
            when (selectedTab) {
                BottomPanelTab.OUTPUT, BottomPanelTab.TERMINAL, BottomPanelTab.BUILD -> {
                    val filtered = when (selectedTab) {
                        BottomPanelTab.BUILD -> consoleEntries.filter {
                            it.stream == ConsoleStreamType.BUILD || it.stream == ConsoleStreamType.SYSTEM
                        }
                        BottomPanelTab.OUTPUT -> consoleEntries.filter {
                            it.stream != ConsoleStreamType.BUILD
                        }
                        else -> consoleEntries
                    }
                    val canAcceptStdin = runState == RunState.STARTING ||
                        runState == RunState.RUNNING ||
                        runState == RunState.WAITING_FOR_INPUT
                    ConsoleBody(
                        entries = filtered,
                        runState = runState,
                        pendingPrompt = pendingPrompt,
                        showInput = canAcceptStdin,
                        fontSizeSp = terminalFontSizeSp,
                        autoScroll = autoScroll,
                        viewportBg = termViewportBg,
                        fgColor = termFg,
                        mutedColor = termMuted,
                        onInputFocusChanged = onInputFocusChanged,
                        onCopyAll = {
                            clipboard.setText(AnnotatedString(filtered.joinToString("") { it.text }))
                        },
                        onClear = onClearConsole,
                        onStop = onStopRun,
                        onRestart = onRestartRun,
                        onSubmitInput = onSubmitInput
                    )
                }
                BottomPanelTab.PROBLEMS -> {
                    ProblemsBody(
                        diagnostics = diagnostics,
                        fgColor = termFg,
                        mutedColor = termMuted,
                        onDiagnosticClick = onDiagnosticClick
                    )
                }
            }
        }
    }
}

@Composable
private fun ConsoleBody(
    entries: List<ConsoleEntry>,
    runState: RunState,
    pendingPrompt: String?,
    showInput: Boolean,
    fontSizeSp: Int,
    autoScroll: Boolean,
    viewportBg: Color,
    fgColor: Color,
    mutedColor: Color,
    onInputFocusChanged: (Boolean) -> Unit,
    onCopyAll: () -> Unit,
    onClear: () -> Unit,
    onStop: () -> Unit,
    onRestart: () -> Unit,
    onSubmitInput: (String) -> Unit
) {
    var inputText by remember { mutableStateOf("") }
    val listState = rememberLazyListState()

    LaunchedEffect(entries.size, autoScroll) {
        if (autoScroll && entries.isNotEmpty()) {
            listState.animateScrollToItem(entries.lastIndex)
        }
    }

    Column(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 8.dp, vertical = 4.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = when (runState) {
                    RunState.STARTING -> "Запуск Python…"
                    RunState.RUNNING -> "Выполняется…"
                    RunState.WAITING_FOR_INPUT -> "Ожидание input()"
                    RunState.STOPPING -> "Остановка…"
                    RunState.FAILED -> "Завершено с ошибкой"
                    RunState.FINISHED -> "Выполнение завершено"
                    RunState.IDLE -> "Готово"
                },
                fontSize = 11.sp,
                fontWeight = FontWeight.Medium,
                color = when (runState) {
                    RunState.RUNNING, RunState.STARTING -> KotoPalette.RunGreen
                    RunState.WAITING_FOR_INPUT -> KotoPalette.WarningAmber
                    RunState.FAILED -> KotoPalette.StopRed
                    else -> mutedColor
                },
                modifier = Modifier.padding(start = 4.dp)
            )
            Row(verticalAlignment = Alignment.CenterVertically) {
                if (runState == RunState.RUNNING || runState == RunState.WAITING_FOR_INPUT || runState == RunState.STARTING) {
                    IconButton(onClick = onStop, modifier = Modifier.size(34.dp)) {
                        Icon(
                            Icons.Default.Stop,
                            contentDescription = "Остановить",
                            modifier = Modifier.size(18.dp),
                            tint = KotoPalette.StopRed
                        )
                    }
                }
                IconButton(onClick = onRestart, modifier = Modifier.size(34.dp)) {
                    Icon(
                        Icons.Default.Refresh,
                        contentDescription = "Перезапустить",
                        modifier = Modifier.size(18.dp),
                        tint = fgColor
                    )
                }
                IconButton(onClick = onCopyAll, modifier = Modifier.size(34.dp)) {
                    Icon(
                        Icons.Default.ContentCopy,
                        contentDescription = "Копировать вывод",
                        modifier = Modifier.size(17.dp),
                        tint = fgColor
                    )
                }
                IconButton(onClick = onClear, modifier = Modifier.size(34.dp)) {
                    Icon(
                        Icons.Default.DeleteOutline,
                        contentDescription = "Очистить консоль",
                        modifier = Modifier.size(18.dp),
                        tint = fgColor
                    )
                }
            }
        }

        // Scrollable monospace output viewport with generous bottom padding so no line clips
        LazyColumn(
            state = listState,
            contentPadding = PaddingValues(start = 10.dp, end = 10.dp, top = 8.dp, bottom = 18.dp),
            modifier = Modifier
                .weight(1f)
                .fillMaxWidth()
                .clip(RoundedCornerShape(8.dp))
                .background(viewportBg)
        ) {
            if (entries.isEmpty()) {
                item {
                    Text(
                        text = "Вывод программы появится здесь. Нажмите «Пуск».",
                        fontFamily = FontFamily.Monospace,
                        fontSize = fontSizeSp.sp,
                        color = mutedColor
                    )
                }
            } else {
                items(entries, key = { it.id }) { entry ->
                    val color = when (entry.stream) {
                        ConsoleStreamType.STDERR -> KotoPalette.StopRed
                        ConsoleStreamType.STDIN_ECHO -> KotoPalette.CalmBlue
                        ConsoleStreamType.SYSTEM -> KotoPalette.WarningAmber
                        ConsoleStreamType.BUILD -> KotoPalette.RunGreen
                        ConsoleStreamType.STDOUT -> fgColor
                    }
                    Text(
                        text = entry.text.trimEnd('\\n'),
                        color = color,
                        fontFamily = FontFamily.Monospace,
                        fontSize = fontSizeSp.sp,
                        lineHeight = (fontSizeSp + 5).sp
                    )
                }
            }
        }

        // Interactive stdin input shown ONLY while program is running / waiting for input
        if (showInput) {
            Spacer(Modifier.height(6.dp))
            Row(
                modifier = Modifier.fillMaxWidth().padding(bottom = 4.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(6.dp)
            ) {
                OutlinedTextField(
                    value = inputText,
                    onValueChange = { inputText = it },
                    singleLine = true,
                    placeholder = {
                        Text(
                            text = if (pendingPrompt != null) "input(): $pendingPrompt" else "Введите строку (stdin)…",
                            fontSize = 12.sp,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis
                        )
                    },
                    modifier = Modifier
                        .weight(1f)
                        .onFocusChanged { onInputFocusChanged(it.isFocused) }
                )
                IconButton(
                    onClick = {
                        onSubmitInput(inputText)
                        inputText = ""
                    }
                ) {
                    Icon(
                        Icons.AutoMirrored.Filled.Send,
                        contentDescription = "Отправить ввод",
                        tint = MaterialTheme.colorScheme.primary
                    )
                }
            }
        } else {
            Spacer(Modifier.height(4.dp))
        }
    }
}

@Composable
private fun ProblemsBody(
    diagnostics: List<DiagnosticItem>,
    fgColor: Color,
    mutedColor: Color,
    onDiagnosticClick: (DiagnosticItem) -> Unit
) {
    if (diagnostics.isEmpty()) {
        Box(
            modifier = Modifier.fillMaxWidth().padding(16.dp),
            contentAlignment = Alignment.Center
        ) {
            Text(
                text = "Ошибок и предупреждений не найдено.",
                fontSize = 13.sp,
                color = mutedColor
            )
        }
        return
    }
    LazyColumn(
        contentPadding = PaddingValues(horizontal = 10.dp, vertical = 8.dp),
        modifier = Modifier.fillMaxWidth(),
        verticalArrangement = Arrangement.spacedBy(4.dp)
    ) {
        items(diagnostics, key = { it.id }) { item ->
            val badgeColor = when (item.severity) {
                DiagnosticSeverity.ERROR -> KotoPalette.StopRed
                DiagnosticSeverity.WARNING -> KotoPalette.WarningAmber
                DiagnosticSeverity.INFO -> KotoPalette.CalmBlue
            }
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(8.dp))
                    .clickable { onDiagnosticClick(item) }
                    .background(MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.5f))
                    .padding(horizontal = 10.dp, vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                Box(
                    modifier = Modifier
                        .size(8.dp)
                        .clip(RoundedCornerShape(4.dp))
                        .background(badgeColor)
                )
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = item.message,
                        fontSize = 12.sp,
                        color = fgColor,
                        maxLines = 2,
                        overflow = TextOverflow.Ellipsis
                    )
                    Text(
                        text = "${item.fileName}:${item.line}:${item.column} · ${item.source}",
                        fontSize = 11.sp,
                        fontFamily = FontFamily.Monospace,
                        color = mutedColor,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis
                    )
                }
            }
        }
    }
}
""",
    }
