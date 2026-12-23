package com.koto.studio

import android.graphics.Color
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.navigation.KotoNavHost
import com.koto.studio.ui.theme.KotoStudioTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge(
            statusBarStyle = SystemBarStyle.dark(Color.TRANSPARENT),
            navigationBarStyle = SystemBarStyle.dark(Color.TRANSPARENT)
        )
        val app = application as KotoStudioApp
        setContent {
            val settings by app.settingsRepository.settings.collectAsState(
                initial = com.koto.studio.domain.model.StudioSettings()
            )
            val systemDark = isSystemInDarkTheme()
            val effectiveMode = if (settings.themeMode == AppThemeMode.SYSTEM) {
                if (systemDark) AppThemeMode.DARK else AppThemeMode.LIGHT
            } else settings.themeMode
            LaunchedEffect(effectiveMode) {
                val style = if (effectiveMode == AppThemeMode.LIGHT) {
                    SystemBarStyle.light(Color.TRANSPARENT, Color.TRANSPARENT)
                } else {
                    SystemBarStyle.dark(Color.TRANSPARENT)
                }
                enableEdgeToEdge(statusBarStyle = style, navigationBarStyle = style)
            }
            KotoStudioTheme(
                themeMode = effectiveMode,
                accentColor = settings.accentColor,
                uiDensity = settings.uiDensity,
                glassOpacity = settings.glassOpacity,
                glassBlurDp = settings.glassBlurDp,
                glassRefractionIntensity = settings.glassRefractionIntensity,
                reducedGlassEffects = settings.reducedGlassEffects,
                animationsEnabled = settings.animationsEnabled
            ) {
                KotoNavHost(app = app, settings = settings)
            }
        }
    }
}
