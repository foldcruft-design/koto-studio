package com.koto.studio.data.local

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "projects")
data class ProjectEntity(
    @PrimaryKey val id: String,
    val name: String,
    val language: String,
    val locationUri: String,
    val modifiedAtMillis: Long,
    val isFavorite: Boolean,
    val templateType: String
)

@Entity(tableName = "file_history")
data class FileHistoryEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val projectId: String,
    val relativePath: String,
    val content: String,
    val savedAtMillis: Long,
    val note: String
)

@Entity(tableName = "unsaved_drafts")
data class UnsavedDraftEntity(
    @PrimaryKey val fileKey: String,
    val projectId: String,
    val relativePath: String,
    val content: String,
    val updatedAtMillis: Long
)
