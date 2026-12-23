package com.koto.studio.domain.model

import kotlinx.serialization.Serializable

@Serializable
enum class TrashItemKind {
    FILE,
    DIRECTORY,
    PROJECT
}

@Serializable
data class TrashItem(
    val id: String,
    val name: String,
    val kind: TrashItemKind,
    val originalPath: String,
    val trashedFolderName: String,
    val sizeBytes: Long,
    val fileCount: Int,
    val deletedAtMillis: Long,
    val projectId: String? = null,
    val projectLanguage: String? = null,
    val projectTemplateName: String? = null
)
