package com.koto.studio

import com.koto.studio.packages.WheelInstaller
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.nio.file.Files
import java.security.MessageDigest
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream

class WheelInstallerTest {
    @Test
    fun installsVerifiesSha256AndUninstallsPureWheel() {
        val projectDir = Files.createTempDirectory("koto-whl-test").toFile()
        try {
            val whlBytes = ByteArrayOutputStream().apply {
                ZipOutputStream(this).use { zos ->
                    zos.putNextEntry(ZipEntry("demo_pkg/__init__.py"))
                    zos.write("VALUE = 42".toByteArray())
                    zos.closeEntry()
                }
            }.toByteArray()
            val sha = MessageDigest.getInstance("SHA-256").digest(whlBytes)
                .joinToString("") { "%02x".format(it) }

            val rec = WheelInstaller.installWheelArchive(
                projectDir = projectDir,
                packageName = "demo-pkg",
                version = "1.0.0",
                dependencies = emptyList(),
                expectedSha256 = sha,
                wheelStream = ByteArrayInputStream(whlBytes)
            )
            assertEquals("1.0.0", rec.version)
            assertTrue(WheelInstaller.sitePackagesDir(projectDir).resolve("demo_pkg/__init__.py").exists())

            val badShaRejected = runCatching {
                WheelInstaller.installWheelArchive(
                    projectDir = projectDir,
                    packageName = "demo-pkg",
                    version = "1.0.1",
                    dependencies = emptyList(),
                    expectedSha256 = "deadbeef",
                    wheelStream = ByteArrayInputStream(whlBytes)
                )
            }.isFailure
            assertTrue(badShaRejected)

            assertTrue(WheelInstaller.uninstall(projectDir, "demo-pkg"))
        } finally {
            projectDir.deleteRecursively()
        }
    }
}
