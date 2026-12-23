package com.koto.studio.data.repository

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
