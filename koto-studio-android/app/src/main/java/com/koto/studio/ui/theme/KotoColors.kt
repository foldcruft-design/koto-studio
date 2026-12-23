package com.koto.studio.ui.theme

import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.ui.graphics.Color

object KotoPalette {
    // Graphite Dark
    val GraphiteBg = Color(0xFF0C0E11)
    val GraphiteSurface = Color(0xFF14171C)
    val GraphiteElevated = Color(0xFF1B1F26)
    val GraphiteText = Color(0xFFEEF1F5)
    val GraphiteMuted = Color(0xFF9AA4B2)
    val SilverAccent = Color(0xFFD8DEE8)
    val GraphiteOutline = Color(0x22E2E8F0)

    // AMOLED Black
    val AmoledBg = Color(0xFF000000)
    val AmoledSurface = Color(0xFF08090B)
    val AmoledElevated = Color(0xFF111317)

    // Clean Light
    val LightBg = Color(0xFFF4F6F8)
    val LightSurface = Color(0xFFFFFFFF)
    val LightElevated = Color(0xFFEBEFF3)
    val LightText = Color(0xFF111316)
    val LightMuted = Color(0xFF525C6B)
    val LightAccent = Color(0xFF222730)
    val LightOutline = Color(0x220F172A)

    // Semantic
    val ErrorRed = Color(0xFFEF6B73)
    val WarningAmber = Color(0xFFE5B567)
    val SuccessGreen = Color(0xFF79C998)
}

val KotoDarkColors = darkColorScheme(
    primary = KotoPalette.SilverAccent,
    onPrimary = KotoPalette.GraphiteBg,
    secondary = Color(0xFF9AA4B2),
    onSecondary = KotoPalette.GraphiteBg,
    background = KotoPalette.GraphiteBg,
    onBackground = KotoPalette.GraphiteText,
    surface = KotoPalette.GraphiteSurface,
    onSurface = KotoPalette.GraphiteText,
    surfaceVariant = KotoPalette.GraphiteElevated,
    onSurfaceVariant = KotoPalette.GraphiteMuted,
    outline = KotoPalette.GraphiteOutline,
    error = KotoPalette.ErrorRed
)

val KotoAmoledColors = darkColorScheme(
    primary = Color(0xFFE4E9F0),
    onPrimary = KotoPalette.AmoledBg,
    secondary = Color(0xFF9AA4B2),
    onSecondary = KotoPalette.AmoledBg,
    background = KotoPalette.AmoledBg,
    onBackground = Color(0xFFF2F5F8),
    surface = KotoPalette.AmoledSurface,
    onSurface = Color(0xFFF2F5F8),
    surfaceVariant = KotoPalette.AmoledElevated,
    onSurfaceVariant = KotoPalette.GraphiteMuted,
    outline = KotoPalette.GraphiteOutline,
    error = KotoPalette.ErrorRed
)

val KotoLightColors = lightColorScheme(
    primary = KotoPalette.LightAccent,
    onPrimary = Color(0xFFF4F6F8),
    secondary = KotoPalette.LightMuted,
    onSecondary = Color.White,
    background = KotoPalette.LightBg,
    onBackground = KotoPalette.LightText,
    surface = KotoPalette.LightSurface,
    onSurface = KotoPalette.LightText,
    surfaceVariant = KotoPalette.LightElevated,
    onSurfaceVariant = KotoPalette.LightMuted,
    outline = KotoPalette.LightOutline,
    error = Color(0xFFC22E35)
)
