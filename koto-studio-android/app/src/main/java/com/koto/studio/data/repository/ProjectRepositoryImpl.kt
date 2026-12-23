package com.koto.studio.data.repository

import com.koto.studio.data.local.ProjectDao
import com.koto.studio.data.local.ProjectEntity
import com.koto.studio.domain.model.ProjectRecord
import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.domain.repository.ProjectRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map

class ProjectRepositoryImpl(
    private val dao: ProjectDao
) : ProjectRepository {

    override fun observeProjects(): Flow<List<ProjectRecord>> =
        dao.observeAll().map { list -> list.map { it.toDomain() } }

    override suspend fun getById(id: String): ProjectRecord? = dao.findById(id)?.toDomain()

    override suspend fun upsert(project: ProjectRecord) {
        dao.upsert(project.toEntity())
    }

    override suspend fun rename(id: String, newName: String) {
        dao.rename(id, newName.trim())
    }

    override suspend fun toggleFavorite(id: String, favorite: Boolean) {
        dao.setFavorite(id, favorite)
    }

    override suspend fun removeFromRecents(id: String) {
        dao.deleteById(id)
    }

    private fun ProjectEntity.toDomain() = ProjectRecord(
        id = id,
        name = name,
        language = language,
        locationUri = locationUri,
        modifiedAtMillis = modifiedAtMillis,
        isFavorite = isFavorite,
        templateType = runCatching { ProjectTemplateType.valueOf(templateType) }
            .getOrDefault(ProjectTemplateType.EMPTY)
    )

    private fun ProjectRecord.toEntity() = ProjectEntity(
        id = id,
        name = name,
        language = language,
        locationUri = locationUri,
        modifiedAtMillis = modifiedAtMillis,
        isFavorite = isFavorite,
        templateType = templateType.name
    )
}
