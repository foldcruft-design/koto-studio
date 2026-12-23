package com.koto.studio.git

import com.koto.studio.core.AppResult
import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.core.runAppCatching
import com.koto.studio.projects.SafeZipManager
import kotlinx.serialization.Serializable
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest
import java.util.UUID

@Serializable
data class GitCommitRecord(
    val id: String,
    val branch: String,
    val message: String,
    val author: String,
    val timestampMillis: Long,
    val changedFiles: List<String>
)

@Serializable
data class GitSnapshotState(
    val currentBranch: String = "main",
    val branches: List<String> = listOf("main"),
    val stagedPaths: List<String> = emptyList(),
    val lastCommittedHashes: Map<String, String> = emptyMap(),
    val commits: List<GitCommitRecord> = emptyList()
)

enum class GitFileStatusKind(val shortLabel: String) {
    ADDED("A"),
    MODIFIED("M"),
    DELETED("D"),
    UNTRACKED("?")
}

data class GitFileChange(
    val relativePath: String,
    val kind: GitFileStatusKind,
    val staged: Boolean
)

data class GitRepoStatus(
    val isInitialized: Boolean,
    val branch: String,
    val branches: List<String>,
    val changes: List<GitFileChange>,
    val commits: List<GitCommitRecord>,
    val hasRemoteHint: String? = null
)

/**
 * Lightweight local Git workspace manager.
 * - Creates standard `.git/HEAD`, `.git/config`, `.git/refs/heads/<branch>` structure.
 * - Tracks SHA-256 working-tree diffs, staging, branches, and commit snapshots locally.
 * - Supports honest HTTPS archive download/clone for public GitHub/GitLab repositories
 *   without faking native git packfile transport or credentials.
 */
class GitWorkspaceManager {
    private val json = Json { prettyPrint = true; ignoreUnknownKeys = true }
    private val ignoredPrefixes = listOf(".git/", ".koto-venv/", ".koto-trash/", ".koto-config/")

    private fun gitDir(projectDir: File): File = File(projectDir, ".git")
    private fun stateFile(projectDir: File): File = File(projectDir, ".git/koto-state.json")

    fun isInitialized(projectDir: File): Boolean = File(gitDir(projectDir), "HEAD").exists()

    fun initRepository(projectDir: File, defaultBranch: String = "main"): AppResult<Unit> = runAppCatching {
        val gDir = gitDir(projectDir)
        File(gDir, "refs/heads").mkdirs()
        File(gDir, "objects").mkdirs()
        File(gDir, "HEAD").writeText("ref: refs/heads/$defaultBranch\n")
        val cfg = File(gDir, "config")
        if (!cfg.exists()) {
            cfg.writeText(
                "[core]\n\trepositoryformatversion = 0\n\tfilemode = false\n\tbare = false\n"
            )
        }
        val state = GitSnapshotState(currentBranch = defaultBranch, branches = listOf(defaultBranch))
        saveState(projectDir, state)
        val gitignore = File(projectDir, ".gitignore")
        if (!gitignore.exists()) {
            gitignore.writeText(".koto-venv/\n.koto-trash/\n__pycache__/\n*.pyc\n.DS_Store\n")
        }
    }

    fun getStatus(projectDir: File): GitRepoStatus {
        if (!isInitialized(projectDir)) {
            return GitRepoStatus(
                isInitialized = false,
                branch = "main",
                branches = emptyList(),
                changes = emptyList(),
                commits = emptyList()
            )
        }
        val state = loadState(projectDir)
        val currentHashes = scanWorkingTreeHashes(projectDir)
        val prevHashes = state.lastCommittedHashes
        val stagedSet = state.stagedPaths.toSet()

        val changes = mutableListOf<GitFileChange>()
        currentHashes.forEach { (rel, hash) ->
            val oldHash = prevHashes[rel]
            when {
                oldHash == null -> changes.add(
                    GitFileChange(
                        rel,
                        if (rel in stagedSet) GitFileStatusKind.ADDED else GitFileStatusKind.UNTRACKED,
                        rel in stagedSet
                    )
                )
                oldHash != hash -> changes.add(
                    GitFileChange(rel, GitFileStatusKind.MODIFIED, rel in stagedSet)
                )
            }
        }
        prevHashes.keys.filter { it !in currentHashes }.forEach { deleted ->
            changes.add(GitFileChange(deleted, GitFileStatusKind.DELETED, deleted in stagedSet))
        }

        val remoteHint = readOriginRemote(projectDir)
        return GitRepoStatus(
            isInitialized = true,
            branch = state.currentBranch,
            branches = state.branches,
            changes = changes.sortedBy { it.relativePath.lowercase() },
            commits = state.commits.sortedByDescending { it.timestampMillis },
            hasRemoteHint = remoteHint
        )
    }

