package com.koto.studio.projects

import com.koto.studio.core.FileSafetyUtils
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream
import java.io.InputStream
import java.io.OutputStream
import java.util.zip.ZipEntry
import java.util.zip.ZipInputStream
import java.util.zip.ZipOutputStream

/**
 * Safe ZIP import/export guarding against Zip Slip (directory traversal) and zip bombs.
 */
object SafeZipManager {
    private const val MAX_EXTRACTED_BYTES = 250L * 1024L * 1024L // 250 MB safety cap
    private const val MAX_ENTRIES = 10_000

    fun extractSafely(zipInput: InputStream, targetDir: File): Int {
        if (!targetDir.exists()) targetDir.mkdirs()
        var extractedCount = 0
        var totalBytes = 0L
        val buffer = ByteArray(8 * 1024)

        ZipInputStream(zipInput).use { zis ->
            var entry: ZipEntry? = zis.nextEntry
            while (entry != null) {
                extractedCount++
                require(extractedCount <= MAX_ENTRIES) { "Архив содержит слишком много файлов" }

                val outFile = FileSafetyUtils.resolveSafeChild(targetDir, entry.name)
                if (entry.isDirectory) {
                    outFile.mkdirs()
                } else {
                    outFile.parentFile?.mkdirs()
                    FileOutputStream(outFile).use { fos ->
                        var read = zis.read(buffer)
                        while (read > 0) {
                            totalBytes += read
                            require(totalBytes <= MAX_EXTRACTED_BYTES) { "Превышен лимит распаковки архива" }
                            fos.write(buffer, 0, read)
                            read = zis.read(buffer)
                        }
                    }
                }
                zis.closeEntry()
                entry = zis.nextEntry
            }
        }
        return extractedCount
    }

    fun exportDirectory(sourceDir: File, output: OutputStream): Int {
        var count = 0
        val base = sourceDir.canonicalFile
        ZipOutputStream(output).use { zos ->
            base.walkTopDown().filter { it.isFile }.forEach { file ->
                val rel = file.canonicalFile.relativeTo(base).path.replace('\\', '/')
                zos.putNextEntry(ZipEntry(rel))
                FileInputStream(file).use { it.copyTo(zos) }
                zos.closeEntry()
                count++
            }
        }
        return count
    }
}
