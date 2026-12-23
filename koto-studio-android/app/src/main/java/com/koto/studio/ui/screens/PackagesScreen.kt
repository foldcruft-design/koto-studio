package com.koto.studio.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.DeleteOutline
import androidx.compose.material.icons.filled.Download
import androidx.compose.material.icons.filled.HelpOutline
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.Icon
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.core.AppResult
import com.koto.studio.domain.model.InstalledPackageRecord
import com.koto.studio.domain.model.PackageCompatibility
import com.koto.studio.domain.model.PackageOperationState
import com.koto.studio.domain.model.PyPiPackageInfo
import com.koto.studio.packages.InstallHistoryStore
import com.koto.studio.packages.PackageHistoryEntry
import com.koto.studio.packages.PackageManagerController
import com.koto.studio.packages.RequirementsParser
import com.koto.studio.packages.StdlibClassifier
import com.koto.studio.packages.WheelInstaller
import com.koto.studio.ui.glass.GlassButton
import com.koto.studio.ui.glass.GlassDialog
import com.koto.studio.ui.glass.GlassIconButton
import com.koto.studio.ui.glass.GlassStatusBadge
import com.koto.studio.ui.glass.GlassSurface
import com.koto.studio.ui.theme.KotoPalette
import kotlinx.coroutines.launch
import java.io.File

private enum class PackageTab(val label: String) {
    SEARCH("Поиск"),
    INSTALLED("Установленные"),
    UPDATES("Обновления"),
    DEPENDENCIES("Зависимости"),
    BUILT_IN("Встроенные"),
    HISTORY("История")
}