    fun toggleStage(projectDir: File, relativePath: String): AppResult<Unit> = runAppCatching {
        val state = loadState(projectDir)
        val next = state.stagedPaths.toMutableList()
        if (relativePath in next) next.remove(relativePath) else next.add(relativePath)
        saveState(projectDir, state.copy(stagedPaths = next))
    }

    fun stageAll(projectDir: File): AppResult<Unit> = runAppCatching {
        val status = getStatus(projectDir)
        val state = loadState(projectDir)
        saveState(projectDir, state.copy(stagedPaths = status.changes.map { it.relativePath }))
    }

    fun createBranch(projectDir: File, branchName: String): AppResult<Unit> = runAppCatching {
        val clean = branchName.trim().replace(" ", "-")
        require(clean.isNotEmpty() && !clean.contains("..") && !clean.contains("/.")) {
            "Недопустимое имя ветки"
        }
        val state = loadState(projectDir)
        val branches = (state.branches + clean).distinct()
        File(gitDir(projectDir), "HEAD").writeText("ref: refs/heads/$clean\n")
        saveState(projectDir, state.copy(currentBranch = clean, branches = branches))
    }

    fun switchBranch(projectDir: File, branchName: String): AppResult<Unit> = runAppCatching {
        val state = loadState(projectDir)
        require(branchName in state.branches) { "Ветка не найдена: $branchName" }
        File(gitDir(projectDir), "HEAD").writeText("ref: refs/heads/$branchName\n")
        saveState(projectDir, state.copy(currentBranch = branchName))
    }

    fun commit(projectDir: File, message: String, author: String): AppResult<GitCommitRecord> = runAppCatching {
        val cleanMsg = message.trim()
        require(cleanMsg.isNotEmpty()) { "Введите сообщение коммита" }
        val status = getStatus(projectDir)
        val state = loadState(projectDir)
        val targets = if (state.stagedPaths.isNotEmpty()) state.stagedPaths else status.changes.map { it.relativePath }
        require(targets.isNotEmpty()) { "Нет изменений для коммита" }

        val currentHashes = scanWorkingTreeHashes(projectDir)
        val newCommitted = state.lastCommittedHashes.toMutableMap()
        targets.forEach { rel ->
            val h = currentHashes[rel]
            if (h != null) newCommitted[rel] = h else newCommitted.remove(rel)
        }
        val commitId = sha256Short("${System.nanoTime()}:$cleanMsg:${state.currentBranch}")
        val record = GitCommitRecord(
            id = commitId,
            branch = state.currentBranch,
            message = cleanMsg,
            author = author.ifBlank { "Koto User" },
            timestampMillis = System.currentTimeMillis(),
            changedFiles = targets
        )
        val refFile = File(gitDir(projectDir), "refs/heads/${state.currentBranch}")
        refFile.parentFile?.mkdirs()
        refFile.writeText("$commitId\n")
        saveState(
            projectDir,
            state.copy(
                stagedPaths = emptyList(),
                lastCommittedHashes = newCommitted,
                commits = listOf(record) + state.commits.take(99)
            )
        )
        record
    }

