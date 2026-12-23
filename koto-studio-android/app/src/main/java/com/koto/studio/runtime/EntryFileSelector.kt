package com.koto.studio.runtime

import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.ProjectTemplateType

/**
 * Picks the best source file to open automatically when a project is launched.
 */
object EntryFileSelector {
    private val GENERAL_PRIORITY = listOf(
        "main.py",
        "app.py",
        "index.html",
        "Main.kt",
        "MainActivity.kt",
        "Main.java",
        "index.js",
        "index.ts",
        "main.cpp",
        "main.c",
        "main.rs",
        "main.go",
        "data.json",
        "README.md"
    )

    fun selectBestEntry(
        files: List<FileNode>,
        templateType: ProjectTemplateType
    ): FileNode? {
        val flat = flattenFiles(files)
        if (flat.isEmpty()) return null

        val preferredNames = when (templateType) {
            ProjectTemplateType.PYTHON -> listOf("main.py", "app.py") + GENERAL_PRIORITY
            ProjectTemplateType.WEB -> listOf("index.html", "app.js", "styles.css") + GENERAL_PRIORITY
            ProjectTemplateType.NODE_JS -> listOf("index.js", "app.js", "package.json") + GENERAL_PRIORITY
            ProjectTemplateType.KOTLIN, ProjectTemplateType.ANDROID_KOTLIN ->
                listOf("Main.kt", "MainActivity.kt") + GENERAL_PRIORITY
            ProjectTemplateType.JAVA -> listOf("Main.java") + GENERAL_PRIORITY
            ProjectTemplateType.CPP -> listOf("main.cpp", "main.c") + GENERAL_PRIORITY
            ProjectTemplateType.JSON -> listOf("data.json") + GENERAL_PRIORITY
            ProjectTemplateType.EMPTY -> GENERAL_PRIORITY
        }

        for (target in preferredNames) {
            val match = flat.firstOrNull { it.name.equals(target, ignoreCase = true) }
            if (match != null) return match
        }
        return flat.firstOrNull { !it.name.startsWith(".") } ?: flat.firstOrNull()
    }

    private fun flattenFiles(nodes: List<FileNode>): List<FileNode> {
        val result = mutableListOf<FileNode>()
        for (node in nodes) {
            if (node.isDirectory) {
                result.addAll(flattenFiles(node.children))
            } else {
                result.add(node)
            }
        }
        return result
    }
}