@Composable
fun PackagesScreen(
    projectName: String,
    projectDir: File,
    controller: PackageManagerController,
    historyStore: InstallHistoryStore,
    onOpenTurtleCanvas: () -> Unit = {},
    onBack: () -> Unit
) {
    val scope = rememberCoroutineScope()
    var selectedTab by remember { mutableStateOf(PackageTab.SEARCH) }
    var query by remember { mutableStateOf("") }
    var searchResult by remember { mutableStateOf<PyPiPackageInfo?>(null) }
    var installed by remember { mutableStateOf<List<InstalledPackageRecord>>(emptyList()) }
    var history by remember { mutableStateOf<List<PackageHistoryEntry>>(emptyList()) }
    var opState by remember { mutableStateOf(PackageOperationState()) }
    var showHelp by remember { mutableStateOf(false) }

    val reqFile = remember(projectDir.absolutePath) { File(projectDir, "requirements.txt") }
    val reqSpecs = remember(projectDir.absolutePath, selectedTab) {
        if (reqFile.exists()) RequirementsParser.parse(reqFile.readText()) else emptyList()
    }
    val stdlibModules = remember { StdlibClassifier.allModules() }

    fun refreshLocal() {
        installed = WheelInstaller.listInstalled(projectDir)
        history = historyStore.load(projectDir)
    }

    LaunchedEffect(projectDir.absolutePath) { refreshLocal() }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .statusBarsPadding()
            .navigationBarsPadding()
    ) {
        GlassSurface(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 12.dp, vertical = 8.dp),
            shape = RoundedCornerShape(18.dp)
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 8.dp, vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                GlassIconButton(Icons.AutoMirrored.Filled.ArrowBack, "Назад", onBack)
                Column(modifier = Modifier.weight(1f)) {
                    Text("Пакеты Python", fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
                    Text(
                        projectName,
                        fontSize = 11.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1
                    )
                }
                GlassIconButton(Icons.Default.HelpOutline, "Справка", { showHelp = true }, size = 34.dp, iconSize = 18.dp)
                GlassIconButton(Icons.Default.Refresh, "Обновить", { refreshLocal() }, size = 34.dp, iconSize = 18.dp)
            }
        }

        // Scrollable 6-section glass tab bar (no giant info wall)
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState())
                .padding(horizontal = 12.dp, vertical = 4.dp),
            horizontalArrangement = Arrangement.spacedBy(6.dp)
        ) {
            PackageTab.entries.forEach { tab ->
                GlassButton(
                    onClick = { selectedTab = tab },
                    accent = selectedTab == tab,
                    shape = RoundedCornerShape(12.dp),
                    contentPadding = PaddingValues(horizontal = 12.dp, vertical = 7.dp)
                ) {
                    Text(tab.label, fontSize = 12.sp, maxLines = 1, softWrap = false)
                }
            }
        }

        if (opState.busy || opState.lastError != null || opState.lastLog != null) {
            GlassSurface(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 12.dp, vertical = 4.dp),
                shape = RoundedCornerShape(14.dp)
            ) {
                Column(
                    modifier = Modifier.padding(12.dp),
                    verticalArrangement = Arrangement.spacedBy(6.dp)
                ) {
                    if (opState.busy) {
                        Text("${opState.packageName}: ${opState.stage}", fontSize = 12.sp, fontWeight = FontWeight.Medium)
                        LinearProgressIndicator(
                            progress = { opState.progressPercent / 100f },
                            modifier = Modifier.fillMaxWidth()
                        )
                    }
                    opState.lastError?.let {
                        Text(it, fontSize = 12.sp, color = MaterialTheme.colorScheme.error)
                    }
                    opState.lastLog?.let {
                        Text(it, fontSize = 12.sp, color = KotoPalette.RunGreen)
                    }
                }
            }
        }

        LazyColumn(
            modifier = Modifier.weight(1f),
            contentPadding = PaddingValues(12.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            when (selectedTab) {
                PackageTab.SEARCH -> {
                    item {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            OutlinedTextField(
                                value = query,
                                onValueChange = { query = it },
                                singleLine = true,
                                label = { Text("Пакет PyPI (напр. colorama, turtle)") },
                                modifier = Modifier.weight(1f)
                            )
                            GlassButton(
                                onClick = {
                                    if (query.isNotBlank() && !opState.busy) {
                                        opState = PackageOperationState(true, query.trim(), "Поиск…", 20)
                                        scope.launch {
                                            when (val r = controller.search(query)) {
                                                is AppResult.Success -> {
                                                    searchResult = r.value
                                                    opState = PackageOperationState()
                                                }
                                                is AppResult.Failure -> {
                                                    searchResult = null
                                                    opState = PackageOperationState(lastError = r.message)
                                                }
                                            }
                                        }
                                    }
                                },
                                accent = true,
                                contentPadding = PaddingValues(horizontal = 14.dp, vertical = 14.dp)
                            ) {
                                Icon(Icons.Default.Search, contentDescription = "Найти")
                            }
                        }
                    }

                    searchResult?.let { pkg ->
                        item {
                            val badgeColor = when (pkg.compatibility) {
                                PackageCompatibility.PURE_PYTHON_RUNTIME_OK -> KotoPalette.RunGreen
                                PackageCompatibility.BUNDLED_IN_APK -> KotoPalette.CalmBlue
                                else -> KotoPalette.WarningAmber
                            }
                            val badgeLabel = when (pkg.compatibility) {
                                PackageCompatibility.PURE_PYTHON_RUNTIME_OK -> "Совместим (pure-Python)"
                                PackageCompatibility.BUNDLED_IN_APK -> "Встроен / stdlib"
                                else -> "Требуется ARM64"
                            }
                            GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(18.dp)) {
                                Column(
                                    modifier = Modifier.padding(14.dp),
                                    verticalArrangement = Arrangement.spacedBy(8.dp)
                                ) {
                                    Row(
                                        modifier = Modifier.fillMaxWidth(),
                                        horizontalArrangement = Arrangement.SpaceBetween,
                                        verticalAlignment = Alignment.CenterVertically
                                    ) {
                                        Column(modifier = Modifier.weight(1f)) {
                                            Text(pkg.name, fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
                                            Text("Версия: ${pkg.latestVersion}", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                        }
                                        GlassStatusBadge(badgeLabel, badgeColor)
                                    }
                                    if (pkg.summary.isNotBlank()) {
                                        Text(pkg.summary, fontSize = 13.sp)
                                    }
                                    Text(pkg.compatibilityNote, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                        if (pkg.compatibility == PackageCompatibility.PURE_PYTHON_RUNTIME_OK) {
                                            GlassButton(
                                                onClick = {
                                                    scope.launch {
                                                        controller.install(projectDir, pkg.name, pkg.latestVersion, { opState = it })
                                                        refreshLocal()
                                                    }
                                                },
                                                enabled = !opState.busy,
                                                accent = true
                                            ) {
                                                Icon(Icons.Default.Download, null)
                                                Text("Установить", maxLines = 1)
                                            }
                                        }
                                        if (pkg.name.equals("turtle", ignoreCase = true)) {
                                            GlassButton(onClick = onOpenTurtleCanvas, accent = true) {
                                                Text("Открыть Turtle Canvas", maxLines = 1)
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }

                PackageTab.INSTALLED -> {
                    val runtimeOnly = installed.filter { it.source == "runtime-pypi" }
                    if (runtimeOnly.isEmpty()) {
                        item {
                            Text("В проект пока не установлены внешние pure-Python пакеты.", fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    } else {
                        items(runtimeOnly, key = { it.name }) { rec ->
                            GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
                                Row(
                                    modifier = Modifier.fillMaxWidth().padding(14.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Column(modifier = Modifier.weight(1f)) {
                                        Text(rec.name, fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
                                        Text("v${rec.version} • файлов: ${rec.files.size}", fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                    }
                                    GlassIconButton(
                                        Icons.Default.DeleteOutline,
                                        "Удалить пакет",
                                        tint = MaterialTheme.colorScheme.error,
                                        onClick = {
                                            WheelInstaller.uninstall(projectDir, rec.name)
                                            refreshLocal()
                                        }
                                    )
                                }
                            }
                        }
                    }
                }

                PackageTab.UPDATES -> {
                    val runtimeOnly = installed.filter { it.source == "runtime-pypi" }
                    item {
                        Text(
                            if (runtimeOnly.isEmpty()) "Нет установленных пакетов для проверки обновлений."
                            else "Нажмите «Проверить» рядом с пакетом для сверки с последней версией на PyPI.",
                            fontSize = 12.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                    items(runtimeOnly, key = { "upd_${it.name}" }) { rec ->
                        GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(16.dp)) {
                            Row(
                                modifier = Modifier.fillMaxWidth().padding(14.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                Column(modifier = Modifier.weight(1f)) {
                                    Text(rec.name, fontWeight = FontWeight.SemiBold)
                                    Text("Текущая версия: ${rec.version}", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                }
                                GlassButton(
                                    onClick = {
                                        scope.launch {
                                            controller.install(projectDir, rec.name, null, { opState = it })
                                            refreshLocal()
                                        }
                                    },
                                    enabled = !opState.busy
                                ) { Text("Обновить", fontSize = 12.sp) }
                            }
                        }
                    }
                }

                PackageTab.DEPENDENCIES -> {
                    item {
                        GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(18.dp)) {
                            Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                Text("requirements.txt", fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
                                Text(
                                    if (reqFile.exists()) "Найдено записей: ${reqSpecs.size}"
                                    else "Файл requirements.txt отсутствует в корне проекта.",
                                    fontSize = 12.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                                if (reqFile.exists() && reqSpecs.isNotEmpty()) {
                                    GlassButton(
                                        onClick = {
                                            scope.launch {
                                                val logs = controller.installFromRequirements(projectDir, reqFile, { opState = it })
                                                opState = PackageOperationState(lastLog = logs.joinToString("\n"))
                                                refreshLocal()
                                            }
                                        },
                                        enabled = !opState.busy,
                                        accent = true
                                    ) { Text("Установить зависимости") }
                                }
                            }
                        }
                    }
                    items(reqSpecs, key = { it.rawLine }) { spec ->
                        GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(14.dp)) {
                            Row(
                                modifier = Modifier.fillMaxWidth().padding(12.dp),
                                horizontalArrangement = Arrangement.SpaceBetween
                            ) {
                                Text(spec.name, fontWeight = FontWeight.Medium)
                                Text(spec.pinnedVersion ?: "latest", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                        }
                    }
                }

                PackageTab.BUILT_IN -> {
                    items(installed.filter { it.source == "bundled-chaquopy" }, key = { "b_${it.name}" }) { rec ->
                        GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(14.dp)) {
                            Row(
                                modifier = Modifier.fillMaxWidth().padding(12.dp),
                                horizontalArrangement = Arrangement.SpaceBetween,
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Text(rec.name, fontWeight = FontWeight.SemiBold)
                                GlassStatusBadge("Встроен в APK", KotoPalette.CalmBlue)
                            }
                        }
                    }
                    items(stdlibModules, key = { "std_${it.name}" }) { mod ->
                        GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(14.dp)) {
                            Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Text(mod.name, fontWeight = FontWeight.SemiBold)
                                    GlassStatusBadge(
                                        label = when {
                                            mod.hasTurtleCanvasShim -> "Turtle Canvas"
                                            mod.requiresTkGui -> "Нет GUI Tk"
                                            else -> "stdlib"
                                        },
                                        color = if (mod.requiresTkGui && !mod.hasTurtleCanvasShim) KotoPalette.WarningAmber else KotoPalette.RunGreen
                                    )
                                }
                                Text(mod.description, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                if (mod.hasTurtleCanvasShim) {
                                    GlassButton(onClick = onOpenTurtleCanvas, accent = true) {
                                        Text("Открыть Turtle Canvas", fontSize = 12.sp)
                                    }
                                }
                            }
                        }
                    }
                }

                PackageTab.HISTORY -> {
                    if (history.isEmpty()) {
                        item {
                            Text("История установок пуста.", fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    } else {
                        items(history, key = { it.id }) { entry ->
                            GlassSurface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(14.dp)) {
                                Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                    Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                                        Text("${entry.packageName} ${entry.version}".trim(), fontWeight = FontWeight.Medium)
                                        GlassStatusBadge(entry.action.label, MaterialTheme.colorScheme.primary)
                                    }
                                    Text(entry.message, fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    if (showHelp) {
        GlassDialog(
            title = "Как работают пакеты Python",
            onDismiss = { showHelp = false },
            content = {
                Text(
                    "1. Pure-Python пакеты (wheel *-none-any.whl) скачиваются с PyPI, проверяются по SHA-256 и устанавливаются в изолированную папку проекта.\n\n" +
                        "2. Встроенные модули Python (math, json, random и др.) и requests/rich/sympy уже доступны без установки.\n\n" +
                        "3. Модуль turtle зависит от Tcl/Tk и не ставится с PyPI, но в Koto Studio работает встроенный Android Turtle Canvas с базовым набором команд.",
                    fontSize = 13.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            },
            actions = {
                GlassButton(onClick = { showHelp = false }, accent = true) { Text("Понятно") }
            }
        )
    }
}
