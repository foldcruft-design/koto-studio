package com.koto.studio.ui.screens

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
    val lines = remember(raw) { raw.split('\n') }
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