    /**
     * Clones a public GitHub or GitLab repository via its HTTPS ZIP archive endpoint.
     * Honestly rejects private/SSH/unsupported hosts instead of faking git protocol support.
     */
    fun clonePublicHttpsRepository(repoUrl: String, targetDir: File): AppResult<Int> = runAppCatching {
        val zipInfo = resolveArchiveDownload(repoUrl)
            ?: error("Прямое клонирование поддерживает публичные HTTPS-ссылки GitHub/GitLab. Для остальных хостов и SSH импортируйте ZIP-архив.")
        val tempRoot = File(targetDir.parentFile ?: targetDir, ".koto_clone_${UUID.randomUUID()}")
        try {
            val conn = (URL(zipInfo.first).openConnection() as HttpURLConnection).apply {
                connectTimeout = 15_000
                readTimeout = 30_000
                instanceFollowRedirects = true
                setRequestProperty("User-Agent", "KotoStudio/2.0 Android")
            }
            try {
                val code = conn.responseCode
                require(code in 200..299) { "Не удалось загрузить репозиторий (HTTP $code). Проверьте ссылку и публичность репозитория." }
                conn.inputStream.use { input ->
                    SafeZipManager.extractSafely(input, tempRoot)
                }
            } finally {
                conn.disconnect()
            }
            val innerRoot = tempRoot.listFiles()?.singleOrNull { it.isDirectory } ?: tempRoot
            targetDir.mkdirs()
            var copied = 0
            innerRoot.walkTopDown().filter { it.isFile }.forEach { src ->
                val rel = src.canonicalFile.relativeTo(innerRoot.canonicalFile).path.replace('\\', '/')
                val dst = FileSafetyUtils.resolveSafeChild(targetDir, rel)
                dst.parentFile?.mkdirs()
                src.copyTo(dst, overwrite = true)
                copied++
            }
            initRepository(targetDir, zipInfo.second)
            val cfg = File(gitDir(targetDir), "config")
            cfg.appendText("\n[remote \"origin\"]\n\turl = ${repoUrl.trim()}\n")
            copied
        } finally {
            tempRoot.deleteRecursively()
        }
    }

    fun resolveArchiveDownload(rawUrl: String): Pair<String, String>? {
        val clean = rawUrl.trim().removeSuffix("/").removeSuffix(".git")
        val ghRegex = Regex("^https://github\\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)$")
        ghRegex.matchEntire(clean)?.let { m ->
            val owner = m.groupValues[1]
            val repo = m.groupValues[2]
            return "https://api.github.com/repos/$owner/$repo/zipball" to "main"
        }
        val glRegex = Regex("^https://gitlab\\.com/([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+)$")
        glRegex.matchEntire(clean)?.let { m ->
            val path = m.groupValues[1]
            val repoName = path.substringAfterLast('/')
            return "https://gitlab.com/$path/-/archive/main/$repoName-main.zip" to "main"
        }
        return null
    }

    private fun readOriginRemote(projectDir: File): String? {
        val cfg = File(gitDir(projectDir), "config")
        if (!cfg.exists()) return null
        val line = cfg.readLines().firstOrNull { it.trim().startsWith("url =") } ?: return null
        return line.substringAfter("=").trim().takeIf { it.isNotBlank() }
    }

    private fun scanWorkingTreeHashes(projectDir: File): Map<String, String> {
        if (!projectDir.exists()) return emptyMap()
        val base = projectDir.canonicalFile
        val map = linkedMapOf<String, String>()
        base.walkTopDown()
            .onEnter { dir ->
                if (dir == base) return@onEnter true
                val rel = dir.canonicalFile.relativeTo(base).path.replace('\\', '/') + "/"
                ignoredPrefixes.none { rel.startsWith(it) }
            }
            .filter { it.isFile }
            .forEach { file ->
                val rel = file.canonicalFile.relativeTo(base).path.replace('\\', '/')
                if (ignoredPrefixes.any { rel.startsWith(it) }) return@forEach
                if (file.length() <= 5 * 1024 * 1024L) {
                    map[rel] = sha256Short(file.readBytes())
                }
            }
        return map
    }

    private fun loadState(projectDir: File): GitSnapshotState {
        val file = stateFile(projectDir)
        if (!file.exists()) return GitSnapshotState()
        return runCatching {
            json.decodeFromString<GitSnapshotState>(file.readText())
        }.getOrDefault(GitSnapshotState())
    }

    private fun saveState(projectDir: File, state: GitSnapshotState) {
        val file = stateFile(projectDir)
        file.parentFile?.mkdirs()
        file.writeText(json.encodeToString(state))
    }

    private fun sha256Short(text: String): String = sha256Short(text.toByteArray(Charsets.UTF_8))

    private fun sha256Short(bytes: ByteArray): String {
        val digest = MessageDigest.getInstance("SHA-256").digest(bytes)
        return digest.take(4).joinToString("") { "%02x".format(it) }
    }
}
