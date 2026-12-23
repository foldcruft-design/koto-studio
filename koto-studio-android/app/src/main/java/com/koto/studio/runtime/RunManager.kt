package com.koto.studio.runtime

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
                ch == '"' || ch == '\'' -> quote = ch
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
                pythonRuntime.appendBuildMessage("[Run] ${cap.displayName}: ${cap.limitationNote}\n")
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
