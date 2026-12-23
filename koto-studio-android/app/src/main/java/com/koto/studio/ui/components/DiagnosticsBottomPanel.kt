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
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.DiagnosticItem
import com.koto.studio.domain.model.DiagnosticSeverity

@Composable
fun DiagnosticsBottomPanel(
    diagnostics: List<DiagnosticItem>,
    activeFileInfo: String,
    onDiagnosticClick: (DiagnosticItem) -> Unit,
    modifier: Modifier = Modifier
) {
    Column(modifier = modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp)) {
        Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            Text(
                text = "Диагностика: ${diagnostics.size}",
                fontSize = 12.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
            Text(
                text = activeFileInfo,
                fontFamily = FontFamily.Monospace,
                fontSize = 11.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant
            )
        }
        if (diagnostics.isNotEmpty()) {
            LazyColumn(modifier = Modifier.fillMaxWidth().heightIn(max = 120.dp)) {
                items(diagnostics, key = { it.id }) { item ->
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { onDiagnosticClick(item) }
                            .padding(vertical = 4.dp),
                        horizontalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        val color = when (item.severity) {
                            DiagnosticSeverity.ERROR -> MaterialTheme.colorScheme.error
                            DiagnosticSeverity.WARNING -> com.koto.studio.ui.theme.KotoPalette.WarningAmber
                            DiagnosticSeverity.INFO -> MaterialTheme.colorScheme.onSurfaceVariant
                        }
                        Text(text = item.severity.name, color = color, fontSize = 11.sp, fontFamily = FontFamily.Monospace)
                        Text(text = "${item.fileName}:${item.line}", fontSize = 11.sp, fontFamily = FontFamily.Monospace)
                        Text(text = item.message, fontSize = 12.sp, maxLines = 1)
                    }
                }
            }
        }
    }
}
