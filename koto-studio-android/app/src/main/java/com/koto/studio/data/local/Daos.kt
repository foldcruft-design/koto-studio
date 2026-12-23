package com.koto.studio.data.local

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import kotlinx.coroutines.flow.Flow

@Dao
interface ProjectDao {
    @Query("SELECT * FROM projects ORDER BY isFavorite DESC, modifiedAtMillis DESC")
    fun observeAll(): Flow<List<ProjectEntity>>

    @Query("SELECT * FROM projects WHERE id = :id LIMIT 1")
    suspend fun findById(id: String): ProjectEntity?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsert(entity: ProjectEntity)

    @Query("UPDATE projects SET name = :name WHERE id = :id")
    suspend fun rename(id: String, name: String)

    @Query("UPDATE projects SET isFavorite = :favorite WHERE id = :id")
    suspend fun setFavorite(id: String, favorite: Boolean)

    @Query("DELETE FROM projects WHERE id = :id")
    suspend fun deleteById(id: String)
}

@Dao
interface FileHistoryDao {
    @Insert
    suspend fun insert(entity: FileHistoryEntity)

    @Query(
        "SELECT * FROM file_history WHERE projectId = :projectId AND relativePath = :path " +
            "ORDER BY savedAtMillis DESC LIMIT 30"
    )
    suspend fun getForFile(projectId: String, path: String): List<FileHistoryEntity>
}

@Dao
interface UnsavedDraftDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsert(entity: UnsavedDraftEntity)

    @Query("SELECT * FROM unsaved_drafts WHERE projectId = :projectId")
    suspend fun getForProject(projectId: String): List<UnsavedDraftEntity>

    @Query("DELETE FROM unsaved_drafts WHERE fileKey = :fileKey")
    suspend fun deleteByKey(fileKey: String)
}
