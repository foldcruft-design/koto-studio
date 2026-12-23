package com.koto.studio.domain.model

import kotlinx.serialization.Serializable

@Serializable
enum class ProjectTemplateType(
    val title: String,
    val primaryLanguage: String,
    val description: String,
    val localBuildSupported: Boolean = false
) {
    EMPTY("Пустой проект", "Polyglot", "Чистая папка проекта без шаблонного кода"),
    PYTHON("Python", "Python", "Скрипт main.py и requirements.txt (опционально)"),
    WEB("HTML / CSS / JS", "HTML", "Веб-проект с предпросмотром (опционально)", localBuildSupported = true),
    KOTLIN("Kotlin", "Kotlin", "Исходник Main.kt и Gradle (опционально)"),
    JAVA("Java", "Java", "Класс Main.java и src/ (опционально)"),
    NODE_JS("Node.js", "JavaScript", "package.json и index.js (опционально)"),
    ANDROID_KOTLIN("Android Kotlin", "Kotlin", "Структура Compose-проекта (опционально)"),
    CPP("C++", "C++", "main.cpp и CMakeLists.txt (опционально)"),
    JSON("JSON", "JSON", "data.json и schema.json (опционально)")
}

@Serializable
data class ProjectRecord(
    val id: String,
    val name: String,
    val language: String,
    val locationUri: String,
    val modifiedAtMillis: Long,
    val isFavorite: Boolean = false,
    val templateType: ProjectTemplateType = ProjectTemplateType.EMPTY
)

data class FileNode(
    val id: String,
    val name: String,
    val relativePath: String,
    val isDirectory: Boolean,
    val sizeBytes: Long,
    val lastModifiedMillis: Long,
    val children: List<FileNode> = emptyList()
)

data class FileHistoryEntry(
    val id: Long = 0,
    val projectId: String,
    val relativePath: String,
    val content: String,
    val savedAtMillis: Long,
    val note: String
)

data class UnsavedDraft(
    val fileKey: String,
    val projectId: String,
    val relativePath: String,
    val content: String,
    val updatedAtMillis: Long
)

enum class FileSortMode {
    NAME_ASC,
    NAME_DESC,
    MODIFIED_DESC,
    SIZE_DESC
}
