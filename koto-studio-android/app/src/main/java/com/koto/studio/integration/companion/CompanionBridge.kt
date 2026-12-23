package com.koto.studio.integration.companion

import com.koto.studio.core.AppResult
import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.core.runAppCatching
import com.koto.studio.diagnostics.DiagnosticsEngine
import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.DiagnosticSeverity
import com.koto.studio.editor.LanguageDetector
import java.io.File
import java.util.UUID

/**
 * Extensible contract for future integration between Koto Studio and Koto Companion.
 * Strictly zero embedded chatbots or LLM calls — provides deterministic workspace
 * inspection, unified-diff patch proposals, confirmation gating, and rollback snapshots.
 */
data class ProjectStructureSummary(
    val projectName: String,
    val totalFiles: Int,
    val totalDirectories: Int,
    val languagesBreakdown: Map<String, Int>,
    val keyEntryFiles: List<String>,
    val hasGitRepo: Boolean,
    val hasRequirementsTxt: Boolean
)

data class PatchProposal(
    val id: String = UUID.randomUUID().toString(),
    val relativePath: String,
    val summary: String,
    val originalContent: String,
    val proposedContent: String,
    val unifiedDiff: String,
    val requiresUserConfirmation: Boolean = true,
    val isApplied: Boolean = false
)

data class PatchRollbackSnapshot(
    val snapshotId: String,
    val relativePath: String,
    val previousContent: String?,
    val appliedAtMillis: Long
)

data class TestRunSummary(
    val checkedFiles: Int,
    val errorCount: Int,
    val warningCount: Int,
    val details: List<String>
)

interface CompanionWorkspaceService {
    fun analyzeStructure(projectName: String, projectDir: File): ProjectStructureSummary
    fun readSourceFile(projectDir: File, relativePath: String): AppResult<String>
    fun proposePatch(
        projectDir: File,
        relativePath: String,
        proposedContent: String,
        summary: String
    ): AppResult<PatchProposal>
    fun applyConfirmedPatch(
        projectDir: File,
        proposal: PatchProposal,
        userConfirmed: Boolean
    ): AppResult<PatchRollbackSnapshot>
    fun undoLastPatch(projectDir: File): AppResult<String>
    fun createEmptyOrContentFile(
        projectDir: File,
        relativePath: String,
        content: String,
        userConfirmed: Boolean
    ): AppResult<File>
    fun runSupportedChecks(projectDir: File): TestRunSummary
    fun rollbackHistory(): List<PatchRollbackSnapshot>
}

class LocalCompanionWorkspaceService : CompanionWorkspaceService {
    private val rollbackStack = ArrayDeque<PatchRollbackSnapshot>()

    override fun analyzeStructure(projectName: String, projectDir: File): ProjectStructureSummary {
        val ignored = listOf(".git", ".koto-venv", ".koto-trash", ".koto-config")
        var files = 0
        var dirs = 0
        val langs = linkedMapOf<String, Int>()
        val entries = mutableListOf<String>()
        val root = projectDir.canonicalFile
        if (root.exists()) {
            root.walkTopDown()
                .onEnter { dir -> dir == root || dir.name !in ignored }
                .forEach { node ->
                    if (node == root) return@forEach
                    if (node.isDirectory) {
                        dirs++
                    } else {
                        files++
                        val rel = node.canonicalFile.relativeTo(root).path.replace('\\', '/')
                        val lang = LanguageDetector.detectFromFileName(node.name)
                        if (lang != CodeLanguage.PLAIN_TEXT) {
                            langs[lang.displayName] = (langs[lang.displayName] ?: 0) + 1
                        }
                        if (node.name.lowercase() in setOf("main.py", "app.py", "index.html", "main.kt", "main.java", "index.js", "package.json", "requirements.txt", "readme.md")) {
                            entries.add(rel)
                        }
                    }
                }
        }
        return ProjectStructureSummary(
            projectName = projectName,
            totalFiles = files,
            totalDirectories = dirs,
            languagesBreakdown = langs.entries.sortedByDescending { it.value }.associate { it.key to it.value },
            keyEntryFiles = entries.sorted().take(12),
            hasGitRepo = File(root, ".git/HEAD").exists(),
            hasRequirementsTxt = File(root, "requirements.txt").exists()
        )
    }

    override fun readSourceFile(projectDir: File, relativePath: String): AppResult<String> = runAppCatching {
        val target = FileSafetyUtils.resolveSafeChild(projectDir, relativePath)
        require(target.exists() && target.isFile) { "Файл не найден: $relativePath" }
        target.readText(Charsets.UTF_8)
    }

