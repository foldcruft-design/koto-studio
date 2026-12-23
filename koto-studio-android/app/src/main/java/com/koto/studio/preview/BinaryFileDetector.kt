package com.koto.studio.preview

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
