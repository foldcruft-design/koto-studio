package com.koto.studio.ui.theme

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