    override fun proposePatch(
        projectDir: File,
        relativePath: String,
        proposedContent: String,
        summary: String
    ): AppResult<PatchProposal> = runAppCatching {
        val target = FileSafetyUtils.resolveSafeChild(projectDir, relativePath)
        val original = if (target.exists() && target.isFile) target.readText(Charsets.UTF_8) else ""
        val diff = buildUnifiedDiff(relativePath, original, proposedContent)
        PatchProposal(
            relativePath = relativePath,
            summary = summary,
            originalContent = original,
            proposedContent = proposedContent,
            unifiedDiff = diff,
            requiresUserConfirmation = true
        )
    }

    override fun applyConfirmedPatch(
        projectDir: File,
        proposal: PatchProposal,
        userConfirmed: Boolean
    ): AppResult<PatchRollbackSnapshot> = runAppCatching {
        require(userConfirmed) { "Требуется явное подтверждение пользователя перед изменением файла" }
        val target = FileSafetyUtils.resolveSafeChild(projectDir, proposal.relativePath)
        val previous = if (target.exists() && target.isFile) target.readText(Charsets.UTF_8) else null
        target.parentFile?.mkdirs()
        target.writeText(proposal.proposedContent, Charsets.UTF_8)
        val snapshot = PatchRollbackSnapshot(
            snapshotId = UUID.randomUUID().toString(),
            relativePath = proposal.relativePath,
            previousContent = previous,
            appliedAtMillis = System.currentTimeMillis()
        )
        rollbackStack.addLast(snapshot)
        snapshot
    }

    override fun undoLastPatch(projectDir: File): AppResult<String> = runAppCatching {
        val snapshot = rollbackStack.removeLastOrNull()
            ?: error("Нет применённых патчей для отката")
        val target = FileSafetyUtils.resolveSafeChild(projectDir, snapshot.relativePath)
        if (snapshot.previousContent == null) {
            if (target.exists()) target.delete()
        } else {
            target.parentFile?.mkdirs()
            target.writeText(snapshot.previousContent, Charsets.UTF_8)
        }
        snapshot.relativePath
    }

    override fun createEmptyOrContentFile(
        projectDir: File,
        relativePath: String,
        content: String,
        userConfirmed: Boolean
    ): AppResult<File> = runAppCatching {
        require(userConfirmed) { "Требуется подтверждение пользователя для создания файла" }
        val target = FileSafetyUtils.resolveSafeChild(projectDir, relativePath)
        target.parentFile?.mkdirs()
        target.writeText(content, Charsets.UTF_8)
        target
    }

    override fun runSupportedChecks(projectDir: File): TestRunSummary {
        val ignored = listOf(".git", ".koto-venv", ".koto-trash", ".koto-config")
        val root = projectDir.canonicalFile
        var checked = 0
        var errors = 0
        var warnings = 0
        val details = mutableListOf<String>()
        if (root.exists()) {
            root.walkTopDown()
                .onEnter { dir -> dir == root || dir.name !in ignored }
                .filter { it.isFile && it.length() <= 512 * 1024L }
                .forEach { file ->
                    val rel = file.canonicalFile.relativeTo(root).path.replace('\\', '/')
                    val lang = LanguageDetector.detectFromFileName(file.name)
                    if (lang == CodeLanguage.PLAIN_TEXT) return@forEach
                    val content = runCatching { file.readText(Charsets.UTF_8) }.getOrNull() ?: return@forEach
                    val issues = DiagnosticsEngine.analyze(rel, file.name, lang, content)
                    checked++
                    issues.forEach { issue ->
                        if (issue.severity == DiagnosticSeverity.ERROR) errors++ else warnings++
                        if (details.size < 40) {
                            details.add("${issue.severity.name} $rel:${issue.line} — ${issue.message}")
                        }
                    }
                }
        }
        return TestRunSummary(
            checkedFiles = checked,
            errorCount = errors,
            warningCount = warnings,
            details = details
        )
    }

    override fun rollbackHistory(): List<PatchRollbackSnapshot> = rollbackStack.toList().reversed()

    companion object {
        fun buildUnifiedDiff(path: String, original: String, updated: String): String {
            val oldLines = if (original.isEmpty()) emptyList() else original.split('\n')
            val newLines = if (updated.isEmpty()) emptyList() else updated.split('\n')
            val sb = StringBuilder()
            sb.appendLine("--- a/$path")
            sb.appendLine("+++ b/$path")
            sb.appendLine("@@ -1,${oldLines.size} +1,${newLines.size} @@")
            val maxLen = maxOf(oldLines.size, newLines.size)
            for (i in 0 until maxLen) {
                val o = oldLines.getOrNull(i)
                val n = newLines.getOrNull(i)
                when {
                    o == n && o != null -> sb.appendLine(" $o")
                    o != null && n == null -> sb.appendLine("-$o")
                    o == null && n != null -> sb.appendLine("+$n")
                    o != null && n != null -> {
                        sb.appendLine("-$o")
                        sb.appendLine("+$n")
                    }
                }
            }
            return sb.toString().trimEnd()
        }
    }
}
