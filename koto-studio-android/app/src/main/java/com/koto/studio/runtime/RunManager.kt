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

    fun execute(projectDir: File, config: RunConfiguration): RunDispatchResult {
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
                    arguments = parseArguments(config.arguments)
                )
                RunDispatchResult.StartedPython
            }
            RuntimeKind.WEB_PREVIEW -> {
                val entry = if (config.entryRelativePath.endsWith(".html", ignoreCase = true)) {
                    config.entryRelativePath
                } else {
                    "index.html"
                }
                RunDispatchResult.OpenWebPreview(entry)
            }
            RuntimeKind.UNAVAILABLE -> {
                val needed = when (language) {
                    CodeLanguage.KOTLIN -> "Компилятор Kotlin/JVM (kotlinc + ART/DEX) — недоступен внутри APK 0.2; собирайте через Gradle на ПК или GitHub Actions."
                    CodeLanguage.JAVA -> "JDK (javac + dx/d8) — недоступен внутри APK 0.2; используйте Gradle/CI."
                    CodeLanguage.C, CodeLanguage.CPP -> "Clang/LLVM NDK toolchain для ARM64 — не встроен в APK 0.2."
                    CodeLanguage.RUST -> "Rust (cargo/rustc aarch64-linux-android) — не встроен в APK 0.2."
                    CodeLanguage.GO -> "Go compiler (GOOS=android GOARCH=arm64) — не встроен в APK 0.2."
                    CodeLanguage.TYPESCRIPT -> "Node.js + tsc — не встроены в APK 0.2."
                    CodeLanguage.PHP -> "PHP CLI ARM64 — не встроен в APK 0.2."
                    CodeLanguage.BASH -> "Shell/Termux окружение — системный запуск произвольных скриптов ограничен Android."
                    else -> "Среда исполнения для ${language.displayName} не встроена в Koto Studio 0.2."
                }
                pythonRuntime.appendBuildMessage("[Run] ${language.displayName}: $needed\n")
                RunDispatchResult.MissingRuntime(language, needed)
            }
        }
    }
}
