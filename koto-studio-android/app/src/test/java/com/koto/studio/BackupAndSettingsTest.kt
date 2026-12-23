package com.koto.studio

import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.projects.SafeZipManager
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.FileInputStream
import java.io.FileOutputStream
import java.nio.file.Files

class BackupAndSettingsTest {
    @Test
    fun backupsRestoreAndSettingsSerialize() {
        val src = Files.createTempDirectory("koto-backup-src").toFile()
        val dst = Files.createTempDirectory("koto-backup-dst").toFile()
        val zipFile = Files.createTempFile("koto-backup", ".zip").toFile()
        try {
            src.resolve("main.py").writeText("print(42)")
            FileOutputStream(zipFile).use { SafeZipManager.exportDirectory(src, it) }
            FileInputStream(zipFile).use { SafeZipManager.extractSafely(it, dst) }
            assertTrue(dst.resolve("main.py").readText() == "print(42)")

            val settings = StudioSettings(themeMode = AppThemeMode.AMOLED, fontSizeSp = 16, tabSize = 2)
            val json = Json.encodeToString(settings)
            val decoded = Json.decodeFromString<StudioSettings>(json)
            assertEquals(settings, decoded)
        } finally {
            src.deleteRecursively()
            dst.deleteRecursively()
            zipFile.delete()
        }
    }
}
