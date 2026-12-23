package com.koto.studio.settings

import android.os.Build
import com.koto.studio.domain.model.StudioSettings

object DiagnosticsExporter {
    fun buildReport(
        settings: StudioSettings,
        projectCount: Int,
        pythonInfo: String = "Python 3.12 (Chaquopy 17.2)"
    ): String = buildString {
        appendLine("Koto Studio 0.2 Diagnostics Report")
        appendLine("Device: ${Build.MANUFACTURER} ${Build.MODEL} (SDK ${Build.VERSION.SDK_INT})")
        appendLine("Runtime: $pythonInfo")
        appendLine("Theme: ${settings.themeMode.name}")
        appendLine("Font: ${settings.fontFamily.name} ${settings.fontSizeSp}sp")
        appendLine("Scheme: ${settings.colorScheme.name}")
        appendLine("Tab size: ${settings.tabSize}")
        appendLine("Restore tabs: ${settings.restoreTabsOnLaunch}")
        appendLine("Auto-close pairs: ${settings.autoClosePairs}")
        appendLine("Tracked projects: $projectCount")
    }
}
