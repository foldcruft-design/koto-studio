package com.koto.studio.runtime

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
        envVars.entries.joinToString("\n") { (k, v) -> "$k=$v" }

    fun inferRuntime(entryRelativePath: String): RuntimeKind {
        val lang = LanguageDetector.detectFromFileName(entryRelativePath)
        return LanguageProviderRegistry.forLanguage(lang).executionKind
    }
}
