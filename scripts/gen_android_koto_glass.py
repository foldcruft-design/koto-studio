"""Generates the Koto Glass design system components for Koto Studio 2.0."""

from typing import Dict


def get_koto_glass_files() -> Dict[str, str]:
    base = "app/src/main/java/com/koto/studio/ui/glass"
    return {
        f"{base}/KotoGlass.kt": """package com.koto.studio.ui.glass

import android.os.Build
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.compositionLocalOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.blur
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.scale
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties

@Immutable
data class GlassConfig(
    val opacity: Float = 0.78f,
    val blurRadiusDp: Float = 18f,
    val refractionIntensity: Float = 0.65f,
    val reducedEffects: Boolean = false,
    val animationsEnabled: Boolean = true,
    val isLightTheme: Boolean = false
) {
    val supportsHardwareBlur: Boolean
        get() = !reducedEffects && Build.VERSION.SDK_INT >= Build.VERSION_CODES.S && blurRadiusDp > 0.5f

    val effectiveAlpha: Float
        get() = if (reducedEffects) (opacity + 0.16f).coerceIn(0.84f, 0.98f) else opacity.coerceIn(0.45f, 0.96f)
}

val LocalGlassConfig = compositionLocalOf { GlassConfig() }

/**
 * Optical glass container using layered translucent fills, specular top edge highlight,
 * soft elevation shadow, and subtle gradient refraction. Uses API 31+ blur only on the
 * decorative backdrop layer so foreground text and icons stay razor sharp.
 */
@Composable
fun GlassSurface(
    modifier: Modifier = Modifier,
    shape: Shape = RoundedCornerShape(18.dp),
    tintColor: Color = MaterialTheme.colorScheme.surface,
    elevation: Dp = 8.dp,
    borderAlphaScale: Float = 1f,
    content: @Composable BoxScope.() -> Unit
) {
    val config = LocalGlassConfig.current
    val highlightBase = if (config.isLightTheme) Color.White else Color(0xFFD6E0EC)
    val rimAlpha = (0.14f + config.refractionIntensity * 0.18f) * borderAlphaScale
    val topSheenAlpha = if (config.reducedEffects) 0.03f else (0.06f + config.refractionIntensity * 0.08f)
    val bottomShadeAlpha = if (config.isLightTheme) 0.04f else 0.16f

    val bgBrush = Brush.verticalGradient(
        colors = listOf(
            tintColor.copy(alpha = config.effectiveAlpha),
            tintColor.copy(alpha = (config.effectiveAlpha + 0.06f).coerceAtMost(0.98f))
        )
    )
    val sheenBrush = Brush.linearGradient(
        colors = listOf(
            highlightBase.copy(alpha = topSheenAlpha),
            Color.Transparent,
            Color.Black.copy(alpha = bottomShadeAlpha)
        )
    )
    val rimBrush = Brush.verticalGradient(
        colors = listOf(
            highlightBase.copy(alpha = rimAlpha.coerceIn(0.08f, 0.36f)),
            MaterialTheme.colorScheme.outline.copy(alpha = if (config.isLightTheme) 0.35f else 0.48f),
            highlightBase.copy(alpha = (rimAlpha * 0.38f).coerceIn(0.03f, 0.14f))
        )
    )

    Box(
        modifier = modifier
            .then(
                if (elevation > 0.dp && !config.reducedEffects) {
                    Modifier.shadow(
                        elevation = elevation,
                        shape = shape,
                        ambientColor = Color.Black.copy(alpha = if (config.isLightTheme) 0.12f else 0.42f),
                        spotColor = Color.Black.copy(alpha = if (config.isLightTheme) 0.16f else 0.50f)
                    )
                } else Modifier
            )
            .clip(shape)
            .background(bgBrush)
            .border(BorderStroke(1.dp, rimBrush), shape)
    ) {
        if (config.supportsHardwareBlur) {
            Box(
                modifier = Modifier
                    .matchParentSize()
                    .blur(config.blurRadiusDp.coerceIn(4f, 30f).dp)
                    .background(sheenBrush)
            )
        } else {
            Box(
                modifier = Modifier
                    .matchParentSize()
                    .background(sheenBrush)
            )
        }
        content()
    }
}

@Composable
fun GlassButton(
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true,
    accent: Boolean = false,
    shape: Shape = RoundedCornerShape(14.dp),
    contentPadding: PaddingValues = PaddingValues(horizontal = 16.dp, vertical = 11.dp),
    content: @Composable RowScope.() -> Unit
) {
    val config = LocalGlassConfig.current
    val interactionSource = remember { MutableInteractionSource() }
    val pressed by interactionSource.collectIsPressedAsState()
    val scale by animateFloatAsState(
        targetValue = if (pressed && enabled && config.animationsEnabled) 0.97f else 1f,
        animationSpec = spring(dampingRatio = 0.72f, stiffness = 700f),
        label = "glass_btn_scale"
    )
    val baseTint = if (accent) {
        MaterialTheme.colorScheme.primary.copy(alpha = if (enabled) 0.92f else 0.45f)
    } else {
        MaterialTheme.colorScheme.surfaceVariant.copy(alpha = if (enabled) 0.85f else 0.45f)
    }
    val contentColor = if (accent) MaterialTheme.colorScheme.onPrimary else MaterialTheme.colorScheme.onSurface

    GlassSurface(
        modifier = modifier
            .scale(scale)
            .clip(shape)
            .clickable(
                interactionSource = interactionSource,
                indication = null,
                enabled = enabled,
                onClick = onClick
            ),
        shape = shape,
        tintColor = baseTint,
        elevation = if (accent) 10.dp else 4.dp,
        borderAlphaScale = if (accent) 1.2f else 0.9f
    ) {
        Row(
            modifier = Modifier.padding(contentPadding),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(8.dp, Alignment.CenterHorizontally)
        ) {
            androidx.compose.runtime.CompositionLocalProvider(
                androidx.compose.material3.LocalContentColor provides contentColor.copy(alpha = if (enabled) 1f else 0.55f)
            ) {
                content()
            }
        }
    }
}

@Composable
fun GlassIconButton(
    icon: ImageVector,
    contentDescription: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    size: Dp = 38.dp,
    iconSize: Dp = 19.dp,
    tint: Color = MaterialTheme.colorScheme.onSurface,
    active: Boolean = false,
    enabled: Boolean = true
) {
    val config = LocalGlassConfig.current
    val interactionSource = remember { MutableInteractionSource() }
    val pressed by interactionSource.collectIsPressedAsState()
    val scale by animateFloatAsState(
        targetValue = if (pressed && enabled && config.animationsEnabled) 0.92f else 1f,
        animationSpec = spring(dampingRatio = 0.7f, stiffness = 750f),
        label = "glass_icon_scale"
    )
    val bgTint = if (active) {
        MaterialTheme.colorScheme.primary.copy(alpha = 0.22f)
    } else {
        MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.52f)
    }
    GlassSurface(
        modifier = modifier
            .size(size)
            .scale(scale)
            .clip(CircleShape)
            .clickable(
                interactionSource = interactionSource,
                indication = null,
                enabled = enabled,
                onClick = onClick
            ),
        shape = CircleShape,
        tintColor = bgTint,
        elevation = if (active) 4.dp else 0.dp,
        borderAlphaScale = if (active) 1.15f else 0.65f
    ) {
        Box(modifier = Modifier.size(size), contentAlignment = Alignment.Center) {
            Icon(
                imageVector = icon,
                contentDescription = contentDescription,
                tint = (if (active) MaterialTheme.colorScheme.primary else tint).copy(alpha = if (enabled) 1f else 0.4f),
                modifier = Modifier.size(iconSize)
            )
        }
    }
}

data class GlassNavDestination(
    val id: String,
    val label: String,
    val icon: ImageVector
)

/**
 * Floating bottom glass navigation bar with 4 primary destinations:
 * Проекты / Рабочая среда / Инструменты / Настройки.
 */
@Composable
fun GlassNavigationBar(
    destinations: List<GlassNavDestination>,
    selectedId: String,
    onSelect: (String) -> Unit,
    modifier: Modifier = Modifier
) {
    Box(
        modifier = modifier
            .fillMaxWidth()
            .navigationBarsPadding()
            .padding(horizontal = 14.dp, vertical = 10.dp),
        contentAlignment = Alignment.Center
    ) {
        GlassSurface(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(24.dp),
            tintColor = MaterialTheme.colorScheme.surface,
            elevation = 14.dp,
            borderAlphaScale = 1.15f
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 6.dp, vertical = 6.dp),
                horizontalArrangement = Arrangement.spacedBy(4.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                destinations.forEach { dest ->
                    val selected = dest.id == selectedId
                    val pillColor = if (selected) {
                        MaterialTheme.colorScheme.primary.copy(alpha = 0.18f)
                    } else Color.Transparent
                    val contentColor = if (selected) {
                        MaterialTheme.colorScheme.primary
                    } else MaterialTheme.colorScheme.onSurfaceVariant

                    Box(
                        modifier = Modifier
                            .weight(1f)
                            .clip(RoundedCornerShape(18.dp))
                            .background(pillColor)
                            .clickable { onSelect(dest.id) }
                            .padding(vertical = 8.dp, horizontal = 4.dp),
                        contentAlignment = Alignment.Center
                    ) {
                        Column(
                            horizontalAlignment = Alignment.CenterHorizontally,
                            verticalArrangement = Arrangement.spacedBy(3.dp)
                        ) {
                            Icon(
                                imageVector = dest.icon,
                                contentDescription = dest.label,
                                tint = contentColor,
                                modifier = Modifier.size(20.dp)
                            )
                            Text(
                                text = dest.label,
                                fontSize = 11.sp,
                                fontWeight = if (selected) FontWeight.SemiBold else FontWeight.Medium,
                                color = contentColor,
                                maxLines = 1,
                                softWrap = false,
                                overflow = TextOverflow.Ellipsis
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun GlassProjectCard(
    modifier: Modifier = Modifier,
    onClick: () -> Unit,
    content: @Composable ColumnScope.() -> Unit
) {
    val config = LocalGlassConfig.current
    val interactionSource = remember { MutableInteractionSource() }
    val pressed by interactionSource.collectIsPressedAsState()
    val scale by animateFloatAsState(
        targetValue = if (pressed && config.animationsEnabled) 0.985f else 1f,
        animationSpec = spring(dampingRatio = 0.78f, stiffness = 650f),
        label = "glass_card_scale"
    )
    GlassSurface(
        modifier = modifier
            .fillMaxWidth()
            .scale(scale)
            .clip(RoundedCornerShape(18.dp))
            .clickable(
                interactionSource = interactionSource,
                indication = null,
                onClick = onClick
            ),
        shape = RoundedCornerShape(18.dp),
        tintColor = MaterialTheme.colorScheme.surface,
        elevation = 6.dp
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(14.dp),
            content = content
        )
    }
}

data class GlassMenuItem(
    val label: String,
    val icon: ImageVector,
    val destructive: Boolean = false,
    val onClick: () -> Unit
)

@Composable
fun GlassContextMenu(
    expanded: Boolean,
    onDismiss: () -> Unit,
    items: List<GlassMenuItem>
) {
    DropdownMenu(
        expanded = expanded,
        onDismissRequest = onDismiss,
        containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.96f),
        shape = RoundedCornerShape(14.dp),
        tonalElevation = 0.dp,
        shadowElevation = 10.dp
    ) {
        items.forEach { item ->
            val tint = if (item.destructive) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.onSurface
            DropdownMenuItem(
                text = {
                    Text(
                        text = item.label,
                        color = tint,
                        fontSize = 14.sp,
                        fontWeight = if (item.destructive) FontWeight.Medium else FontWeight.Normal,
                        maxLines = 1
                    )
                },
                leadingIcon = {
                    Icon(
                        imageVector = item.icon,
                        contentDescription = null,
                        tint = tint,
                        modifier = Modifier.size(18.dp)
                    )
                },
                onClick = {
                    onDismiss()
                    item.onClick()
                }
            )
        }
    }
}

@Composable
fun GlassDialog(
    title: String,
    onDismiss: () -> Unit,
    modifier: Modifier = Modifier,
    subtitle: String? = null,
    content: @Composable ColumnScope.() -> Unit,
    actions: @Composable RowScope.() -> Unit
) {
    Dialog(
        onDismissRequest = onDismiss,
        properties = DialogProperties(usePlatformDefaultWidth = false)
    ) {
        GlassSurface(
            modifier = modifier
                .fillMaxWidth()
                .padding(horizontal = 20.dp),
            shape = RoundedCornerShape(22.dp),
            tintColor = MaterialTheme.colorScheme.surface,
            elevation = 18.dp,
            borderAlphaScale = 1.2f
        ) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text(
                        text = title,
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.SemiBold,
                        color = MaterialTheme.colorScheme.onSurface
                    )
                    if (!subtitle.isNullOrBlank()) {
                        Text(
                            text = subtitle,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
                content()
                Spacer(Modifier.height(2.dp))
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp, Alignment.End),
                    verticalAlignment = Alignment.CenterVertically,
                    content = actions
                )
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun GlassBottomSheet(
    onDismiss: () -> Unit,
    title: String? = null,
    content: @Composable ColumnScope.() -> Unit
) {
    val sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true)
    ModalBottomSheet(
        onDismissRequest = onDismiss,
        sheetState = sheetState,
        containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.96f),
        shape = RoundedCornerShape(topStart = 24.dp, topEnd = 24.dp)
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .navigationBarsPadding()
                .padding(horizontal = 18.dp)
                .padding(bottom = 20.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            if (!title.isNullOrBlank()) {
                Text(
                    text = title,
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.SemiBold,
                    color = MaterialTheme.colorScheme.onSurface
                )
                Spacer(Modifier.width(1.dp))
            }
            content()
        }
    }
}

@Composable
fun GlassStatusBadge(
    label: String,
    color: Color,
    modifier: Modifier = Modifier
) {
    Surface(
        modifier = modifier,
        shape = RoundedCornerShape(8.dp),
        color = color.copy(alpha = 0.14f),
        border = BorderStroke(1.dp, color.copy(alpha = 0.34f))
    ) {
        Text(
            text = label,
            color = color,
            fontSize = 11.sp,
            fontWeight = FontWeight.Medium,
            maxLines = 1,
            softWrap = false,
            modifier = Modifier.padding(horizontal = 8.dp, vertical = 3.dp)
        )
    }
}
""",
    }
