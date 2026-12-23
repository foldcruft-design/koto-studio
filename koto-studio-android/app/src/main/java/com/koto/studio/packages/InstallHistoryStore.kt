package com.koto.studio.packages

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
