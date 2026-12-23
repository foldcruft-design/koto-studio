package com.koto.studio.editor

import com.koto.studio.core.PerformanceGuard
import java.io.BufferedReader
import java.io.File
import java.io.FileInputStream
import java.io.InputStreamReader
import java.nio.charset.StandardCharsets

data class LoadedDocument(
    val text: String,
    val lineCount: Int,
    val isTruncated: Boolean,
    val sizeBytes: Long
)

object LargeFileReader {
    fun readSafely(file: File, maxBytes: Long = PerformanceGuard.MAX_DIRECT_OPEN_BYTES): LoadedDocument {
        val size = file.length()
        val limit = maxBytes.coerceAtLeast(1024L)
        val sb = StringBuilder()
        var bytesRead = 0L
        var lines = 0
        var truncated = false

        BufferedReader(InputStreamReader(FileInputStream(file), StandardCharsets.UTF_8), 32 * 1024).use { reader ->
            var line = reader.readLine()
            while (line != null) {
                val estimated = line.toByteArray(StandardCharsets.UTF_8).size + 1L
                if (bytesRead + estimated > limit) {
                    truncated = true
                    break
                }
                if (lines > 0) sb.append('\n')
                sb.append(line)
                bytesRead += estimated
                lines++
                line = reader.readLine()
            }
        }
        return LoadedDocument(sb.toString(), maxOf(lines, 1), truncated, size)
    }

    fun readLineWindow(text: String, startLine: Int, windowSize: Int = 200): List<String> {
        val all = text.split('\n')
        val from = (startLine - 1).coerceIn(0, all.lastIndex)
        val to = (from + windowSize).coerceAtMost(all.size)
        return all.subList(from, to)
    }
}
