package com.koto.studio.editor

import android.graphics.Color
import android.graphics.Typeface
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.viewinterop.AndroidView
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.StudioSettings
import io.github.rosemoe.sora.event.ContentChangeEvent
import io.github.rosemoe.sora.lang.EmptyLanguage
import io.github.rosemoe.sora.langs.java.JavaLanguage
import io.github.rosemoe.sora.widget.CodeEditor
import io.github.rosemoe.sora.widget.schemes.EditorColorScheme

/**
 * Production AndroidView wrapper around open-source Rosemoe Sora Editor (Canvas-based).
 * Avoids using basic TextField for large source files while keeping Compose state reactive.
 */
@Composable
fun SoraCodeEditorHost(
    text: String,
    language: CodeLanguage,
    settings: StudioSettings,
    fileKey: String,
    modifier: Modifier = Modifier,
    onTextChanged: (String) -> Unit,
    onEditorReady: (CodeEditor) -> Unit = {}
) {
    val lastBoundKey = remember { arrayOf("") }
    val lastBoundLanguage = remember { arrayOf<CodeLanguage?>(null) }
    val ignoreChange = remember { booleanArrayOf(false) }

    AndroidView(
        modifier = modifier,
        factory = { context ->
            CodeEditor(context).apply {
                typefaceText = Typeface.MONOSPACE
                subscribeEvent(ContentChangeEvent::class.java) { _, _ ->
                    if (!ignoreChange[0]) {
                        onTextChanged(this.text.toString())
                    }
                }
                applyKotoTheme(settings.themeMode, settings.highlightCurrentLine)
                onEditorReady(this)
            }
        },
        update = { editor ->
            editor.setTextSize(settings.fontSizeSp.toFloat())
            editor.setWordwrap(settings.wordWrap)
            editor.applyKotoTheme(settings.themeMode, settings.highlightCurrentLine)

            if (lastBoundLanguage[0] != language) {
                val languageInstance = when (language) {
                    CodeLanguage.JAVA, CodeLanguage.KOTLIN, CodeLanguage.GRADLE -> JavaLanguage()
                    else -> EmptyLanguage()
                }
                editor.setEditorLanguage(languageInstance)
                lastBoundLanguage[0] = language
            }

            if (lastBoundKey[0] != fileKey || editor.text.toString() != text) {
                ignoreChange[0] = true
                editor.setText(text)
                ignoreChange[0] = false
                lastBoundKey[0] = fileKey
            }
        }
    )

    DisposableEffect(fileKey) {
        onDispose {
            // Sora handles internal buffer cleanup when detached.
        }
    }
}

private fun CodeEditor.applyKotoTheme(
    themeMode: AppThemeMode,
    highlightCurrentLine: Boolean
) {
    val scheme = colorScheme
    when (themeMode) {
        AppThemeMode.DARK -> {
            scheme.setColor(EditorColorScheme.WHOLE_BACKGROUND, Color.parseColor("#0F1115"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER_BACKGROUND, Color.parseColor("#0C0E11"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER, Color.parseColor("#667080"))
            scheme.setColor(EditorColorScheme.TEXT_NORMAL, Color.parseColor("#EEF1F5"))
            scheme.setColor(
                EditorColorScheme.CURRENT_LINE,
                if (highlightCurrentLine) Color.parseColor("#171B22") else Color.TRANSPARENT
            )
            scheme.setColor(EditorColorScheme.SELECTION_INSERT, Color.parseColor("#C8D0DC"))
        }
        AppThemeMode.AMOLED -> {
            scheme.setColor(EditorColorScheme.WHOLE_BACKGROUND, Color.parseColor("#000000"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER_BACKGROUND, Color.parseColor("#000000"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER, Color.parseColor("#6E7888"))
            scheme.setColor(EditorColorScheme.TEXT_NORMAL, Color.parseColor("#F2F5F8"))
            scheme.setColor(
                EditorColorScheme.CURRENT_LINE,
                if (highlightCurrentLine) Color.parseColor("#0D0F13") else Color.TRANSPARENT
            )
            scheme.setColor(EditorColorScheme.SELECTION_INSERT, Color.parseColor("#E4E9F0"))
        }
        AppThemeMode.LIGHT -> {
            scheme.setColor(EditorColorScheme.WHOLE_BACKGROUND, Color.parseColor("#FFFFFF"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER_BACKGROUND, Color.parseColor("#F8F9FB"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER, Color.parseColor("#687385"))
            scheme.setColor(EditorColorScheme.TEXT_NORMAL, Color.parseColor("#111316"))
            scheme.setColor(
                EditorColorScheme.CURRENT_LINE,
                if (highlightCurrentLine) Color.parseColor("#F0F3F7") else Color.TRANSPARENT
            )
            scheme.setColor(EditorColorScheme.SELECTION_INSERT, Color.parseColor("#222730"))
        }
    }
}
