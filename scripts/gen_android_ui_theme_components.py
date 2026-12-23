"""Redesigned Koto Studio Mobile IDE theme, language badges, toolbars, explorer, and dialogs."""

from typing import Dict


def get_ui_theme_and_component_files() -> Dict[str, str]:
    base = "app/src/main/java/com/koto/studio"
    return {
        f"{base}/ui/theme/KotoColors.kt": """package com.koto.studio.ui.theme

import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.ui.graphics.Color

object KotoPalette {
    // Koto Graphite (default)
    val GraphiteBg = Color(0xFF111318)
    val GraphitePanel = Color(0xFF191D24)
    val GraphiteElevated = Color(0xFF21262F)
    val GraphiteText = Color(0xFFE6EDF3)
    val GraphiteMuted = Color(0xFF8B949E)
    val GraphiteOutline = Color(0xFF2D333B)
    val CalmBlue = Color(0xFF79B8FF)

    // Koto AMOLED
    val AmoledBg = Color(0xFF000000)
    val AmoledPanel = Color(0xFF101114)
    val AmoledElevated = Color(0xFF181B20)
    val AmoledText = Color(0xFFF1F1F1)
    val AmoledOutline = Color(0xFF262A32)

    // Koto Silver (Light)
    val SilverBg = Color(0xFFF6F8FA)
    val SilverPanel = Color(0xFFFFFFFF)
    val SilverElevated = Color(0xFFEAEEF2)
    val SilverText = Color(0xFF1F2328)
    val SilverMuted = Color(0xFF57606A)
    val SilverAccent = Color(0xFF0969DA)
    val SilverOutline = Color(0xFFD0D7DE)

    // Nord
    val NordBg = Color(0xFF2E3440)
    val NordPanel = Color(0xFF3B4252)
    val NordElevated = Color(0xFF434C5E)
    val NordText = Color(0xFFECEFF4)
    val NordMuted = Color(0xFFA3B1C6)
    val NordAccent = Color(0xFF88C0D0)
    val NordOutline = Color(0xFF4C566A)

    // Semantic (no purple primary accents)
    val RunGreen = Color(0xFF3FB950)
    val StopRed = Color(0xFFF85149)
    val WarningAmber = Color(0xFFD29922)
    val SuccessGreen = RunGreen
    val ErrorRed = StopRed
}

val KotoDarkColors = darkColorScheme(
    primary = KotoPalette.CalmBlue,
    onPrimary = Color(0xFF0B1220),
    secondary = KotoPalette.GraphiteMuted,
    onSecondary = KotoPalette.GraphiteBg,
    background = KotoPalette.GraphiteBg,
    onBackground = KotoPalette.GraphiteText,
    surface = KotoPalette.GraphitePanel,
    onSurface = KotoPalette.GraphiteText,
    surfaceVariant = KotoPalette.GraphiteElevated,
    onSurfaceVariant = KotoPalette.GraphiteMuted,
    outline = KotoPalette.GraphiteOutline,
    error = KotoPalette.StopRed
)

val KotoAmoledColors = darkColorScheme(
    primary = KotoPalette.CalmBlue,
    onPrimary = Color(0xFF000000),
    secondary = KotoPalette.GraphiteMuted,
    onSecondary = Color(0xFF000000),
    background = KotoPalette.AmoledBg,
    onBackground = KotoPalette.AmoledText,
    surface = KotoPalette.AmoledPanel,
    onSurface = KotoPalette.AmoledText,
    surfaceVariant = KotoPalette.AmoledElevated,
    onSurfaceVariant = KotoPalette.GraphiteMuted,
    outline = KotoPalette.AmoledOutline,
    error = KotoPalette.StopRed
)

val KotoLightColors = lightColorScheme(
    primary = KotoPalette.SilverAccent,
    onPrimary = Color.White,
    secondary = KotoPalette.SilverMuted,
    onSecondary = Color.White,
    background = KotoPalette.SilverBg,
    onBackground = KotoPalette.SilverText,
    surface = KotoPalette.SilverPanel,
    onSurface = KotoPalette.SilverText,
    surfaceVariant = KotoPalette.SilverElevated,
    onSurfaceVariant = KotoPalette.SilverMuted,
    outline = KotoPalette.SilverOutline,
    error = Color(0xFFCF222E)
)

val KotoNordColors = darkColorScheme(
    primary = KotoPalette.NordAccent,
    onPrimary = Color(0xFF1E242E),
    secondary = KotoPalette.NordMuted,
    onSecondary = KotoPalette.NordBg,
    background = KotoPalette.NordBg,
    onBackground = KotoPalette.NordText,
    surface = KotoPalette.NordPanel,
    onSurface = KotoPalette.NordText,
    surfaceVariant = KotoPalette.NordElevated,
    onSurfaceVariant = KotoPalette.NordMuted,
    outline = KotoPalette.NordOutline,
    error = Color(0xFFBF616A)
)
""",
        f"{base}/ui/theme/KotoTypography.kt": """package com.koto.studio.ui.theme

import androidx.compose.material3.Typography
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp

val KotoTypography = Typography(
    headlineMedium = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.SemiBold,
        fontSize = 22.sp,
        lineHeight = 28.sp,
        letterSpacing = (-0.3).sp
    ),
    titleLarge = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.SemiBold,
        fontSize = 17.sp,
        lineHeight = 22.sp
    ),
    titleMedium = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.Medium,
        fontSize = 15.sp,
        lineHeight = 20.sp
    ),
    bodyMedium = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.Normal,
        fontSize = 14.sp,
        lineHeight = 19.sp
    ),
    labelMedium = TextStyle(
        fontFamily = FontFamily.Monospace,
        fontWeight = FontWeight.Medium,
        fontSize = 12.sp,
        lineHeight = 16.sp
    ),
    bodySmall = TextStyle(
        fontFamily = FontFamily.SansSerif,
        fontWeight = FontWeight.Normal,
        fontSize = 12.sp,
        lineHeight = 16.sp
    )
)
""",
        f"{base}/ui/theme/KotoTheme.kt": """package com.koto.studio.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Density
import com.koto.studio.domain.model.AccentColorOption
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.UiDensityOption

@Composable
fun KotoStudioTheme(
    themeMode: AppThemeMode = AppThemeMode.DARK,
    accentColor: AccentColorOption = AccentColorOption.BLUE,
    uiDensity: UiDensityOption = UiDensityOption.STANDARD,
    content: @Composable () -> Unit
) {
    val isLight = themeMode == AppThemeMode.LIGHT
    val parsedAccent = Color(
        android.graphics.Color.parseColor(if (isLight) accentColor.lightHex else accentColor.hex)
    )
    val baseColors = when (themeMode) {
        AppThemeMode.DARK, AppThemeMode.SYSTEM -> KotoDarkColors
        AppThemeMode.AMOLED -> KotoAmoledColors
        AppThemeMode.LIGHT -> KotoLightColors
        AppThemeMode.NORD -> KotoNordColors
    }
    val colors = baseColors.copy(primary = parsedAccent)
    val currentDensity = LocalDensity.current
    val scaledDensity = Density(
        density = currentDensity.density * uiDensity.scale,
        fontScale = currentDensity.fontScale * uiDensity.scale
    )
    CompositionLocalProvider(LocalDensity provides scaledDensity) {
        MaterialTheme(
            colorScheme = colors,
            typography = KotoTypography,
            content = content
        )
    }
}
""",
        f"{base}/ui/components/LanguageIcons.kt": """package com.koto.studio.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.editor.LanguageDetector

data class LanguageBadgeSpec(val code: String, val bg: Color, val fg: Color)

fun badgeForLanguage(language: CodeLanguage): LanguageBadgeSpec = when (language) {
    CodeLanguage.PYTHON -> LanguageBadgeSpec("PY", Color(0xFF1F4E79), Color(0xFFF2C94C))
    CodeLanguage.KOTLIN, CodeLanguage.GRADLE -> LanguageBadgeSpec("KT", Color(0xFF2B4C7E), Color(0xFF9EC5F8))
    CodeLanguage.JAVA -> LanguageBadgeSpec("JV", Color(0xFF5C3A21), Color(0xFFF2A65A))
    CodeLanguage.JAVASCRIPT -> LanguageBadgeSpec("JS", Color(0xFF5C4D14), Color(0xFFF5D76E))
    CodeLanguage.TYPESCRIPT -> LanguageBadgeSpec("TS", Color(0xFF1D4D7B), Color(0xFF8CC4FF))
    CodeLanguage.HTML -> LanguageBadgeSpec("HT", Color(0xFF6B2D24), Color(0xFFF29A83))
    CodeLanguage.CSS -> LanguageBadgeSpec("CS", Color(0xFF1D4A6B), Color(0xFF79C0FF))
    CodeLanguage.C -> LanguageBadgeSpec("C", Color(0xFF2A3B4C), Color(0xFFB6CCE0))
    CodeLanguage.CPP -> LanguageBadgeSpec("C+", Color(0xFF223C59), Color(0xFF8AB4F8))
    CodeLanguage.RUST -> LanguageBadgeSpec("RS", Color(0xFF4F3428), Color(0xFFE6A47E))
    CodeLanguage.GO -> LanguageBadgeSpec("GO", Color(0xFF1B4F5C), Color(0xFF7FD4E6))
    CodeLanguage.PHP -> LanguageBadgeSpec("PH", Color(0xFF2E3C54), Color(0xFFAAB8D0))
    CodeLanguage.SQL -> LanguageBadgeSpec("SQ", Color(0xFF1F4A44), Color(0xFF7CD4C4))
    CodeLanguage.JSON -> LanguageBadgeSpec("{}", Color(0xFF3A404B), Color(0xFFE5C07B))
    CodeLanguage.XML -> LanguageBadgeSpec("<>", Color(0xFF3F3D4B), Color(0xFFD0A97E))
    CodeLanguage.YAML -> LanguageBadgeSpec("YM", Color(0xFF47373B), Color(0xFFE5989B))
    CodeLanguage.MARKDOWN -> LanguageBadgeSpec("MD", Color(0xFF2D333B), Color(0xFFC9D1D9))
    CodeLanguage.BASH -> LanguageBadgeSpec("SH", Color(0xFF21422C), Color(0xFF7EE787))
    CodeLanguage.PLAIN_TEXT -> LanguageBadgeSpec("TX", Color(0xFF2D333B), Color(0xFF9AA4B2))
}

fun badgeForFileName(fileName: String): LanguageBadgeSpec =
    badgeForLanguage(LanguageDetector.detectFromFileName(fileName))

fun badgeForProjectLabel(label: String): LanguageBadgeSpec {
    val norm = label.lowercase()
    val lang = when {
        "python" in norm -> CodeLanguage.PYTHON
        "kotlin" in norm || "android" in norm -> CodeLanguage.KOTLIN
        "java" in norm && "script" !in norm -> CodeLanguage.JAVA
        "typescript" in norm -> CodeLanguage.TYPESCRIPT
        "javascript" in norm || "node" in norm -> CodeLanguage.JAVASCRIPT
        "html" in norm || "web" in norm -> CodeLanguage.HTML
        "css" in norm -> CodeLanguage.CSS
        "c++" in norm || "cpp" in norm -> CodeLanguage.CPP
        "rust" in norm -> CodeLanguage.RUST
        "go" in norm -> CodeLanguage.GO
        "json" in norm -> CodeLanguage.JSON
        else -> CodeLanguage.PLAIN_TEXT
    }
    return badgeForLanguage(lang)
}

@Composable
fun LanguageBadge(
    spec: LanguageBadgeSpec,
    size: Dp = 20.dp,
    modifier: Modifier = Modifier
) {
    Box(
        modifier = modifier
            .size(size)
            .clip(RoundedCornerShape(4.dp))
            .background(spec.bg),
        contentAlignment = Alignment.Center
    ) {
        Text(
            text = spec.code,
            color = spec.fg,
            fontFamily = FontFamily.Monospace,
            fontWeight = FontWeight.Bold,
            fontSize = (size.value * 0.42f).sp,
            maxLines = 1,
            softWrap = false
        )
    }
}
""",
        f"{base}/ui/components/LiquidGlassSurface.kt": """package com.koto.studio.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.unit.dp

/**
 * Subtle translucent chrome surface strictly for toolbars, menus, and floating bars.
 * Never placed on top of the code editor viewport.
 */
@Composable
fun LiquidGlassSurface(
    modifier: Modifier = Modifier,
    shape: Shape = RoundedCornerShape(10.dp),
    content: @Composable () -> Unit
) {
    val surface = MaterialTheme.colorScheme.surface
    val outline = MaterialTheme.colorScheme.outline
    androidx.compose.foundation.layout.Box(
        modifier = modifier
            .clip(shape)
            .background(
                Brush.verticalGradient(
                    colors = listOf(surface.copy(alpha = 0.94f), surface.copy(alpha = 0.88f))
                )
            )
            .border(1.dp, outline, shape)
    ) {
        content()
    }
}
""",
        f"{base}/ui/components/DeveloperKeyboardBar.kt": """package com.koto.studio.ui.components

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
        .ifEmpty { listOf("Tab", "Undo", "Redo", "←", "→", "⌫", "(", ")", "{", "}", "[", "]", ":", "\\\"", "'", "_", "#") }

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
""",
        f"{base}/ui/components/EditorTabsBar.kt": """package com.koto.studio.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Close
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.EditorTab

@Composable
fun EditorTabsBar(
    tabs: List<EditorTab>,
    activeTabId: String?,
    onSelect: (String) -> Unit,
    onClose: (String) -> Unit,
    modifier: Modifier = Modifier
) {
    Column(
        modifier = modifier
            .fillMaxWidth()
            .background(MaterialTheme.colorScheme.surface)
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .height(38.dp)
                .horizontalScroll(rememberScrollState()),
            verticalAlignment = Alignment.CenterVertically
        ) {
            tabs.forEach { tab ->
                val selected = tab.id == activeTabId
                Column(
                    modifier = Modifier
                        .height(38.dp)
                        .background(
                            if (selected) MaterialTheme.colorScheme.background
                            else MaterialTheme.colorScheme.surface
                        )
                        .clickable { onSelect(tab.id) }
                ) {
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(2.dp)
                            .background(
                                if (selected) MaterialTheme.colorScheme.primary
                                else androidx.compose.ui.graphics.Color.Transparent
                            )
                    )
                    Row(
                        modifier = Modifier
                            .weight(1f)
                            .padding(start = 10.dp, end = 2.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(6.dp)
                    ) {
                        LanguageBadge(spec = badgeForLanguage(tab.language), size = 16.dp)
                        Text(
                            text = tab.fileName,
                            fontFamily = FontFamily.Monospace,
                            fontSize = 12.sp,
                            fontWeight = if (selected) FontWeight.SemiBold else FontWeight.Normal,
                            maxLines = 1,
                            softWrap = false,
                            overflow = TextOverflow.Ellipsis,
                            color = if (selected) MaterialTheme.colorScheme.onBackground
                            else MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        if (tab.isDirty) {
                            Box(
                                modifier = Modifier
                                    .size(7.dp)
                                    .clip(CircleShape)
                                    .background(MaterialTheme.colorScheme.primary)
                            )
                        }
                        IconButton(
                            onClick = { onClose(tab.id) },
                            modifier = Modifier.size(26.dp)
                        ) {
                            Icon(
                                imageVector = Icons.Default.Close,
                                contentDescription = "Закрыть ${tab.fileName}",
                                modifier = Modifier.size(13.dp),
                                tint = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                        }
                    }
                }
                Box(
                    modifier = Modifier
                        .width(1.dp)
                        .height(38.dp)
                        .background(MaterialTheme.colorScheme.outline.copy(alpha = 0.6f))
                )
            }
            Spacer(Modifier.width(8.dp))
        }
        HorizontalDivider(thickness = 1.dp, color = MaterialTheme.colorScheme.outline)
    }
}
""",
        f"{base}/ui/components/FindReplaceBar.kt": """package com.koto.studio.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Close
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable
fun FindReplaceBar(
    query: String,
    replacement: String,
    matchCount: Int,
    onQueryChange: (String) -> Unit,
    onReplacementChange: (String) -> Unit,
    onReplaceAll: () -> Unit,
    onDismiss: () -> Unit,
    modifier: Modifier = Modifier
) {
    Column(
        modifier = modifier
            .fillMaxWidth()
            .background(MaterialTheme.colorScheme.surface)
    ) {
        Column(
            modifier = Modifier.padding(horizontal = 10.dp, vertical = 6.dp),
            verticalArrangement = Arrangement.spacedBy(6.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(6.dp)
            ) {
                OutlinedTextField(
                    value = query,
                    onValueChange = onQueryChange,
                    singleLine = true,
                    placeholder = { Text("Найти в файле…", fontSize = 13.sp) },
                    supportingText = null,
                    modifier = Modifier.weight(1f)
                )
                Text(
                    text = "$matchCount",
                    fontSize = 12.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
                IconButton(onClick = onDismiss) {
                    Icon(Icons.Default.Close, contentDescription = "Закрыть поиск")
                }
            }
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(6.dp)
            ) {
                OutlinedTextField(
                    value = replacement,
                    onValueChange = onReplacementChange,
                    singleLine = true,
                    placeholder = { Text("Заменить на…", fontSize = 13.sp) },
                    modifier = Modifier.weight(1f)
                )
                TextButton(
                    enabled = query.isNotEmpty(),
                    onClick = onReplaceAll
                ) {
                    Text("Заменить", maxLines = 1, softWrap = false)
                }
            }
        }
        HorizontalDivider(thickness = 1.dp, color = MaterialTheme.colorScheme.outline)
    }
}
""",
        f"{base}/ui/components/DiagnosticsBottomPanel.kt": """package com.koto.studio.ui.components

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
import com.koto.studio.ui.theme.KotoPalette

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
                            DiagnosticSeverity.ERROR -> KotoPalette.StopRed
                            DiagnosticSeverity.WARNING -> KotoPalette.WarningAmber
                            DiagnosticSeverity.INFO -> KotoPalette.CalmBlue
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
""",
        f"{base}/ui/components/FileTreePanel.kt": """package com.koto.studio.ui.components

import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.background
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Sort
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.CreateNewFolder
import androidx.compose.material.icons.filled.Folder
import androidx.compose.material.icons.filled.FolderOpen
import androidx.compose.material.icons.filled.KeyboardArrowDown
import androidx.compose.material.icons.filled.KeyboardArrowRight
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.FileSortMode
import com.koto.studio.filesystem.StandaloneFilesManager

private data class FlatTreeRow(val node: FileNode, val depth: Int, val expanded: Boolean)

@OptIn(ExperimentalFoundationApi::class)
@Composable
fun FileTreePanel(
    title: String,
    nodes: List<FileNode>,
    activeRelativePath: String? = null,
    dirtyRelativePaths: Set<String> = emptySet(),
    onFileClick: (FileNode) -> Unit,
    onCreateFile: (String) -> Unit,
    onCreateFolder: (String) -> Unit = {},
    onRefreshTree: () -> Unit = {},
    onRenameNode: (FileNode, String) -> Unit = { _, _ -> },
    onCopyNode: (FileNode, String) -> Unit = { _, _ -> },
    onMoveNode: (FileNode, String) -> Unit = { _, _ -> },
    onDuplicateNode: (FileNode) -> Unit = {},
    onShareNode: (FileNode) -> Unit = {},
    onDeleteNode: (FileNode) -> Unit = {},
    modifier: Modifier = Modifier
) {
    var expandedPaths by remember { mutableStateOf(setOf<String>()) }
    var searchQuery by remember { mutableStateOf("") }
    var sortMode by remember { mutableStateOf(FileSortMode.NAME_ASC) }
    var sortMenuOpen by remember { mutableStateOf(false) }
    var showCreateFileDialog by remember { mutableStateOf(false) }
    var showCreateFolderDialog by remember { mutableStateOf(false) }
    var targetParentPath by remember { mutableStateOf("") }
    var renameTarget by remember { mutableStateOf<FileNode?>(null) }
    var copyTarget by remember { mutableStateOf<FileNode?>(null) }
    var moveTarget by remember { mutableStateOf<FileNode?>(null) }
    var deleteTarget by remember { mutableStateOf<FileNode?>(null) }

    val flatRows = remember(nodes, expandedPaths, searchQuery, sortMode) {
        val q = searchQuery.trim().lowercase()
        val cmp = when (sortMode) {
            FileSortMode.NAME_ASC -> compareBy<FileNode> { !it.isDirectory }.thenBy { it.name.lowercase() }
            FileSortMode.NAME_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.name.lowercase() }
            FileSortMode.MODIFIED_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.lastModifiedMillis }
            FileSortMode.SIZE_DESC -> compareBy<FileNode> { !it.isDirectory }.thenByDescending { it.sizeBytes }
        }
        buildList {
            fun walk(items: List<FileNode>, depth: Int) {
                items.sortedWith(cmp).forEach { item ->
                    if (q.isNotEmpty()) {
                        if (item.name.lowercase().contains(q)) {
                            add(FlatTreeRow(item, 0, false))
                        }
                        if (item.isDirectory) walk(item.children, 0)
                    } else {
                        val isExp = item.relativePath in expandedPaths || depth == 0
                        add(FlatTreeRow(item, depth, isExp))
                        if (item.isDirectory && isExp) {
                            walk(item.children, depth + 1)
                        }
                    }
                }
            }
            walk(nodes, 0)
        }
    }

    Column(
        modifier = modifier
            .background(MaterialTheme.colorScheme.surface)
            .padding(horizontal = 8.dp, vertical = 6.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth().padding(horizontal = 4.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = "ФАЙЛЫ ПРОЕКТА",
                    fontSize = 10.sp,
                    letterSpacing = 0.8.sp,
                    fontWeight = FontWeight.SemiBold,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1
                )
                Text(
                    text = title,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis
                )
            }
            IconButton(
                onClick = {
                    targetParentPath = ""
                    showCreateFileDialog = true
                },
                modifier = Modifier.size(34.dp)
            ) {
                Icon(Icons.Default.Add, contentDescription = "Новый пустой файл", modifier = Modifier.size(19.dp))
            }
            IconButton(
                onClick = {
                    targetParentPath = ""
                    showCreateFolderDialog = true
                },
                modifier = Modifier.size(34.dp)
            ) {
                Icon(Icons.Default.CreateNewFolder, contentDescription = "Новая папка", modifier = Modifier.size(18.dp))
            }
            Box {
                IconButton(onClick = { sortMenuOpen = true }, modifier = Modifier.size(34.dp)) {
                    Icon(Icons.AutoMirrored.Filled.Sort, contentDescription = "Сортировка", modifier = Modifier.size(18.dp))
                }
                DropdownMenu(expanded = sortMenuOpen, onDismissRequest = { sortMenuOpen = false }) {
                    DropdownMenuItem(text = { Text("Имя (A–Z)") }, onClick = { sortMode = FileSortMode.NAME_ASC; sortMenuOpen = false })
                    DropdownMenuItem(text = { Text("Имя (Z–A)") }, onClick = { sortMode = FileSortMode.NAME_DESC; sortMenuOpen = false })
                    DropdownMenuItem(text = { Text("Сначала новые") }, onClick = { sortMode = FileSortMode.MODIFIED_DESC; sortMenuOpen = false })
                    DropdownMenuItem(text = { Text("По размеру") }, onClick = { sortMode = FileSortMode.SIZE_DESC; sortMenuOpen = false })
                }
            }
            IconButton(onClick = onRefreshTree, modifier = Modifier.size(34.dp)) {
                Icon(Icons.Default.Refresh, contentDescription = "Обновить дерево", modifier = Modifier.size(17.dp))
            }
        }

        Spacer(Modifier.height(6.dp))
        OutlinedTextField(
            value = searchQuery,
            onValueChange = { searchQuery = it },
            singleLine = true,
            placeholder = { Text("Поиск файла…", fontSize = 12.sp) },
            modifier = Modifier.fillMaxWidth().padding(horizontal = 2.dp)
        )
        Spacer(Modifier.height(6.dp))
        HorizontalDivider(thickness = 1.dp, color = MaterialTheme.colorScheme.outline)
        Spacer(Modifier.height(4.dp))

        if (flatRows.isEmpty()) {
            Text(
                text = if (searchQuery.isNotBlank()) "Ничего не найдено." else "Папка проекта пуста. Создайте первый пустой файл.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(10.dp)
            )
        } else {
            LazyColumn(modifier = Modifier.fillMaxWidth().weight(1f)) {
                items(flatRows, key = { it.node.id }) { row ->
                    val node = row.node
                    var menuOpen by remember { mutableStateOf(false) }
                    val isActive = node.relativePath == activeRelativePath
                    val isDirty = node.relativePath in dirtyRelativePaths

                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clip(RoundedCornerShape(6.dp))
                            .background(
                                if (isActive) MaterialTheme.colorScheme.primary.copy(alpha = 0.14f)
                                else Color.Transparent
                            )
                            .combinedClickable(
                                onClick = {
                                    if (node.isDirectory) {
                                        expandedPaths = if (node.relativePath in expandedPaths) {
                                            expandedPaths - node.relativePath
                                        } else {
                                            expandedPaths + node.relativePath
                                        }
                                    } else {
                                        onFileClick(node)
                                    }
                                },
                                onLongClick = { menuOpen = true }
                            )
                            .padding(vertical = 8.dp, horizontal = 6.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Spacer(Modifier.width((row.depth * 14).dp))
                        if (node.isDirectory) {
                            Icon(
                                imageVector = if (row.expanded) Icons.Default.KeyboardArrowDown else Icons.Default.KeyboardArrowRight,
                                contentDescription = null,
                                modifier = Modifier.size(16.dp),
                                tint = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            Icon(
                                imageVector = if (row.expanded) Icons.Default.FolderOpen else Icons.Default.Folder,
                                contentDescription = null,
                                modifier = Modifier.size(17.dp),
                                tint = MaterialTheme.colorScheme.primary.copy(alpha = 0.85f)
                            )
                        } else {
                            Spacer(Modifier.width(4.dp))
                            LanguageBadge(spec = badgeForFileName(node.name), size = 18.dp)
                        }
                        Spacer(Modifier.width(8.dp))
                        Column(modifier = Modifier.weight(1f)) {
                            Text(
                                text = node.name,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                                fontSize = 13.sp,
                                fontWeight = if (isActive) FontWeight.SemiBold else FontWeight.Normal,
                                color = if (isActive) MaterialTheme.colorScheme.primary
                                else MaterialTheme.colorScheme.onSurface
                            )
                            if (!node.isDirectory) {
                                Text(
                                    text = StandaloneFilesManager.formatSize(node.sizeBytes),
                                    fontSize = 10.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                    maxLines = 1
                                )
                            }
                        }
                        if (isDirty) {
                            Box(
                                modifier = Modifier
                                    .padding(horizontal = 4.dp)
                                    .size(7.dp)
                                    .clip(CircleShape)
                                    .background(MaterialTheme.colorScheme.primary)
                            )
                        }
                        Box {
                            IconButton(
                                onClick = { menuOpen = true },
                                modifier = Modifier.size(30.dp)
                            ) {
                                Icon(
                                    Icons.Default.MoreVert,
                                    contentDescription = "Действия с ${node.name}",
                                    modifier = Modifier.size(16.dp)
                                )
                            }
                            DropdownMenu(expanded = menuOpen, onDismissRequest = { menuOpen = false }) {
                                if (!node.isDirectory) {
                                    DropdownMenuItem(
                                        text = { Text("Открыть") },
                                        onClick = { menuOpen = false; onFileClick(node) }
                                    )
                                } else {
                                    DropdownMenuItem(
                                        text = { Text("Создать пустой файл") },
                                        onClick = {
                                            menuOpen = false
                                            targetParentPath = node.relativePath
                                            showCreateFileDialog = true
                                        }
                                    )
                                    DropdownMenuItem(
                                        text = { Text("Создать папку") },
                                        onClick = {
                                            menuOpen = false
                                            targetParentPath = node.relativePath
                                            showCreateFolderDialog = true
                                        }
                                    )
                                }
                                DropdownMenuItem(
                                    text = { Text("Переименовать") },
                                    onClick = { menuOpen = false; renameTarget = node }
                                )
                                DropdownMenuItem(
                                    text = { Text("Копировать") },
                                    onClick = { menuOpen = false; copyTarget = node }
                                )
                                DropdownMenuItem(
                                    text = { Text("Переместить") },
                                    onClick = { menuOpen = false; moveTarget = node }
                                )
                                DropdownMenuItem(
                                    text = { Text("Дублировать") },
                                    onClick = { menuOpen = false; onDuplicateNode(node) }
                                )
                                if (!node.isDirectory) {
                                    DropdownMenuItem(
                                        text = { Text("Поделиться") },
                                        onClick = { menuOpen = false; onShareNode(node) }
                                    )
                                }
                                DropdownMenuItem(
                                    text = { Text("Удалить в корзину", color = MaterialTheme.colorScheme.error) },
                                    onClick = { menuOpen = false; deleteTarget = node }
                                )
                            }
                        }
                    }
                }
            }
        }
    }

    if (showCreateFileDialog) {
        TextInputDialog(
            title = "Новый пустой файл",
            label = "Имя и расширение (0 байт, без кода)",
            initial = if (targetParentPath.isEmpty()) "script.py" else "$targetParentPath/script.py",
            confirmLabel = "Создать",
            onConfirm = { value ->
                showCreateFileDialog = false
                if (value.isNotBlank()) onCreateFile(value.trim())
            },
            onDismiss = { showCreateFileDialog = false }
        )
    }
    if (showCreateFolderDialog) {
        TextInputDialog(
            title = "Новая папка",
            label = "Путь папки (напр. src/utils)",
            initial = if (targetParentPath.isEmpty()) "utils" else "$targetParentPath/utils",
            confirmLabel = "Создать",
            onConfirm = { value ->
                showCreateFolderDialog = false
                if (value.isNotBlank()) onCreateFolder(value.trim())
            },
            onDismiss = { showCreateFolderDialog = false }
        )
    }
    renameTarget?.let { node ->
        TextInputDialog(
            title = "Переименовать",
            label = "Новое имя",
            initial = node.name,
            confirmLabel = "Сохранить",
            onConfirm = { value ->
                renameTarget = null
                if (value.isNotBlank()) onRenameNode(node, value.trim())
            },
            onDismiss = { renameTarget = null }
        )
    }
    copyTarget?.let { node ->
        TextInputDialog(
            title = "Копировать",
            label = "Относительный путь копии",
            initial = node.relativePath + ".copy",
            confirmLabel = "Копировать",
            onConfirm = { value ->
                copyTarget = null
                if (value.isNotBlank()) onCopyNode(node, value.trim())
            },
            onDismiss = { copyTarget = null }
        )
    }
    moveTarget?.let { node ->
        TextInputDialog(
            title = "Переместить",
            label = "Целевая папка (пусто = корень)",
            initial = "",
            confirmLabel = "Переместить",
            onConfirm = { value ->
                moveTarget = null
                onMoveNode(node, value.trim())
            },
            onDismiss = { moveTarget = null }
        )
    }
    deleteTarget?.let { node ->
        AlertDialog(
            onDismissRequest = { deleteTarget = null },
            title = { Text("Удалить ${node.name}?") },
            text = {
                Text(
                    if (node.isDirectory) "Папка и всё её содержимое будут перемещены в корзину (можно восстановить)."
                    else "Файл «${node.relativePath}» (${StandaloneFilesManager.formatSize(node.sizeBytes)}) будет перемещён в корзину."
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    deleteTarget = null
                    onDeleteNode(node)
                }) { Text("В корзину", color = MaterialTheme.colorScheme.error) }
            },
            dismissButton = {
                TextButton(onClick = { deleteTarget = null }) { Text("Отмена") }
            }
        )
    }
}

@Composable
private fun TextInputDialog(
    title: String,
    label: String,
    initial: String,
    confirmLabel: String,
    onConfirm: (String) -> Unit,
    onDismiss: () -> Unit
) {
    var value by remember { mutableStateOf(initial) }
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(title) },
        text = {
            OutlinedTextField(
                value = value,
                onValueChange = { value = it },
                singleLine = true,
                label = { Text(label) },
                modifier = Modifier.fillMaxWidth()
            )
        },
        confirmButton = {
            TextButton(onClick = { onConfirm(value) }) { Text(confirmLabel) }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) { Text("Отмена") }
        }
    )
}
""",
        f"{base}/ui/components/CreateProjectDialog.kt": """package com.koto.studio.ui.components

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
import androidx.compose.material3.MaterialTheme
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
import androidx.compose.ui.unit.dp
import com.koto.studio.domain.model.ProjectTemplateType

@Composable
fun CreateProjectDialog(
    onCreate: (String, ProjectTemplateType) -> Unit,
    onDismiss: () -> Unit
) {
    var name by remember { mutableStateOf("") }
    var selected by remember { mutableStateOf(ProjectTemplateType.PYTHON) }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Новый проект") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                OutlinedTextField(
                    value = name,
                    onValueChange = { name = it },
                    singleLine = true,
                    label = { Text("Название проекта") },
                    modifier = Modifier.fillMaxWidth()
                )
                LazyColumn(modifier = Modifier.heightIn(max = 260.dp)) {
                    items(ProjectTemplateType.entries) { template ->
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable { selected = template }
                                .padding(vertical = 6.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            RadioButton(selected = selected == template, onClick = { selected = template })
                            LanguageBadge(spec = badgeForProjectLabel(template.primaryLanguage), size = 22.dp)
                            Column(modifier = Modifier.weight(1f)) {
                                Text(template.title, style = MaterialTheme.typography.titleMedium)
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
        confirmButton = {
            TextButton(
                enabled = name.isNotBlank(),
                onClick = { onCreate(name.trim(), selected) }
            ) { Text("Создать") }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) { Text("Отмена") }
        }
    )
}
""",
        f"{base}/ui/components/IdeDialogs.kt": """package com.koto.studio.ui.components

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
""",
    }
