package com.koto.studio

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import com.koto.studio.navigation.KotoNavHost
import com.koto.studio.ui.theme.KotoStudioTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val app = application as KotoStudioApp
        setContent {
            val settings by app.settingsRepository.settings.collectAsState(
                initial = com.koto.studio.domain.model.StudioSettings()
            )
            KotoStudioTheme(themeMode = settings.themeMode) {
                KotoNavHost(app = app, settings = settings)
            }
        }
    }
}
