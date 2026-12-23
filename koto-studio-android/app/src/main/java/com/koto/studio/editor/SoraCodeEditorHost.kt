package com.koto.studio.editor

import android.graphics.Color
import android.graphics.Typeface
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.Modifier
import androidx.compose.ui.viewinterop.AndroidView
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.EditorFontFamily
import com.koto.studio.domain.model.StudioSettings
import com.koto.studio.domain.model.SyntaxColorScheme
import io.github.rosemoe.sora.event.ContentChangeEvent
import io.github.rosemoe.sora.event.SelectionChangeEvent
import io.github.rosemoe.sora.lang.EmptyLanguage
import io.github.rosemoe.sora.langs.java.JavaLanguage
import io.github.rosemoe.sora.langs.textmate.TextMateColorScheme
import io.github.rosemoe.sora.langs.textmate.TextMateLanguage
import io.github.rosemoe.sora.langs.textmate.registry.ThemeRegistry
import io.github.rosemoe.sora.widget.CodeEditor
import io.github.rosemoe.sora.widget.schemes.EditorColorScheme

/**
 * Production AndroidView wrapper around Rosemoe Sora Editor 0.23.6 (Canvas-based)
 * with bundled offline TextMate grammars/themes, live callback forwarding via
 * rememberUpdatedState (prevents tab-switch corruption), and cursor persistence.
 */
@Composable
fun SoraCodeEditorHost(
    text: String,
    language: CodeLanguage,
    settings: StudioSettings,
    fileKey: String,
    initialCursorLine: Int = 1,
    initialCursorColumn: Int = 1,
    modifier: Modifier = Modifier,
    onTextChanged: (String, String) -> Unit,
    onCursorChanged: (String, Int, Int) -> Unit = { _, _, _ -> },
    onEditorReady: (CodeEditor) -> Unit = {}
) {
    val currentFileKey by rememberUpdatedState(fileKey)
    val currentOnTextChanged by rememberUpdatedState(onTextChanged)
    val currentOnCursorChanged by rememberUpdatedState(onCursorChanged)
    val lastBoundKey = remember { arrayOf("") }
    val lastBoundLanguage = remember { arrayOf<CodeLanguage?>(null) }
    val lastBoundTheme = remember { arrayOf("") }
    val ignoreChange = remember { booleanArrayOf(false) }

    AndroidView(
        modifier = modifier,
        factory = { context ->
            TextMateManager.ensureInitialized(context)
            CodeEditor(context).apply {
                typefaceText = resolveTypeface(settings.fontFamily)
                subscribeEvent(ContentChangeEvent::class.java) { _, _ ->
                    if (!ignoreChange[0]) {
                        currentOnTextChanged(currentFileKey, this.text.toString())
                    }
                }
                subscribeEvent(SelectionChangeEvent::class.java) { _, _ ->
                    if (!ignoreChange[0]) {
                        val line = (this.cursor.leftLine + 1).coerceAtLeast(1)
                        val col = (this.cursor.leftColumn + 1).coerceAtLeast(1)
                        currentOnCursorChanged(currentFileKey, line, col)
                    }
                }
                applyKotoTheme(settings.themeMode, settings.colorScheme, settings.highlightCurrentLine)
                onEditorReady(this)
            }
        },
        update = { editor ->
            editor.typefaceText = resolveTypeface(settings.fontFamily)
            editor.setTextSize(settings.fontSizeSp.toFloat())
            editor.setWordwrap(settings.wordWrap)

            val themeSignature = "${settings.themeMode.name}:${settings.colorScheme.name}:${settings.highlightCurrentLine}"
            if (lastBoundTheme[0] != themeSignature) {
                editor.applyKotoTheme(settings.themeMode, settings.colorScheme, settings.highlightCurrentLine)
                lastBoundTheme[0] = themeSignature
            }

            if (lastBoundLanguage[0] != language) {
                val scope = TextMateManager.scopeForLanguage(language)
                val languageInstance = when {
                    language == CodeLanguage.JAVA -> JavaLanguage()
                    scope != null && TextMateManager.isReady ->
                        runCatching { TextMateLanguage.create(scope, true) }.getOrElse { EmptyLanguage() }
                    else -> EmptyLanguage()
                }
                editor.setEditorLanguage(languageInstance)
                lastBoundLanguage[0] = language
            }

            if (lastBoundKey[0] != fileKey) {
                ignoreChange[0] = true
                editor.setText(text)
                val lineCount = editor.text.lineCount.coerceAtLeast(1)
                val targetLine = (initialCursorLine - 1).coerceIn(0, lineCount - 1)
                val maxCol = editor.text.getColumnCount(targetLine).coerceAtLeast(0)
                val targetCol = (initialCursorColumn - 1).coerceIn(0, maxCol)
                runCatching { editor.setSelection(targetLine, targetCol) }
                ignoreChange[0] = false
                lastBoundKey[0] = fileKey
            } else if (editor.text.toString() != text) {
                val prevLine = editor.cursor.leftLine
                val prevCol = editor.cursor.leftColumn
                ignoreChange[0] = true
                editor.setText(text)
                val lineCount = editor.text.lineCount.coerceAtLeast(1)
                val safeLine = prevLine.coerceIn(0, lineCount - 1)
                val maxCol = editor.text.getColumnCount(safeLine).coerceAtLeast(0)
                runCatching { editor.setSelection(safeLine, prevCol.coerceIn(0, maxCol)) }
                ignoreChange[0] = false
            }
        }
    )

    DisposableEffect(fileKey) {
        onDispose {
            // Sora handles internal buffer cleanup when detached.
        }
    }
}

private fun resolveTypeface(family: EditorFontFamily): Typeface = when (family) {
    EditorFontFamily.JETBRAINS_MONO,
    EditorFontFamily.SOURCE_CODE_PRO,
    EditorFontFamily.SYSTEM_MONO -> Typeface.MONOSPACE
}

private fun CodeEditor.applyKotoTheme(
    themeMode: AppThemeMode,
    colorSchemePref: SyntaxColorScheme,
    highlightCurrentLine: Boolean
) {
    if (TextMateManager.isReady) {
        TextMateManager.selectTheme(themeMode, colorSchemePref)
        runCatching {
            this.colorScheme = TextMateColorScheme.create(ThemeRegistry.getInstance())
        }
    }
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
