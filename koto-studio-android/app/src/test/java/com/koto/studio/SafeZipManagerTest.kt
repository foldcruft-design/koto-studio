package com.koto.studio

import com.koto.studio.projects.SafeZipManager
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.nio.file.Files
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream

class SafeZipManagerTest {
    @Test
    fun extractsSafeArchiveAndRejectsZipSlip() {
        val target = Files.createTempDirectory("koto-zip-test").toFile()
        try {
            val goodZip = ByteArrayOutputStream().apply {
                ZipOutputStream(this).use { zos ->
                    zos.putNextEntry(ZipEntry("hello/world.txt"))
                    zos.write("Koto".toByteArray())
                    zos.closeEntry()
                }
            }.toByteArray()
            val count = SafeZipManager.extractSafely(ByteArrayInputStream(goodZip), target)
            assertEquals(1, count)
            assertTrue(target.resolve("hello/world.txt").readText() == "Koto")

            val maliciousZip = ByteArrayOutputStream().apply {
                ZipOutputStream(this).use { zos ->
                    zos.putNextEntry(ZipEntry("../escape.txt"))
                    zos.write("bad".toByteArray())
                    zos.closeEntry()
                }
            }.toByteArray()
            val blocked = runCatching { SafeZipManager.extractSafely(ByteArrayInputStream(maliciousZip), target) }.isFailure
            assertTrue(blocked)
        } finally {
            target.deleteRecursively()
        }
    }
}
