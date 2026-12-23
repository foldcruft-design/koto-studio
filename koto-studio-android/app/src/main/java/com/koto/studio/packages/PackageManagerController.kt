package com.koto.studio.packages

import com.koto.studio.core.AppResult
import com.koto.studio.domain.model.InstalledPackageRecord
import com.koto.studio.domain.model.PackageCompatibility
import com.koto.studio.domain.model.PackageOperationState
import com.koto.studio.domain.model.PyPiPackageInfo
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.File

/**
 * Coordinates real PyPI lookup, recursive pure-Python wheel installation, upgrades,
 * uninstall, and requirements.txt installation for a specific project directory.
 */
class PackageManagerController(
    private val historyStore: InstallHistoryStore = InstallHistoryStore()
) {
    suspend fun search(query: String): AppResult<PyPiPackageInfo> =
        withContext(Dispatchers.IO) { PyPiClient.fetchPackage(query.trim()) }

    suspend fun install(
        projectDir: File,
        packageName: String,
        version: String? = null,
        onProgress: (PackageOperationState) -> Unit,
        visited: MutableSet<String> = mutableSetOf()
    ): AppResult<InstalledPackageRecord> = withContext(Dispatchers.IO) {
        val stdlib = StdlibClassifier.classify(packageName)
        if (stdlib != null) {
            historyStore.record(projectDir, stdlib.name, "stdlib", PackageHistoryAction.STDLIB_INFO, stdlib.description)
            val msg = if (stdlib.hasTurtleCanvasShim) {
                "turtle — модуль stdlib (Tk не поддерживается на Android). Используйте встроенный Turtle Canvas."
            } else {
                "${stdlib.name} входит в стандартную библиотеку Python 3.12 и не требует установки с PyPI."
            }
            onProgress(PackageOperationState(false, stdlib.name, "Встроенный модуль", 100, lastLog = msg))
            return@withContext AppResult.Failure(msg)
        }

        val normalized = RequirementsParser.normalizeName(packageName)
        if (!visited.add(normalized)) {
            return@withContext AppResult.Failure("Циклическая зависимость пропущена: $packageName")
        }
        onProgress(PackageOperationState(true, packageName, "Запрос метаданных PyPI…", 10))
        val infoRes = PyPiClient.fetchPackage(normalized, version)
        if (infoRes is AppResult.Failure) {
            historyStore.record(projectDir, packageName, version.orEmpty(), PackageHistoryAction.ERROR, infoRes.message)
            onProgress(PackageOperationState(false, packageName, "Ошибка", 0, lastError = infoRes.message))
            return@withContext infoRes
        }
        val info = (infoRes as AppResult.Success).value
        when (info.compatibility) {
            PackageCompatibility.BUNDLED_IN_APK -> {
                val rec = InstalledPackageRecord(info.name, "APK-bundled", "bundled-chaquopy")
                onProgress(PackageOperationState(false, info.name, "Готово", 100, lastLog = "${info.name} уже встроен в APK (Chaquopy)."))
                AppResult.Success(rec)
            }
            PackageCompatibility.NATIVE_BUILD_TIME_ONLY, PackageCompatibility.UNKNOWN -> {
                val msg = "${info.name}: ${info.compatibilityNote}"
                historyStore.record(projectDir, info.name, info.latestVersion, PackageHistoryAction.ERROR, msg)
                onProgress(PackageOperationState(false, info.name, "Несовместим для runtime", 0, lastError = msg))
                AppResult.Failure(msg)
            }
            PackageCompatibility.PURE_PYTHON_RUNTIME_OK -> {
                val url = info.wheelUrl ?: return@withContext AppResult.Failure("Не найден URL wheel для ${info.name}")
                try {
                    onProgress(PackageOperationState(true, info.name, "Загрузка ${info.wheelFileName}…", 20))
                    var record: InstalledPackageRecord? = null
                    PyPiClient.downloadWheel(
                        url = url,
                        onProgress = { pct ->
                            onProgress(PackageOperationState(true, info.name, "Загрузка ${info.name} ($pct%)…", 20 + (pct * 60 / 100)))
                        },
                        consume = { stream ->
                            onProgress(PackageOperationState(true, info.name, "Проверка SHA-256 и распаковка…", 85))
                            record = WheelInstaller.installWheelArchive(
                                projectDir = projectDir,
                                packageName = info.name,
                                version = info.latestVersion,
                                dependencies = info.requiresDist.take(20),
                                expectedSha256 = info.wheelSha256,
                                wheelStream = stream
                            )
                        }
                    )
                    // Install pure-Python direct dependencies best-effort
                    for (depRaw in info.requiresDist.take(12)) {
                        val depSpec = RequirementsParser.parseSingle(depRaw) ?: continue
                        val depNorm = RequirementsParser.normalizeName(depSpec.name)
                        if (depNorm !in visited && depNorm !in PyPiClient.BUNDLED_IN_APK) {
                            install(projectDir, depSpec.name, depSpec.pinnedVersion, onProgress, visited)
                        }
                    }
                    val installed = record ?: error("Не удалось сохранить пакет ${info.name}")
                    historyStore.record(
                        projectDir,
                        installed.name,
                        installed.version,
                        PackageHistoryAction.INSTALL,
                        "Установлено (${installed.files.size} файлов)"
                    )
                    onProgress(
                        PackageOperationState(
                            busy = false,
                            packageName = info.name,
                            stage = "Установлено",
                            progressPercent = 100,
                            lastLog = "Установлен ${installed.name}==${installed.version} (${installed.files.size} файлов)"
                        )
                    )
                    AppResult.Success(installed)
                } catch (t: Throwable) {
                    val err = "Ошибка установки ${info.name}: ${t.message ?: t.javaClass.simpleName}"
                    historyStore.record(projectDir, info.name, info.latestVersion, PackageHistoryAction.ERROR, err)
                    onProgress(PackageOperationState(false, info.name, "Ошибка", 0, lastError = err))
                    AppResult.Failure(err, t)
                }
            }
        }
    }

    suspend fun installFromRequirements(
        projectDir: File,
        requirementsFile: File,
        onProgress: (PackageOperationState) -> Unit
    ): List<String> = withContext(Dispatchers.IO) {
        if (!requirementsFile.exists()) return@withContext listOf("requirements.txt не найден")
        val specs = RequirementsParser.parse(requirementsFile.readText())
        val logs = mutableListOf<String>()
        for (spec in specs) {
            val res = install(projectDir, spec.name, spec.pinnedVersion, onProgress)
            when (res) {
                is AppResult.Success -> logs.add("OK: ${spec.name} (${res.value.version})")
                is AppResult.Failure -> logs.add("ERR: ${spec.name} — ${res.message}")
            }
        }
        logs
    }
}
