package com.koto.studio.packages

import com.koto.studio.core.AppResult
import com.koto.studio.core.runAppCatching
import com.koto.studio.domain.model.PackageCompatibility
import com.koto.studio.domain.model.PyPiPackageInfo
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import java.io.InputStream
import java.net.HttpURLConnection
import java.net.URL

/**
 * Real PyPI REST JSON client (https://pypi.org/pypi/{pkg}/json).
 * Honestly classifies pure-Python wheels vs native C/C++ ARM64 wheels.
 */
object PyPiClient {
    private val json = Json { ignoreUnknownKeys = true }

    // Packages bundled offline in Chaquopy Gradle build (app/build.gradle.kts).
    val BUNDLED_IN_APK = setOf("requests", "rich", "sympy")

    // Well-known packages requiring native C/C++ compilation or Chaquopy prebuilt ARM64 wheels.
    val NATIVE_ARM64_PACKAGES = setOf("numpy", "pillow", "matplotlib", "scipy", "pandas", "opencv-python", "cryptography")

    fun fetchPackage(rawName: String, requestedVersion: String? = null): AppResult<PyPiPackageInfo> =
        runAppCatching {
            val normalized = RequirementsParser.normalizeName(rawName)
            require(normalized.isNotEmpty()) { "Введите имя пакета" }

            val stdlib = StdlibClassifier.classify(rawName)
            if (stdlib != null) {
                return@runAppCatching PyPiPackageInfo(
                    name = stdlib.name,
                    latestVersion = "stdlib (Python 3.12)",
                    summary = stdlib.description,
                    compatibility = PackageCompatibility.BUNDLED_IN_APK,
                    compatibilityNote = if (stdlib.hasTurtleCanvasShim) {
                        "Стандартный модуль (Tk недоступен на Android). В Koto Studio работает встроенный Turtle Canvas."
                    } else if (stdlib.requiresTkGui) {
                        "Требуется Tcl/Tk GUI — не поддерживается на Android и не устанавливается через PyPI."
                    } else {
                        "Встроен в стандартную библиотеку Python 3.12 — установка не требуется."
                    }
                )
            }

            val endpoint = if (requestedVersion.isNullOrBlank()) {
                "https://pypi.org/pypi/$normalized/json"
            } else {
                "https://pypi.org/pypi/$normalized/$requestedVersion/json"
            }

            val body = httpGetText(endpoint)
            val root = json.parseToJsonElement(body).jsonObject
            val info = root["info"]?.jsonObject ?: error("Некорректный ответ PyPI")
            val pkgName = info["name"]?.jsonPrimitive?.content ?: normalized
            val version = info["version"]?.jsonPrimitive?.content.orEmpty()
            val summary = info["summary"]?.jsonPrimitive?.content.orEmpty()

            val requiresDist = info["requires_dist"]?.jsonArray
                ?.mapNotNull { it.jsonPrimitive.content }
                ?.filter { !it.contains("extra ==") }
                .orEmpty()

            val releases = root["releases"]?.jsonObject?.keys
                ?.filter { it.isNotBlank() }
                ?.toList()
                ?.sortedDescending()
                ?.take(20)
                ?: listOf(version)

            val urlsArray = root["urls"]?.jsonArray.orEmpty()
            val pureWheel = urlsArray.map { it.jsonObject }.firstOrNull { entry ->
                val filename = entry["filename"]?.jsonPrimitive?.content.orEmpty()
                filename.endsWith("py3-none-any.whl") || filename.endsWith("py2.py3-none-any.whl")
            }

            val wheelUrl = pureWheel?.get("url")?.jsonPrimitive?.content
            val wheelFileName = pureWheel?.get("filename")?.jsonPrimitive?.content
            val wheelSha256 = pureWheel?.get("digests")?.jsonObject?.get("sha256")?.jsonPrimitive?.content

            val (compatibility, note) = when {
                normalized in BUNDLED_IN_APK ->
                    PackageCompatibility.BUNDLED_IN_APK to "Уже встроен в APK (Chaquopy 17.2)."
                pureWheel != null ->
                    PackageCompatibility.PURE_PYTHON_RUNTIME_OK to "Совместим: pure-Python wheel (устанавливается напрямую в проект)."
                normalized in NATIVE_ARM64_PACKAGES ->
                    PackageCompatibility.NATIVE_BUILD_TIME_ONLY to "Требуется нативная ARM64 сборка (C/C++). Нельзя установить как pure-Python wheel во время работы."
                else ->
                    PackageCompatibility.NATIVE_BUILD_TIME_ONLY to "Совместимый pure-Python wheel не найден на PyPI."
            }

            PyPiPackageInfo(
                name = pkgName,
                latestVersion = version,
                summary = summary,
                availableVersions = releases,
                requiresDist = requiresDist,
                compatibility = compatibility,
                wheelUrl = wheelUrl,
                wheelFileName = wheelFileName,
                wheelSha256 = wheelSha256,
                compatibilityNote = note
            )
        }

    fun downloadWheel(url: String, onProgress: (Int) -> Unit, consume: (InputStream) -> Unit) {
        val conn = (URL(url).openConnection() as HttpURLConnection).apply {
            connectTimeout = 15_000
            readTimeout = 30_000
            requestMethod = "GET"
            setRequestProperty("User-Agent", "KotoStudio/0.2 Android")
        }
        try {
            val code = conn.responseCode
            require(code in 200..299) { "Ошибка загрузки wheel: HTTP $code" }
            val total = conn.contentLengthLong
            conn.inputStream.use { raw ->
                val wrapped = object : InputStream() {
                    var readBytes = 0L
                    var lastPct = -1
                    override fun read(): Int {
                        val b = raw.read()
                        if (b >= 0) track(1)
                        return b
                    }
                    override fun read(b: ByteArray, off: Int, len: Int): Int {
                        val n = raw.read(b, off, len)
                        if (n > 0) track(n.toLong())
                        return n
                    }
                    private fun track(delta: Long) {
                        readBytes += delta
                        if (total > 0) {
                            val pct = ((readBytes * 100) / total).toInt().coerceIn(0, 100)
                            if (pct != lastPct) {
                                lastPct = pct
                                onProgress(pct)
                            }
                        }
                    }
                }
                consume(wrapped)
            }
            onProgress(100)
        } finally {
            conn.disconnect()
        }
    }

    private fun httpGetText(endpoint: String): String {
        val conn = (URL(endpoint).openConnection() as HttpURLConnection).apply {
            connectTimeout = 12_000
            readTimeout = 15_000
            requestMethod = "GET"
            setRequestProperty("Accept", "application/json")
            setRequestProperty("User-Agent", "KotoStudio/0.2 Android")
        }
        try {
            val code = conn.responseCode
            if (code == 404) error("Пакет или версия не найдены на PyPI (404)")
            require(code in 200..299) { "PyPI вернул ошибку HTTP $code" }
            return conn.inputStream.bufferedReader(Charsets.UTF_8).use { it.readText() }
        } finally {
            conn.disconnect()
        }
    }
}
