package com.koto.studio.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import com.koto.studio.domain.model.AppThemeMode

@Composable
fun KotoStudioTheme(
    themeMode: AppThemeMode = AppThemeMode.DARK,
    content: @Composable () -> Unit
) {
    val colors = when (themeMode) {
        AppThemeMode.DARK -> KotoDarkColors
        AppThemeMode.AMOLED -> KotoAmoledColors
        AppThemeMode.LIGHT -> KotoLightColors
        AppThemeMode.NORD -> KotoNordColors
    }
    MaterialTheme(
        colorScheme = colors,
        typography = KotoTypography,
        content = content
    )
}
