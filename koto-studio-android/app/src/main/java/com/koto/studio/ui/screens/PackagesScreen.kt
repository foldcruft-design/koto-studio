package com.koto.studio.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Download
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Save
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.ExposedDropdownMenuBox
import androidx.compose.material3.ExposedDropdownMenuDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.MenuAnchorType
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.InstalledPackageRecord
import com.koto.studio.domain.model.PackageCompatibility
import com.koto.studio.domain.model.PackageOperationState
import com.koto.studio.domain.model.PyPiPackageInfo
import com.koto.studio.ui.theme.KotoPalette

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun PackagesScreen(
    projectName: String,
    installedPackages: List<InstalledPackageRecord>,
    searchedPackage: PyPiPackageInfo?,
    operationState: PackageOperationState,
    requirementsText: String,
    onBack: () -> Unit,
    onRefresh: () -> Unit,
    onSearch: (String) -> Unit,
    onInstall: (packageName: String, version: String?) -> Unit,
    onUninstall: (packageName: String) -> Unit,
    onSaveRequirements: (String) -> Unit,
    onInstallRequirements: () -> Unit
) {
    var query by remember { mutableStateOf("") }
    var selectedVersion by remember(searchedPackage?.name) {
        mutableStateOf(searchedPackage?.latestVersion.orEmpty())
    }
    var versionMenuExpanded by remember { mutableStateOf(false) }
    var reqDraft by remember { mutableStateOf(requirementsText) }

    LaunchedEffect(requirementsText) {
        reqDraft = requirementsText
    }

    Scaffold(
        containerColor = MaterialTheme.colorScheme.background,
        contentWindowInsets = WindowInsets(0, 0, 0, 0),
        topBar = {
            Column {
                TopAppBar(
                    colors = TopAppBarDefaults.topAppBarColors(
                        containerColor = MaterialTheme.colorScheme.surface,
                        titleContentColor = MaterialTheme.colorScheme.onSurface
                    ),
                    navigationIcon = {
                        IconButton(onClick = onBack) {
                            Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Назад")
                        }
                    },
                    title = {
                        Column {
                            Text(
                                text = "Пакеты Python",
                                fontSize = 16.sp,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis
                            )
                            Text(
                                text = projectName,
                                fontSize = 11.sp,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis
                            )
                        }
                    },
                    actions = {
                        IconButton(onClick = onRefresh) {
                            Icon(Icons.Default.Refresh, contentDescription = "Обновить")
                        }
                    }
                )
                HorizontalDivider(color = MaterialTheme.colorScheme.outline)
            }
        }
    ) { padding ->
        LazyColumn(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .windowInsetsPadding(WindowInsets.navigationBars.union(WindowInsets.ime)),
            contentPadding = PaddingValues(14.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            // Honest compatibility note
            item {
                Surface(
                    shape = RoundedCornerShape(10.dp),
                    color = MaterialTheme.colorScheme.surface,
                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Column(
                        modifier = Modifier.padding(12.dp),
                        verticalArrangement = Arrangement.spacedBy(4.dp)
                    ) {
                        Text(
                            text = "Изолированное окружение проекта (.koto-venv)",
                            fontSize = 12.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = MaterialTheme.colorScheme.primary
                        )
                        Text(
                            text = "Pure-Python пакеты (.whl py3-none-any) ставятся напрямую с PyPI. Встроены офлайн: requests, rich, sympy. Нативные ARM64-библиотеки (numpy, pillow, matplotlib) добавляются в Gradle (Chaquopy pip).",
                            fontSize = 11.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            lineHeight = 16.sp
                        )
                    }
                }
            }

            // PyPI search bar
            item {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    OutlinedTextField(
                        value = query,
                        onValueChange = { query = it },
                        singleLine = true,
                        label = { Text("Поиск на PyPI") },
                        placeholder = { Text("colorama, click, tabulate…") },
                        modifier = Modifier.weight(1f)
                    )
                    Button(
                        enabled = query.isNotBlank() && !operationState.busy,
                        onClick = { onSearch(query.trim()) },
                        colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primary),
                        modifier = Modifier.height(54.dp)
                    ) {
                        Icon(Icons.Default.Search, contentDescription = "Найти", modifier = Modifier.size(18.dp))
                    }
                }
            }

            // Active operation progress / logs / errors
            if (operationState.busy || operationState.lastError != null || operationState.lastLog != null) {
                item {
                    Surface(
                        shape = RoundedCornerShape(10.dp),
                        color = MaterialTheme.colorScheme.surface,
                        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Column(
                            modifier = Modifier.padding(12.dp),
                            verticalArrangement = Arrangement.spacedBy(6.dp)
                        ) {
                            if (operationState.busy) {
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween
                                ) {
                                    Text(
                                        text = "${operationState.packageName}: ${operationState.stage}",
                                        fontSize = 12.sp,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis,
                                        modifier = Modifier.weight(1f)
                                    )
                                    Text(
                                        text = "${operationState.progressPercent}%",
                                        fontSize = 11.sp,
                                        fontFamily = FontFamily.Monospace
                                    )
                                }
                                LinearProgressIndicator(
                                    progress = { (operationState.progressPercent / 100f).coerceIn(0f, 1f) },
                                    modifier = Modifier.fillMaxWidth()
                                )
                            }
                            operationState.lastLog?.let { log ->
                                Text(
                                    text = log,
                                    fontSize = 11.sp,
                                    fontFamily = FontFamily.Monospace,
                                    color = KotoPalette.RunGreen
                                )
                            }
                            operationState.lastError?.let { err ->
                                Text(
                                    text = err,
                                    fontSize = 11.sp,
                                    fontFamily = FontFamily.Monospace,
                                    color = KotoPalette.StopRed
                                )
                            }
                        }
                    }
                }
            }

            // Search result card
            searchedPackage?.let { pkg ->
                item {
                    val installed = installedPackages.firstOrNull {
                        it.name.equals(pkg.name, ignoreCase = true)
                    }
                    val compatColor = when (pkg.compatibility) {
                        PackageCompatibility.PURE_PYTHON_RUNTIME_OK -> KotoPalette.RunGreen
                        PackageCompatibility.BUNDLED_IN_APK -> KotoPalette.CalmBlue
                        PackageCompatibility.NATIVE_BUILD_TIME_ONLY -> KotoPalette.WarningAmber
                        PackageCompatibility.UNKNOWN -> MaterialTheme.colorScheme.onSurfaceVariant
                    }
                    val compatText = when (pkg.compatibility) {
                        PackageCompatibility.PURE_PYTHON_RUNTIME_OK -> "Pure-Python · готов к установке"
                        PackageCompatibility.BUNDLED_IN_APK -> "Встроен в APK (Chaquopy)"
                        PackageCompatibility.NATIVE_BUILD_TIME_ONLY -> "Нативный ARM64 · нужен rebuild APK"
                        PackageCompatibility.UNKNOWN -> "Статус неизвестен"
                    }
                    Surface(
                        shape = RoundedCornerShape(12.dp),
                        color = MaterialTheme.colorScheme.surface,
                        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Column(
                            modifier = Modifier.padding(14.dp),
                            verticalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween,
                                verticalAlignment = Alignment.CenterVertically
                            ) {
                                Text(
                                    text = pkg.name,
                                    fontSize = 16.sp,
                                    fontWeight = FontWeight.SemiBold,
                                    modifier = Modifier.weight(1f),
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis
                                )
                                Text(
                                    text = "v${pkg.latestVersion}",
                                    fontSize = 12.sp,
                                    fontFamily = FontFamily.Monospace,
                                    color = MaterialTheme.colorScheme.primary
                                )
                            }
                            if (pkg.summary.isNotBlank()) {
                                Text(
                                    text = pkg.summary,
                                    fontSize = 12.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                            Text(
                                text = compatText,
                                fontSize = 11.sp,
                                fontWeight = FontWeight.Medium,
                                color = compatColor
                            )
                            if (installed != null) {
                                Text(
                                    text = "Установлена версия: ${installed.version} (${installed.source})",
                                    fontSize = 11.sp,
                                    fontFamily = FontFamily.Monospace,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                            if (pkg.compatibilityNote.isNotBlank()) {
                                Text(
                                    text = pkg.compatibilityNote,
                                    fontSize = 11.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                            if (pkg.compatibility == PackageCompatibility.PURE_PYTHON_RUNTIME_OK) {
                                if (pkg.availableVersions.isNotEmpty()) {
                                    ExposedDropdownMenuBox(
                                        expanded = versionMenuExpanded,
                                        onExpandedChange = { versionMenuExpanded = it }
                                    ) {
                                        OutlinedTextField(
                                            value = selectedVersion.ifBlank { pkg.latestVersion },
                                            onValueChange = { selectedVersion = it },
                                            singleLine = true,
                                            label = { Text("Версия") },
                                            trailingIcon = {
                                                ExposedDropdownMenuDefaults.TrailingIcon(expanded = versionMenuExpanded)
                                            },
                                            modifier = Modifier
                                                .fillMaxWidth()
                                                .menuAnchor(MenuAnchorType.PrimaryNotEditable)
                                        )
                                        ExposedDropdownMenu(
                                            expanded = versionMenuExpanded,
                                            onDismissRequest = { versionMenuExpanded = false }
                                        ) {
                                            pkg.availableVersions.take(12).forEach { ver ->
                                                DropdownMenuItem(
                                                    text = { Text(ver, fontFamily = FontFamily.Monospace) },
                                                    onClick = {
                                                        selectedVersion = ver
                                                        versionMenuExpanded = false
                                                    }
                                                )
                                            }
                                        }
                                    }
                                }
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                                ) {
                                    Button(
                                        enabled = !operationState.busy,
                                        onClick = {
                                            onInstall(pkg.name, selectedVersion.takeIf { it.isNotBlank() })
                                        },
                                        colors = ButtonDefaults.buttonColors(containerColor = KotoPalette.RunGreen),
                                        modifier = Modifier.weight(1f)
                                    ) {
                                        Icon(Icons.Default.Download, contentDescription = null, modifier = Modifier.size(16.dp), tint = Color(0xFF06150A))
                                        Spacer(Modifier.width(6.dp))
                                        Text(
                                            text = if (installed != null) "Обновить" else "Установить",
                                            color = Color(0xFF06150A),
                                            maxLines = 1
                                        )
                                    }
                                    if (installed != null && installed.source != "bundled-chaquopy") {
                                        OutlinedButton(
                                            enabled = !operationState.busy,
                                            onClick = { onUninstall(installed.name) }
                                        ) {
                                            Text("Удалить", color = KotoPalette.StopRed, maxLines = 1)
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }

            // requirements.txt management
            item {
                Surface(
                    shape = RoundedCornerShape(12.dp),
                    color = MaterialTheme.colorScheme.surface,
                    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Column(
                        modifier = Modifier.padding(14.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Text("requirements.txt", fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                        OutlinedTextField(
                            value = reqDraft,
                            onValueChange = { reqDraft = it },
                            minLines = 3,
                            maxLines = 6,
                            placeholder = { Text("colorama==0.4.6\ntabulate") },
                            textStyle = androidx.compose.ui.text.TextStyle(
                                fontFamily = FontFamily.Monospace,
                                fontSize = 12.sp
                            ),
                            modifier = Modifier.fillMaxWidth()
                        )
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            OutlinedButton(
                                onClick = { onSaveRequirements(reqDraft) },
                                modifier = Modifier.weight(1f)
                            ) {
                                Icon(Icons.Default.Save, contentDescription = null, modifier = Modifier.size(16.dp))
                                Spacer(Modifier.width(6.dp))
                                Text("Сохранить", maxLines = 1, overflow = TextOverflow.Ellipsis)
                            }
                            Button(
                                enabled = !operationState.busy,
                                onClick = {
                                    onSaveRequirements(reqDraft)
                                    onInstallRequirements()
                                },
                                colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primary),
                                modifier = Modifier.weight(1f)
                            ) {
                                Text("Установить всё", maxLines = 1, overflow = TextOverflow.Ellipsis)
                            }
                        }
                    }
                }
            }

            // Installed packages header
            item {
                Row(
                    modifier = Modifier.fillMaxWidth().padding(top = 4.dp),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(
                        text = "Установленные пакеты",
                        fontSize = 13.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                    Text(
                        text = "${installedPackages.size}",
                        fontSize = 12.sp,
                        fontFamily = FontFamily.Monospace,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            }

            if (installedPackages.isEmpty()) {
                item {
                    Text(
                        text = "В проекте пока нет установленных runtime-пакетов. Встроенные requests, rich и sympy доступны автоматически.",
                        fontSize = 12.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
            } else {
                items(installedPackages, key = { "${it.name}:${it.version}" }) { rec ->
                    Surface(
                        shape = RoundedCornerShape(10.dp),
                        color = MaterialTheme.colorScheme.surface,
                        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Row(
                            modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 10.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                                Text(
                                    text = "${rec.name}==${rec.version}",
                                    fontSize = 13.sp,
                                    fontFamily = FontFamily.Monospace,
                                    fontWeight = FontWeight.Medium,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis
                                )
                                Text(
                                    text = "${rec.source} · ${rec.files.size} файл.",
                                    fontSize = 11.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                            if (rec.source != "bundled-chaquopy") {
                                IconButton(
                                    enabled = !operationState.busy,
                                    onClick = { onUninstall(rec.name) }
                                ) {
                                    Icon(
                                        imageVector = Icons.Default.Delete,
                                        contentDescription = "Удалить ${rec.name}",
                                        tint = KotoPalette.StopRed,
                                        modifier = Modifier.size(18.dp)
                                    )
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
