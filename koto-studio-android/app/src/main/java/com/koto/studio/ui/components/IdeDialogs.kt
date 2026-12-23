package com.koto.studio.ui.components

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.ExposedDropdownMenuBox
import androidx.compose.material3.ExposedDropdownMenuDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.MenuAnchorType
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.ProjectRecord

data class IdeCommand(
    val id: String,
    val title: String,
    val subtitle: String,
    val action: () -> Unit
)

@Composable
fun CommandPaletteDialog(
    commands: List<IdeCommand>,
    onDismiss: () -> Unit
) {
    var query by remember { mutableStateOf("") }
    val filtered = remember(commands, query) {
        if (query.isBlank()) commands
        else commands.filter {
            it.title.contains(query, ignoreCase = true) || it.subtitle.contains(query, ignoreCase = true)
        }
    }
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Палитра команд") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedTextField(
                    value = query,
                    onValueChange = { query = it },
                    singleLine = true,
                    placeholder = { Text("Введите команду…") },
                    modifier = Modifier.fillMaxWidth()
                )
                LazyColumn(modifier = Modifier.heightIn(max = 280.dp)) {
                    items(filtered, key = { it.id }) { cmd ->
                        Column(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable {
                                    onDismiss()
                                    cmd.action()
                                }
                                .padding(vertical = 8.dp, horizontal = 4.dp)
                        ) {
                            Text(cmd.title, fontSize = 14.sp, fontWeight = FontWeight.Medium)
                            Text(
                                cmd.subtitle,
                                fontSize = 11.sp,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis
                            )
                        }
                    }
                }
            }
        },
        confirmButton = {
            TextButton(onClick = onDismiss) { Text("Закрыть") }
        }
    )
}

@Composable
fun LanguagePickerDialog(
    current: CodeLanguage,
    onSelect: (CodeLanguage) -> Unit,
    onDismiss: () -> Unit
) {
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Язык файла") },
        text = {
            LazyColumn(modifier = Modifier.heightIn(max = 320.dp)) {
                items(CodeLanguage.entries) { lang ->
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable {
                                onSelect(lang)
                                onDismiss()
                            }
                            .padding(vertical = 8.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        RadioButton(selected = lang == current, onClick = {
                            onSelect(lang)
                            onDismiss()
                        })
                        LanguageBadge(spec = badgeForLanguage(lang), size = 20.dp)
                        Text(lang.displayName, fontSize = 14.sp)
                    }
                }
            }
        },
        confirmButton = {
            TextButton(onClick = onDismiss) { Text("Отмена") }
        }
    )
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CreateQuickFileDialog(
    existingProjects: List<ProjectRecord>,
    onCreate: (fileName: String, language: CodeLanguage, targetProjectId: String?) -> Unit,
    onDismiss: () -> Unit
) {
    val quickLangs = listOf(
        CodeLanguage.PYTHON,
        CodeLanguage.HTML,
        CodeLanguage.JAVASCRIPT,
        CodeLanguage.TYPESCRIPT,
        CodeLanguage.KOTLIN,
        CodeLanguage.JAVA,
        CodeLanguage.CPP,
        CodeLanguage.JSON,
        CodeLanguage.CSS,
        CodeLanguage.MARKDOWN,
        CodeLanguage.BASH,
        CodeLanguage.PLAIN_TEXT
    )
    var selectedLang by remember { mutableStateOf(CodeLanguage.PYTHON) }
    var fileName by remember { mutableStateOf("script.py") }
    var selectedProjectId by remember { mutableStateOf<String?>(null) }
    var langExpanded by remember { mutableStateOf(false) }
    var projectExpanded by remember { mutableStateOf(false) }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Новый пустой файл") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text(
                    text = "Создаётся абсолютно пустой файл (0 байт) без шаблона и комментариев.",
                    fontSize = 11.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
                ExposedDropdownMenuBox(
                    expanded = langExpanded,
                    onExpandedChange = { langExpanded = it }
                ) {
                    OutlinedTextField(
                        value = selectedLang.displayName,
                        onValueChange = {},
                        readOnly = true,
                        label = { Text("Язык / расширение") },
                        trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(expanded = langExpanded) },
                        modifier = Modifier.fillMaxWidth().menuAnchor(MenuAnchorType.PrimaryNotEditable)
                    )
                    ExposedDropdownMenu(
                        expanded = langExpanded,
                        onDismissRequest = { langExpanded = false }
                    ) {
                        quickLangs.forEach { lang ->
                            DropdownMenuItem(
                                text = {
                                    Row(
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                                    ) {
                                        LanguageBadge(spec = badgeForLanguage(lang), size = 18.dp)
                                        Text(lang.displayName)
                                    }
                                },
                                onClick = {
                                    selectedLang = lang
                                    val baseName = fileName.substringBeforeLast(".").ifBlank { "script" }
                                    val ext = lang.extensions.firstOrNull() ?: "txt"
                                    fileName = "$baseName.$ext"
                                    langExpanded = false
                                }
                            )
                        }
                    }
                }

                OutlinedTextField(
                    value = fileName,
                    onValueChange = { fileName = it },
                    singleLine = true,
                    label = { Text("Название файла") },
                    modifier = Modifier.fillMaxWidth()
                )

                ExposedDropdownMenuBox(
                    expanded = projectExpanded,
                    onExpandedChange = { projectExpanded = it }
                ) {
                    val destLabel = existingProjects.firstOrNull { it.id == selectedProjectId }?.name
                        ?: "Мои файлы (отдельный файл)"
                    OutlinedTextField(
                        value = destLabel,
                        onValueChange = {},
                        readOnly = true,
                        label = { Text("Расположение") },
                        trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(expanded = projectExpanded) },
                        modifier = Modifier.fillMaxWidth().menuAnchor(MenuAnchorType.PrimaryNotEditable)
                    )
                    ExposedDropdownMenu(
                        expanded = projectExpanded,
                        onDismissRequest = { projectExpanded = false }
                    ) {
                        DropdownMenuItem(
                            text = { Text("Мои файлы (отдельный файл)") },
                            onClick = {
                                selectedProjectId = null
                                projectExpanded = false
                            }
                        )
                        existingProjects.forEach { project ->
                            DropdownMenuItem(
                                text = { Text(project.name, maxLines = 1, overflow = TextOverflow.Ellipsis) },
                                onClick = {
                                    selectedProjectId = project.id
                                    projectExpanded = false
                                }
                            )
                        }
                    }
                }
            }
        },
        confirmButton = {
            TextButton(
                enabled = fileName.isNotBlank(),
                onClick = { onCreate(fileName.trim(), selectedLang, selectedProjectId) }
            ) { Text("Создать и открыть") }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) { Text("Отмена") }
        }
    )
}
