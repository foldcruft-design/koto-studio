package com.koto.studio.ui.theme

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
