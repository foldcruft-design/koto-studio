package com.koto.studio.domain.repository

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
