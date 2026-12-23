package com.koto.studio.ui.components

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ExpandLess
import androidx.compose.material.icons.filled.ExpandMore
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Switch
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
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.ui.glass.GlassButton
import com.koto.studio.ui.glass.GlassDialog

@Composable
fun CreateProjectDialog(
    onCreate: (name: String, template: ProjectTemplateType, initGit: Boolean) -> Unit,
    onDismiss: () -> Unit
) {
    var name by remember { mutableStateOf("") }
    var selected by remember { mutableStateOf(ProjectTemplateType.EMPTY) }
    var initGit by remember { mutableStateOf(false) }
    var showTemplates by remember { mutableStateOf(false) }

    GlassDialog(
        title = "Создать проект",
        subtitle = "По умолчанию создаётся пустой полиглотный проект без шаблонного кода.",
        onDismiss = onDismiss,
        content = {
            OutlinedTextField(
                value = name,
                onValueChange = { name = it },
                singleLine = true,
                label = { Text("Название проекта") },
                placeholder = { Text("Например: my-app") },
                modifier = Modifier.fillMaxWidth()
            )
            Text(
                text = "Расположение: внутреннее хранилище Koto Studio",
                fontSize = 11.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable { initGit = !initGit }
                    .padding(vertical = 2.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Column(modifier = Modifier.weight(1f)) {
                    Text("Инициализировать Git", fontSize = 14.sp, fontWeight = FontWeight.Medium)
                    Text(
                        "Создаст .git и .gitignore для локальной истории",
                        fontSize = 11.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
                Switch(checked = initGit, onCheckedChange = { initGit = it })
            }
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable { showTemplates = !showTemplates }
                    .padding(vertical = 4.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = "Шаблон (опционально): ${selected.title}",
                    fontSize = 13.sp,
                    color = MaterialTheme.colorScheme.primary,
                    fontWeight = FontWeight.Medium
                )
                Icon(
                    if (showTemplates) Icons.Default.ExpandLess else Icons.Default.ExpandMore,
                    contentDescription = null,
                    tint = MaterialTheme.colorScheme.primary
                )
            }
            AnimatedVisibility(visible = showTemplates) {
                LazyColumn(modifier = Modifier.heightIn(max = 220.dp)) {
                    items(ProjectTemplateType.entries) { template ->
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable { selected = template }
                                .padding(vertical = 5.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            RadioButton(selected = selected == template, onClick = { selected = template })
                            LanguageBadge(spec = badgeForProjectLabel(template.primaryLanguage), size = 20.dp)
                            Column(modifier = Modifier.weight(1f)) {
                                Text(template.title, style = MaterialTheme.typography.titleMedium, fontSize = 14.sp)
                                Text(
                                    template.description,
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                        }
                    }
                }
            }
        },
        actions = {
            TextButton(onClick = onDismiss) { Text("Отмена") }
            GlassButton(
                enabled = name.isNotBlank(),
                accent = true,
                onClick = { onCreate(name.trim(), selected, initGit) }
            ) {
                Text("Создать", maxLines = 1)
            }
        }
    )
}
