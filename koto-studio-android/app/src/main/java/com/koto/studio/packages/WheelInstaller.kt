package com.koto.studio.packages

import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.domain.model.InstalledPackageRecord
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import java.io.File
import java.io.FileOutputStream
import java.io.InputStream
import java.security.MessageDigest
import java.util.zip.ZipEntry
import java.util.zip.ZipInputStream

/**
 * Safely unpacks verified pure-Python .whl files into an isolated per-project
 * `.koto-venv/site-packages` directory with Zip Slip protection and manifest tracking.
 */
object WheelInstaller {
    private val json = Json { prettyPrint = true; ignoreUnknownKeys = true }
    private const val MANIFEST_NAME = "koto_installed_packages.json"

    fun sitePackagesDir(projectDir: File): File =
        File(projectDir, ".koto-venv/site-packages")

    fun listInstalled(projectDir: File): List<InstalledPackageRecord> {
        val bundled = PyPiClient.BUNDLED_IN_APK.map { name ->
            InstalledPackageRecord(
                name = name,
                version = "APK-bundled",
                source = "bundled-chaquopy"
            )
        }
        val manifest = File(sitePackagesDir(projectDir), MANIFEST_NAME)
        val runtime = if (manifest.exists()) {
            runCatching {
                json.decodeFromString<List<InstalledPackageRecord>>(manifest.readText())
            }.getOrDefault(emptyList())
        } else emptyList()
        return bundled + runtime.sortedBy { it.name.lowercase() }
    }

    fun installWheelArchive(
        projectDir: File,
        packageName: String,
        version: String,
        dependencies: List<String>,
        expectedSha256: String?,
        wheelStream: InputStream
    ): InstalledPackageRecord {
        val siteDir = sitePackagesDir(projectDir).apply { mkdirs() }
        val tempFile = File.createTempFile("koto_whl_", ".whl")
        try {
            val digest = MessageDigest.getInstance("SHA-256")
            FileOutputStream(tempFile).use { fos ->
                val buf = ByteArray(8192)
                var read = wheelStream.read(buf)
                while (read > 0) {
                    digest.update(buf, 0, read)
                    fos.write(buf, 0, read)
                    read = wheelStream.read(buf)
                }
            }
            if (!expectedSha256.isNullOrBlank()) {
                val actual = digest.digest().joinToString("") { "%02x".format(it) }
                require(actual.equals(expectedSha256, ignoreCase = true)) {
                    "Контрольная сумма SHA-256 wheel не совпала! Установка прервана."
                }
            }

            // Clean older runtime version if upgrading
            uninstall(projectDir, packageName)

            val extractedFiles = mutableListOf<String>()
            ZipInputStream(tempFile.inputStream()).use { zis ->
                var entry: ZipEntry? = zis.nextEntry
                while (entry != null) {
                    if (!entry.isDirectory) {
                        val outFile = FileSafetyUtils.resolveSafeChild(siteDir, entry.name)
                        outFile.parentFile?.mkdirs()
                        FileOutputStream(outFile).use { out -> zis.copyTo(out) }
                        extractedFiles.add(entry.name)
                    }
                    zis.closeEntry()
                    entry = zis.nextEntry
                }
            }

            val record = InstalledPackageRecord(
                name = packageName,
                version = version,
                source = "runtime-pypi",
                files = extractedFiles,
                dependencies = dependencies
            )
            val current = readRuntimeManifest(siteDir)
                .filterNot { RequirementsParser.normalizeName(it.name) == RequirementsParser.normalizeName(packageName) }
            writeRuntimeManifest(siteDir, current + record)
            return record
        } finally {
            tempFile.delete()
        }
    }

    fun uninstall(projectDir: File, packageName: String): Boolean {
        val siteDir = sitePackagesDir(projectDir)
        if (!siteDir.exists()) return false
        val normalized = RequirementsParser.normalizeName(packageName)
        val current = readRuntimeManifest(siteDir)
        val target = current.firstOrNull { RequirementsParser.normalizeName(it.name) == normalized }
            ?: return false
        target.files.forEach { rel ->
            runCatching {
                val file = FileSafetyUtils.resolveSafeChild(siteDir, rel)
                if (file.exists()) file.delete()
            }
        }
        pruneEmptyDirs(siteDir)
        writeRuntimeManifest(siteDir, current.filterNot { it == target })
        return true
    }

    private fun readRuntimeManifest(siteDir: File): List<InstalledPackageRecord> {
        val manifest = File(siteDir, MANIFEST_NAME)
        if (!manifest.exists()) return emptyList()
        return runCatching {
            json.decodeFromString<List<InstalledPackageRecord>>(manifest.readText())
        }.getOrDefault(emptyList())
    }

    private fun writeRuntimeManifest(siteDir: File, records: List<InstalledPackageRecord>) {
        siteDir.mkdirs()
        File(siteDir, MANIFEST_NAME).writeText(json.encodeToString(records))
    }

    private fun pruneEmptyDirs(root: File) {
        root.walkBottomUp()
            .filter { it.isDirectory && it != root }
            .forEach { dir ->
                if (dir.listFiles().isNullOrEmpty()) dir.delete()
            }
    }
}
