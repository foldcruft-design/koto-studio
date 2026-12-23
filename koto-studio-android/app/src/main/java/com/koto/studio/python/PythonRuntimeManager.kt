package com.koto.studio.python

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
            append(ConsoleStreamType.STDERR, "Файл не найден: ${scriptFile.absolutePath}\n")
            _state.value = RunState.FAILED
            return
        }

        _state.value = RunState.STARTING
        append(
            ConsoleStreamType.SYSTEM,
            "[Run] ${scriptFile.name}${if (arguments.isNotEmpty()) " " + arguments.joinToString(" ") else ""}\n"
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
                            val nl = stdoutBuffer.indexOf("\n")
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
                                append(ConsoleStreamType.STDOUT, line + "\n")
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
                append(ConsoleStreamType.STDERR, "Ошибка среды Python: ${t.message ?: t.javaClass.simpleName}\n")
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
            append(ConsoleStreamType.SYSTEM, "\n[Процесс завершился с кодом $exitCode]\n")
        }
    }

    fun submitInput(line: String) {
        if (_state.value != RunState.WAITING_FOR_INPUT && _state.value != RunState.RUNNING) return
        append(ConsoleStreamType.STDIN_ECHO, "$line\n")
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
