package com.koto.studio.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

fun parseKeyboardSymbols(raw: String): List<String> =
    raw.split(",")
        .map { it.trim() }
        .filter { it.isNotEmpty() }
        .distinct()
        .ifEmpty { listOf("Tab", "Undo", "Redo", "←", "→", "⌫", "(", ")", "{", "}", "[", "]", ":", "\"", "'", "_", "#") }

/**
 * Optional single-row developer symbol bar (OFF by default in settings).
 * Appears only when explicitly enabled by the user.
 */
@Composable
fun DeveloperKeyboardBar(
    symbolsOrderRaw: String,
    tabSize: Int,
    onInsert: (String) -> Unit,
    onBackspace: () -> Unit = {},
    onMoveCursor: (Int) -> Unit,
    onUndo: () -> Unit,
    onRedo: () -> Unit,
    onToggleComment: () -> Unit,
    onIndentLine: () -> Unit = {},
    onOutdentLine: () -> Unit = {},
    onSave: () -> Unit = {},
    modifier: Modifier = Modifier
) {
    val symbols = parseKeyboardSymbols(symbolsOrderRaw)
    val tabSpaces = " ".repeat(tabSize.coerceIn(2, 8))

    Column(
        modifier = modifier
            .fillMaxWidth()
            .background(MaterialTheme.colorScheme.surface)
    ) {
        HorizontalDivider(thickness = 1.dp, color = MaterialTheme.colorScheme.outline)
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .height(38.dp)
                .horizontalScroll(rememberScrollState())
                .padding(horizontal = 4.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(3.dp)
        ) {
            symbols.forEach { token ->
                when (token) {
                    "Tab" -> KeyChip(label = "Tab", accent = true) { onInsert(tabSpaces) }
                    "Undo" -> KeyChip(label = "↶") { onUndo() }
                    "Redo" -> KeyChip(label = "↷") { onRedo() }
                    "←" -> KeyChip(label = "←") { onMoveCursor(-1) }
                    "→" -> KeyChip(label = "→") { onMoveCursor(1) }
                    "⌫" -> KeyChip(label = "⌫") { onBackspace() }
                    "#" -> KeyChip(label = "#") { onToggleComment() }
                    else -> KeyChip(label = token) { onInsert(token) }
                }
            }
        }
    }
}

@Composable
private fun KeyChip(label: String, accent: Boolean = false, onClick: () -> Unit) {
    TextButton(
        onClick = onClick,
        shape = RoundedCornerShape(6.dp),
        modifier = Modifier.height(32.dp),
        contentPadding = PaddingValues(horizontal = 9.dp, vertical = 0.dp),
        colors = ButtonDefaults.textButtonColors(
            containerColor = if (accent) MaterialTheme.colorScheme.primary.copy(alpha = 0.16f)
            else MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.65f),
            contentColor = if (accent) MaterialTheme.colorScheme.primary
            else MaterialTheme.colorScheme.onSurface
        )
    ) {
        Text(
            text = label,
            fontFamily = FontFamily.Monospace,
            fontWeight = if (accent) FontWeight.SemiBold else FontWeight.Medium,
            fontSize = 13.sp,
            maxLines = 1,
            softWrap = false
        )
    }
}
