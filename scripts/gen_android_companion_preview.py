"""Generates Companion Bridge architecture, BinaryFileDetector, TurtleCanvas, and unified PreviewScreen."""

from typing import Dict


def get_companion_and_preview_files() -> Dict[str, str]:
    base = "app/src/main/java/com/koto/studio"
    return {
        f"{base}/integration/companion/CompanionBridge.kt": """package com.koto.studio.integration.companion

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
                        val rel = node.canonicalFile.relativeTo(root).path.replace('\\\\', '/')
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
                    val rel = file.canonicalFile.relativeTo(root).path.replace('\\\\', '/')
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
            val oldLines = if (original.isEmpty()) emptyList() else original.split('\\n')
            val newLines = if (updated.isEmpty()) emptyList() else updated.split('\\n')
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
""",
        f"{base}/preview/BinaryFileDetector.kt": """package com.koto.studio.preview

import java.io.File

enum class PreviewKind {
    NONE,
    HTML,
    MARKDOWN,
    IMAGE,
    SVG,
    TURTLE
}

object BinaryFileDetector {
    private val IMAGE_EXTS = setOf("png", "jpg", "jpeg", "webp", "gif", "bmp")
    private val BINARY_EXTS = IMAGE_EXTS + setOf(
        "pdf", "zip", "gz", "tar", "rar", "7z", "apk", "aab", "dex", "so",
        "jar", "class", "whl", "pyc", "pyo", "exe", "dll", "mp3", "mp4",
        "wav", "ogg", "webm", "ttf", "otf", "woff", "woff2", "db", "sqlite"
    )

    fun previewKindForFileName(fileName: String): PreviewKind {
        val lower = fileName.trim().lowercase()
        val ext = lower.substringAfterLast('.', "")
        return when {
            ext == "html" || ext == "htm" -> PreviewKind.HTML
            ext == "md" || ext == "markdown" -> PreviewKind.MARKDOWN
            ext == "svg" -> PreviewKind.SVG
            ext in IMAGE_EXTS -> PreviewKind.IMAGE
            else -> PreviewKind.NONE
        }
    }

    fun isBinaryExtension(fileName: String): Boolean =
        fileName.trim().lowercase().substringAfterLast('.', "") in BINARY_EXTS

    fun isBinaryFile(file: File): Boolean {
        if (isBinaryExtension(file.name)) return true
        if (!file.exists() || !file.isFile) return false
        return runCatching {
            val sample = ByteArray(512)
            val count = file.inputStream().use { it.read(sample) }
            if (count <= 0) return@runCatching false
            var suspicious = 0
            for (i in 0 until count) {
                val b = sample[i].toInt() and 0xFF
                if (b == 0) return@runCatching true
                if (b < 0x09 || (b in 0x0E..0x1F)) suspicious++
            }
            suspicious > count / 6
        }.getOrDefault(false)
    }

    fun isBinaryBytes(sample: ByteArray): Boolean {
        if (sample.isEmpty()) return false
        var suspicious = 0
        for (raw in sample) {
            val b = raw.toInt() and 0xFF
            if (b == 0) return true
            if (b < 0x09 || (b in 0x0E..0x1F)) suspicious++
        }
        return suspicious > sample.size / 6
    }

    fun formatFileSize(bytes: Long): String = when {
        bytes < 1024L -> "$bytes Б"
        bytes < 1024L * 1024L -> "${"%.1f".format(bytes / 1024.0)} КБ"
        else -> "${"%.2f".format(bytes / (1024.0 * 1024.0))} МБ"
    }
}
""",
        f"{base}/preview/TurtleCanvasModels.kt": """package com.koto.studio.preview

import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

const val KOTO_TURTLE_PREFIX = "__KOTO_TURTLE__:"

@Serializable
data class TurtleCommand(
    val op: String,
    val x1: Float = 0f,
    val y1: Float = 0f,
    val x2: Float = 0f,
    val y2: Float = 0f,
    val heading: Float = 0f,
    val color: String = "#79B8FF",
    val width: Float = 2f,
    val radius: Float = 0f,
    val points: List<Float> = emptyList(),
    val text: String = ""
)

object TurtleCommandParser {
    private val json = Json { ignoreUnknownKeys = true }

    fun parseLine(line: String): TurtleCommand? {
        if (!line.startsWith(KOTO_TURTLE_PREFIX)) return null
        val payload = line.removePrefix(KOTO_TURTLE_PREFIX).trim()
        return runCatching {
            json.decodeFromString<TurtleCommand>(payload)
        }.getOrNull()
    }
}
""",
        f"{base}/ui/screens/TurtleCanvasScreen.kt": """package com.koto.studio.ui.screens

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.DeleteSweep
import androidx.compose.material.icons.filled.Pause
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Replay
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Slider
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Fill
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.preview.TurtleCommand
import com.koto.studio.ui.glass.GlassButton
import com.koto.studio.ui.glass.GlassIconButton
import com.koto.studio.ui.glass.GlassStatusBadge
import com.koto.studio.ui.glass.GlassSurface
import kotlinx.coroutines.delay
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

@Composable
fun TurtleCanvasScreen(
    commands: List<TurtleCommand>,
    onBack: () -> Unit,
    onClear: () -> Unit
) {
    var playing by remember(commands.size) { mutableStateOf(commands.isNotEmpty()) }
    var visibleCount by remember(commands.size) { mutableIntStateOf(if (commands.isEmpty()) 0 else 1) }
    var speedFactor by remember { mutableFloatStateOf(3f) }

    val bgHex = remember(commands) {
        commands.lastOrNull { it.op == "bgcolor" }?.color ?: "#0E1117"
    }
    val canvasBg = remember(bgHex) { parseSafeColor(bgHex, Color(0xFF0E1117)) }

    LaunchedEffect(playing, commands.size, speedFactor) {
        while (playing && visibleCount < commands.size) {
            delay((45f / speedFactor.coerceIn(0.5f, 10f)).toLong().coerceAtLeast(4L))
            visibleCount = (visibleCount + 1).coerceAtMost(commands.size)
        }
        if (visibleCount >= commands.size) playing = false
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .statusBarsPadding()
            .navigationBarsPadding()
    ) {
        GlassSurface(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 12.dp, vertical = 8.dp),
            shape = RoundedCornerShape(18.dp)
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 8.dp, vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                GlassIconButton(Icons.AutoMirrored.Filled.ArrowBack, "Назад", onBack)
                Column(modifier = Modifier.weight(1f)) {
                    Text("Turtle Canvas", fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
                    Text(
                        "Android-совместимый набор команд turtle",
                        fontSize = 11.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1
                    )
                }
                GlassIconButton(Icons.Default.DeleteSweep, "Очистить холст", onClear)
            }
        }

        Box(
            modifier = Modifier
                .weight(1f)
                .fillMaxWidth()
                .padding(horizontal = 12.dp)
        ) {
            GlassSurface(
                modifier = Modifier.fillMaxSize(),
                shape = RoundedCornerShape(20.dp),
                tintColor = canvasBg
            ) {
                if (commands.isEmpty()) {
                    Column(
                        modifier = Modifier
                            .fillMaxSize()
                            .padding(24.dp),
                        verticalArrangement = Arrangement.Center,
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        GlassStatusBadge("Готов к запуску", MaterialTheme.colorScheme.primary)
                        Text(
                            text = "Запустите Python-скрипт с import turtle",
                            style = MaterialTheme.typography.titleMedium,
                            modifier = Modifier.padding(top = 12.dp)
                        )
                        Text(
                            text = "Поддерживаются: forward, backward, left, right, penup, pendown, color, pensize, circle, goto, begin_fill/end_fill, dot, bgcolor и циклы.\\n\\nОбычный модуль Tk/GUI не поддерживается на Android — это безопасный встроенный холст Koto Studio.",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.padding(top = 8.dp)
                        )
                    }
                } else {
                    val activeSlice = commands.take(visibleCount)
                    Canvas(modifier = Modifier.fillMaxSize()) {
                        val cx = size.width / 2f
                        val cy = size.height / 2f
                        var turtleX = 0f
                        var turtleY = 0f
                        var heading = 0f
                        var turtleColor = Color(0xFF79B8FF)

                        activeSlice.forEach { cmd ->
                            when (cmd.op) {
                                "line" -> {
                                    val c = parseSafeColor(cmd.color, Color(0xFF79B8FF))
                                    drawLine(
                                        color = c,
                                        start = Offset(cx + cmd.x1, cy - cmd.y1),
                                        end = Offset(cx + cmd.x2, cy - cmd.y2),
                                        strokeWidth = cmd.width.coerceAtLeast(1f),
                                        cap = StrokeCap.Round
                                    )
                                    turtleX = cmd.x2
                                    turtleY = cmd.y2
                                    heading = cmd.heading
                                    turtleColor = c
                                }
                                "move" -> {
                                    turtleX = cmd.x2
                                    turtleY = cmd.y2
                                    heading = cmd.heading
                                }
                                "dot" -> {
                                    val c = parseSafeColor(cmd.color, Color(0xFF79B8FF))
                                    drawCircle(
                                        color = c,
                                        radius = (cmd.width / 2f).coerceAtLeast(2f),
                                        center = Offset(cx + cmd.x1, cy - cmd.y1)
                                    )
                                }
                                "fill" -> {
                                    if (cmd.points.size >= 6) {
                                        val path = Path().apply {
                                            moveTo(cx + cmd.points[0], cy - cmd.points[1])
                                            var i = 2
                                            while (i + 1 < cmd.points.size) {
                                                lineTo(cx + cmd.points[i], cy - cmd.points[i + 1])
                                                i += 2
                                            }
                                            close()
                                        }
                                        drawPath(path, parseSafeColor(cmd.color, Color(0xFF79B8FF)), style = Fill)
                                        drawPath(path, parseSafeColor(cmd.color, Color(0xFF79B8FF)), style = Stroke(width = 1f))
                                    }
                                }
                            }
                        }
                        // Draw small crisp cursor triangle representing turtle heading
                        val rad = (heading * PI / 180.0).toFloat()
                        val tip = Offset(cx + turtleX + cos(rad) * 12f, cy - turtleY - sin(rad) * 12f)
                        val left = Offset(
                            cx + turtleX + cos(rad + 2.4f) * 8f,
                            cy - turtleY - sin(rad + 2.4f) * 8f
                        )
                        val right = Offset(
                            cx + turtleX + cos(rad - 2.4f) * 8f,
                            cy - turtleY - sin(rad - 2.4f) * 8f
                        )
                        val cursor = Path().apply {
                            moveTo(tip.x, tip.y)
                            lineTo(left.x, left.y)
                            lineTo(right.x, right.y)
                            close()
                        }
                        drawPath(cursor, turtleColor)
                    }
                }
            }
        }

        GlassSurface(
            modifier = Modifier
                .fillMaxWidth()
                .padding(12.dp),
            shape = RoundedCornerShape(18.dp)
        ) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(12.dp),
                verticalArrangement = Arrangement.spacedBy(6.dp)
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    GlassButton(
                        onClick = {
                            if (visibleCount >= commands.size) visibleCount = 0
                            playing = !playing
                        },
                        enabled = commands.isNotEmpty(),
                        accent = true
                    ) {
                        Icon(
                            if (playing) Icons.Default.Pause else Icons.Default.PlayArrow,
                            contentDescription = null
                        )
                        Text(if (playing) "Пауза" else "Воспроизвести", maxLines = 1)
                    }
                    GlassButton(
                        onClick = {
                            visibleCount = 0
                            playing = true
                        },
                        enabled = commands.isNotEmpty()
                    ) {
                        Icon(Icons.Default.Replay, contentDescription = null)
                        Text("Сначала", maxLines = 1)
                    }
                    Spacer(Modifier.weight(1f))
                    Text(
                        text = "$visibleCount/${commands.size}",
                        fontSize = 12.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text("Скорость", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Spacer(Modifier.width(10.dp))
                    Slider(
                        value = speedFactor,
                        onValueChange = { speedFactor = it },
                        valueRange = 0.5f..10f,
                        modifier = Modifier.weight(1f)
                    )
                }
            }
        }
    }
}

private fun parseSafeColor(raw: String, fallback: Color): Color {
    val clean = raw.trim().lowercase()
    val named = mapOf(
        "white" to "#FFFFFF",
        "black" to "#000000",
        "red" to "#F85149",
        "green" to "#3FB950",
        "blue" to "#58A6FF",
        "cyan" to "#56D4DD",
        "yellow" to "#E3B341",
        "orange" to "#F0883E",
        "pink" to "#F778BA",
        "gray" to "#8B949E",
        "grey" to "#8B949E",
        "silver" to "#C9D1D9",
        "gold" to "#D29922"
    )
    val hex = named[clean] ?: clean
    return runCatching { Color(android.graphics.Color.parseColor(hex)) }.getOrDefault(fallback)
}
""",
        f"{base}/ui/screens/PreviewScreen.kt": """package com.koto.studio.ui.screens

import android.annotation.SuppressLint
import android.graphics.BitmapFactory
import android.webkit.WebView
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Remove
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import com.koto.studio.domain.model.JsConsoleMessage
import com.koto.studio.preview.BinaryFileDetector
import com.koto.studio.preview.PreviewKind
import com.koto.studio.preview.WebPreviewHost
import com.koto.studio.ui.glass.GlassButton
import com.koto.studio.ui.glass.GlassIconButton
import com.koto.studio.ui.glass.GlassStatusBadge
import com.koto.studio.ui.glass.GlassSurface
import java.io.File

/**
 * Multi-mode Results Preview supporting HTML/CSS/JS, Markdown, Images, SVG,
 * and quick navigation to Turtle Canvas.
 */
@SuppressLint("SetJavaScriptEnabled")
@Composable
fun PreviewScreen(
    projectDir: File,
    entryRelativePath: String,
    turtleCommandCount: Int,
    onBack: () -> Unit,
    onOpenTurtle: () -> Unit
) {
    val file = remember(projectDir, entryRelativePath) { File(projectDir, entryRelativePath) }
    val kind = remember(entryRelativePath) {
        val detected = BinaryFileDetector.previewKindForFileName(entryRelativePath)
        if (detected != PreviewKind.NONE) detected else PreviewKind.HTML
    }
    var reloadToken by remember { mutableIntStateOf(1) }
    var zoomPercent by remember { mutableIntStateOf(100) }
    val jsLogs = remember { mutableStateListOf<JsConsoleMessage>() }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .statusBarsPadding()
            .navigationBarsPadding()
    ) {
        GlassSurface(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 12.dp, vertical = 8.dp),
            shape = RoundedCornerShape(18.dp)
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 8.dp, vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(6.dp)
            ) {
                GlassIconButton(Icons.AutoMirrored.Filled.ArrowBack, "Назад", onBack)
                Column(modifier = Modifier.weight(1f)) {
                    Text(
                        text = file.name.ifBlank { "Предпросмотр" },
                        fontWeight = FontWeight.SemiBold,
                        fontSize = 15.sp,
                        maxLines = 1
                    )
                    Text(
                        text = when (kind) {
                            PreviewKind.HTML -> "Web Preview (HTML/CSS/JS)"
                            PreviewKind.MARKDOWN -> "Markdown документ"
                            PreviewKind.IMAGE -> "Изображение • ${BinaryFileDetector.formatFileSize(file.length())}"
                            PreviewKind.SVG -> "Векторная графика SVG"
                            else -> "Предпросмотр результатов"
                        },
                        fontSize = 11.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1
                    )
                }
                if (kind == PreviewKind.HTML || kind == PreviewKind.SVG) {
                    GlassIconButton(Icons.Default.Remove, "Уменьшить", { zoomPercent = (zoomPercent - 10).coerceAtLeast(60) }, size = 34.dp, iconSize = 16.dp)
                    GlassIconButton(Icons.Default.Add, "Увеличить", { zoomPercent = (zoomPercent + 10).coerceAtMost(180) }, size = 34.dp, iconSize = 16.dp)
                    GlassIconButton(Icons.Default.Refresh, "Обновить", { reloadToken++ }, size = 34.dp, iconSize = 16.dp)
                }
            }
        }

        if (turtleCommandCount > 0) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 12.dp, vertical = 4.dp),
                horizontalArrangement = Arrangement.End
            ) {
                GlassButton(onClick = onOpenTurtle, accent = true) {
                    Text("Открыть Turtle Canvas ($turtleCommandCount)", maxLines = 1)
                }
            }
        }

        Box(
            modifier = Modifier
                .weight(1f)
                .fillMaxWidth()
                .padding(horizontal = 12.dp, vertical = 4.dp)
        ) {
            when {
                !file.exists() && kind != PreviewKind.HTML -> {
                    GlassSurface(modifier = Modifier.fillMaxSize(), shape = RoundedCornerShape(18.dp)) {
                        Box(modifier = Modifier.fillMaxSize().padding(24.dp), contentAlignment = Alignment.Center) {
                            Text("Файл не найден: $entryRelativePath", color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    }
                }
                kind == PreviewKind.IMAGE -> {
                    val bitmap = remember(file.absolutePath, file.lastModified()) {
                        runCatching { BitmapFactory.decodeFile(file.absolutePath) }.getOrNull()
                    }
                    GlassSurface(modifier = Modifier.fillMaxSize(), shape = RoundedCornerShape(18.dp)) {
                        if (bitmap != null) {
                            Image(
                                bitmap = bitmap.asImageBitmap(),
                                contentDescription = file.name,
                                contentScale = ContentScale.Fit,
                                modifier = Modifier
                                    .fillMaxSize()
                                    .padding(12.dp)
                            )
                        } else {
                            Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                                Text("Не удалось декодировать изображение", color = MaterialTheme.colorScheme.error)
                            }
                        }
                    }
                }
                kind == PreviewKind.SVG -> {
                    val svgText = remember(file.absolutePath, reloadToken) {
                        runCatching { file.readText(Charsets.UTF_8) }.getOrDefault("")
                    }
                    GlassSurface(modifier = Modifier.fillMaxSize(), shape = RoundedCornerShape(18.dp)) {
                        AndroidView(
                            modifier = Modifier.fillMaxSize(),
                            factory = { ctx ->
                                WebView(ctx).apply {
                                    settings.javaScriptEnabled = false
                                    settings.allowFileAccess = false
                                    settings.allowContentAccess = false
                                    setBackgroundColor(android.graphics.Color.parseColor("#111318"))
                                }
                            },
                            update = { wv ->
                                wv.settings.textZoom = zoomPercent
                                val html = "<!doctype html><html><body style='margin:0;display:grid;place-items:center;min-height:100vh;background:#111318;'>$svgText</body></html>"
                                wv.loadDataWithBaseURL(null, html, "text/html", "UTF-8", null)
                            }
                        )
                    }
                }
                kind == PreviewKind.MARKDOWN -> {
                    val mdText = remember(file.absolutePath, file.lastModified()) {
                        runCatching { file.readText(Charsets.UTF_8) }.getOrDefault("")
                    }
                    MarkdownPreviewBody(mdText)
                }
                else -> {
                    val entry = if (file.exists()) entryRelativePath else "index.html"
                    Column(modifier = Modifier.fillMaxSize(), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        WebPreviewHost(
                            projectDir = projectDir,
                            entryFileName = entry,
                            reloadToken = reloadToken,
                            zoomPercent = zoomPercent,
                            modifier = Modifier
                                .weight(1f)
                                .fillMaxWidth(),
                            onConsoleMessage = { msg -> jsLogs.add(0, msg) }
                        )
                        if (jsLogs.isNotEmpty()) {
                            GlassSurface(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .heightIn(max = 120.dp),
                                shape = RoundedCornerShape(14.dp)
                            ) {
                                LazyColumn(modifier = Modifier.padding(8.dp)) {
                                    items(jsLogs.take(40)) { log ->
                                        Text(
                                            text = "[${log.level}] ${log.message}",
                                            fontFamily = FontFamily.Monospace,
                                            fontSize = 11.sp,
                                            color = if (log.level.equals("ERROR", true)) MaterialTheme.colorScheme.error
                                            else MaterialTheme.colorScheme.onSurfaceVariant
                                        )
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun MarkdownPreviewBody(raw: String) {
    val lines = remember(raw) { raw.split('\\n') }
    GlassSurface(modifier = Modifier.fillMaxSize(), shape = RoundedCornerShape(18.dp)) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            var inCode = false
            val codeBuf = StringBuilder()
            lines.forEach { line ->
                if (line.trimStart().startsWith("```")) {
                    if (inCode) {
                        Surface(
                            color = Color(0xFF0E1117),
                            shape = RoundedCornerShape(10.dp),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Text(
                                text = codeBuf.toString().trimEnd(),
                                fontFamily = FontFamily.Monospace,
                                fontSize = 12.sp,
                                color = Color(0xFFD6E0EC),
                                modifier = Modifier
                                    .horizontalScroll(rememberScrollState())
                                    .padding(12.dp)
                            )
                        }
                        codeBuf.clear()
                    }
                    inCode = !inCode
                    return@forEach
                }
                if (inCode) {
                    codeBuf.appendLine(line)
                    return@forEach
                }
                when {
                    line.startsWith("# ") -> Text(line.removePrefix("# "), style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                    line.startsWith("## ") -> {
                        Text(line.removePrefix("## "), style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.SemiBold)
                        HorizontalDivider(color = MaterialTheme.colorScheme.outline.copy(alpha = 0.45f))
                    }
                    line.startsWith("### ") -> Text(line.removePrefix("### "), style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                    line.startsWith("- ") || line.startsWith("* ") -> Text("• ${line.drop(2)}", style = MaterialTheme.typography.bodyMedium)
                    line.startsWith("> ") -> GlassStatusBadge(line.removePrefix("> "), MaterialTheme.colorScheme.primary)
                    line.isBlank() -> Unit
                    else -> Text(line, style = MaterialTheme.typography.bodyMedium, lineHeight = 20.sp)
                }
            }
        }
    }
}
""",
    }
