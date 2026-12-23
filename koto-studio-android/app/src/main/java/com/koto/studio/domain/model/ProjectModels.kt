package com.koto.studio.domain.model

import kotlinx.serialization.Serializable

@Serializable
enum class ProjectTemplateType(
    val title: String,
    val primaryLanguage: String,
    val description: String,
    val localBuildSupported: Boolean = false
) {
    EMPTY("Пустой проект", "Text", "Минимальная структура с README.md"),
    PYTHON("Python", "Python", "Скрипт main.py, requirements.txt и README.md"),
    WEB("HTML / CSS / JS", "HTML", "Готовый веб-проект с локальным предпросмотром", localBuildSupported = true),
    KOTLIN("Kotlin", "Kotlin", "Исходник Main.kt и конфигурация сборки"),
    JAVA("Java", "Java", "Класс Main.java и структура src/"),
    NODE_JS("Node.js", "JavaScript", "package.json, index.js и .gitignore"),
    ANDROID_KOTLIN("Android Kotlin", "Kotlin", "Базовая структура Kotlin/Compose проекта"),
    CPP("C++", "C++", "main.cpp, CMakeLists.txt и README.md"),
    JSON("JSON", "JSON", "data.json и schema.json для конфигураций")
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
