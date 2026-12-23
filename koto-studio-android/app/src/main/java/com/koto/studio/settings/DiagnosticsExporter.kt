package com.koto.studio.settings

import android.os.Build
import com.koto.studio.domain.model.StudioSettings

object DiagnosticsExporter {
    fun buildReport(settings: StudioSettings, projectCount: Int): String = buildString {
        appendLine("Koto Studio 0.1 Diagnostics Report")
        appendLine("Device: ${Build.MANUFACTURER} ${Build.MODEL} (SDK ${Build.VERSION.SDK_INT})")
        appendLine("Theme: ${settings.themeMode.name}")
        appendLine("Font: ${settings.fontFamily.name} ${settings.fontSizeSp}sp")
        appendLine("Scheme: ${settings.colorScheme.name}")
        appendLine("Tab size: ${settings.tabSize}")
        appendLine("Tracked projects: $projectCount")
    }
}
