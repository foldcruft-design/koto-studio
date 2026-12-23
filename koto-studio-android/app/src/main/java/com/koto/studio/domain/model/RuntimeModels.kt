package com.koto.studio.domain.model

import kotlinx.serialization.Serializable

@Serializable
enum class ConsoleStreamType {
    STDOUT,
    STDERR,
    STDIN_ECHO,
    SYSTEM,
    BUILD
}

@Serializable
data class ConsoleEntry(
    val id: Long,
    val stream: ConsoleStreamType,
    val text: String,
    val timestampMillis: Long = System.currentTimeMillis()
)

@Serializable
enum class RunState {
    IDLE,
    STARTING,
    RUNNING,
    WAITING_FOR_INPUT,
    STOPPING,
    FINISHED,
    FAILED
}

@Serializable
enum class RuntimeKind(val displayName: String) {
    PYTHON_CHAQUOPY("Python 3.12 (Chaquopy ARM64)"),
    WEB_PREVIEW("Web Preview (HTML/CSS/JS)"),
    UNAVAILABLE("Среда исполнения отсутствует")
}

@Serializable
data class RunConfiguration(
    val projectId: String,
    val entryRelativePath: String,
    val arguments: String = "",
    val workingDirectoryRelative: String = "",
    val runtimeKind: RuntimeKind = RuntimeKind.PYTHON_CHAQUOPY
)

@Serializable
enum class PackageCompatibility {
    PURE_PYTHON_RUNTIME_OK,
    BUNDLED_IN_APK,
    NATIVE_BUILD_TIME_ONLY,
    UNKNOWN
}

@Serializable
data class PyPiPackageInfo(
    val name: String,
    val latestVersion: String,
    val summary: String,
    val availableVersions: List<String> = emptyList(),
    val requiresDist: List<String> = emptyList(),
    val compatibility: PackageCompatibility = PackageCompatibility.UNKNOWN,
    val wheelUrl: String? = null,
    val wheelFileName: String? = null,
    val wheelSha256: String? = null,
    val compatibilityNote: String = ""
)

@Serializable
data class InstalledPackageRecord(
    val name: String,
    val version: String,
    val source: String, // "runtime-pypi" or "bundled-chaquopy"
    val installedAtMillis: Long = System.currentTimeMillis(),
    val files: List<String> = emptyList(),
    val dependencies: List<String> = emptyList()
)

@Serializable
data class PackageOperationState(
    val busy: Boolean = false,
    val packageName: String = "",
    val stage: String = "",
    val progressPercent: Int = 0,
    val lastError: String? = null,
    val lastLog: String? = null
)

@Serializable
data class ProjectSessionState(
    val openRelativePaths: List<String> = emptyList(),
    val activeRelativePath: String? = null,
    val cursorByPath: Map<String, String> = emptyMap() // "line:column"
)
