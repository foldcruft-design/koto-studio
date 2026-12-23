package com.koto.studio.settings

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
