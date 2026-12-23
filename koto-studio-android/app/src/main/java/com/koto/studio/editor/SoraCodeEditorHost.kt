package com.koto.studio.editor

import android.graphics.Color
import android.graphics.Typeface
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.Modifier
import androidx.compose.ui.viewinterop.AndroidView
import com.koto.studio.domain.model.AccentColorOption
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
 * Production AndroidView wrapper around Rosemoe Sora Editor 0.23.6.
 * Fixes stale Compose text resets so Backspace, Delete, Selection, Undo/Redo,
 * and cursor movement work natively without interruption.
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
    val systemDark = isSystemInDarkTheme()
    val effectiveMode = if (settings.themeMode == AppThemeMode.SYSTEM) {
        if (systemDark) AppThemeMode.DARK else AppThemeMode.LIGHT
    } else settings.themeMode

    val currentFileKey by rememberUpdatedState(fileKey)
    val currentOnTextChanged by rememberUpdatedState(onTextChanged)
    val currentOnCursorChanged by rememberUpdatedState(onCursorChanged)

    val lastBoundKey = remember { arrayOf("") }
    val lastEmittedText = remember { arrayOf("") }
    val lastLangSignature = remember { arrayOf("") }
    val lastThemeSignature = remember { arrayOf("") }
    val lastEditorOptsSignature = remember { arrayOf("") }
    val ignoreChange = remember { booleanArrayOf(false) }

    AndroidView(
        modifier = modifier,
        factory = { context ->
            TextMateManager.ensureInitialized(context)
            CodeEditor(context).apply {
                typefaceText = resolveTypeface(settings.fontFamily)
                setTextSize(settings.fontSizeSp.toFloat())
                setWordwrap(settings.wordWrap)
                setLineNumberEnabled(settings.showLineNumbers)
                setTabWidth(settings.tabSize.coerceIn(2, 8))
                setScalable(settings.pinchZoomEnabled)
                setHighlightCurrentLine(settings.highlightCurrentLine)
                setBlockLineEnabled(settings.showIndentGuides)
                subscribeEvent(ContentChangeEvent::class.java) { _, _ ->
                    if (!ignoreChange[0]) {
                        val updated = this.text.toString()
                        lastEmittedText[0] = updated
                        currentOnTextChanged(currentFileKey, updated)
                    }
                }
                subscribeEvent(SelectionChangeEvent::class.java) { _, _ ->
                    if (!ignoreChange[0]) {
                        val line = (this.cursor.leftLine + 1).coerceAtLeast(1)
                        val col = (this.cursor.leftColumn + 1).coerceAtLeast(1)
                        currentOnCursorChanged(currentFileKey, line, col)
                    }
                }
                applyKotoTheme(effectiveMode, settings.accentColor, settings.colorScheme, settings.highlightCurrentLine)
                onEditorReady(this)
            }
        },
        update = { editor ->
            // Apply editor options only when changed (prevents layout thrashing on every keystroke)
            val optsSig = "${settings.fontFamily.name}:${settings.fontSizeSp}:${settings.wordWrap}:${settings.showLineNumbers}:${settings.tabSize}:${settings.pinchZoomEnabled}:${settings.highlightCurrentLine}:${settings.showIndentGuides}"
            if (lastEditorOptsSignature[0] != optsSig) {
                editor.typefaceText = resolveTypeface(settings.fontFamily)
                editor.setTextSize(settings.fontSizeSp.toFloat())
                editor.setWordwrap(settings.wordWrap)
                editor.setLineNumberEnabled(settings.showLineNumbers)
                editor.setTabWidth(settings.tabSize.coerceIn(2, 8))
                editor.setScalable(settings.pinchZoomEnabled)
                editor.setHighlightCurrentLine(settings.highlightCurrentLine)
                editor.setBlockLineEnabled(settings.showIndentGuides)
                lastEditorOptsSignature[0] = optsSig
            }

            val themeSignature = "${effectiveMode.name}:${settings.accentColor.name}:${settings.colorScheme.name}:${settings.highlightCurrentLine}:${TextMateManager.isReady}"
            if (lastThemeSignature[0] != themeSignature) {
                editor.applyKotoTheme(effectiveMode, settings.accentColor, settings.colorScheme, settings.highlightCurrentLine)
                lastThemeSignature[0] = themeSignature
            }

            val langSignature = "${language.name}:${settings.syntaxHighlightingEnabled}:${settings.autocompleteEnabled}:${TextMateManager.isReady}"
            if (lastLangSignature[0] != langSignature) {
                val scope = TextMateManager.scopeForLanguage(language)
                val languageInstance = when {
                    !settings.syntaxHighlightingEnabled -> EmptyLanguage()
                    language == CodeLanguage.JAVA -> JavaLanguage()
                    scope != null && TextMateManager.isReady ->
                        runCatching { TextMateLanguage.create(scope, settings.autocompleteEnabled) }
                            .getOrElse { EmptyLanguage() }
                    else -> EmptyLanguage()
                }
                editor.setEditorLanguage(languageInstance)
                lastLangSignature[0] = langSignature
            }

            if (lastBoundKey[0] != fileKey) {
                ignoreChange[0] = true
                editor.setText(text)
                lastEmittedText[0] = text
                val lineCount = editor.text.lineCount.coerceAtLeast(1)
                val targetLine = (initialCursorLine - 1).coerceIn(0, lineCount - 1)
                val maxCol = editor.text.getColumnCount(targetLine).coerceAtLeast(0)
                val targetCol = (initialCursorColumn - 1).coerceIn(0, maxCol)
                runCatching { editor.setSelection(targetLine, targetCol) }
                ignoreChange[0] = false
                lastBoundKey[0] = fileKey
            } else if (text != lastEmittedText[0] && editor.text.toString() != text) {
                // Only sync external programmatic changes (Find/Replace, Comment Toggle, Indent).
                // Never overwrite editor buffer with stale echo frames from typing/backspace!
                val prevLine = editor.cursor.leftLine
                val prevCol = editor.cursor.leftColumn
                ignoreChange[0] = true
                editor.setText(text)
                lastEmittedText[0] = text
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
    accentOption: AccentColorOption,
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
    val accentHex = if (themeMode == AppThemeMode.LIGHT) accentOption.lightHex else accentOption.hex
    val accentColor = Color.parseColor(accentHex)
    when (themeMode) {
        AppThemeMode.DARK, AppThemeMode.SYSTEM -> {
            scheme.setColor(EditorColorScheme.WHOLE_BACKGROUND, Color.parseColor("#111318"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER_BACKGROUND, Color.parseColor("#111318"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER, Color.parseColor("#5E6B7D"))
            scheme.setColor(EditorColorScheme.TEXT_NORMAL, Color.parseColor("#E6EDF3"))
            scheme.setColor(
                EditorColorScheme.CURRENT_LINE,
                if (highlightCurrentLine) Color.parseColor("#1A2029") else Color.TRANSPARENT
            )
            scheme.setColor(EditorColorScheme.SELECTION_INSERT, accentColor)
        }
        AppThemeMode.AMOLED -> {
            scheme.setColor(EditorColorScheme.WHOLE_BACKGROUND, Color.parseColor("#000000"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER_BACKGROUND, Color.parseColor("#000000"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER, Color.parseColor("#5A616C"))
            scheme.setColor(EditorColorScheme.TEXT_NORMAL, Color.parseColor("#F1F1F1"))
            scheme.setColor(
                EditorColorScheme.CURRENT_LINE,
                if (highlightCurrentLine) Color.parseColor("#101318") else Color.TRANSPARENT
            )
            scheme.setColor(EditorColorScheme.SELECTION_INSERT, accentColor)
        }
        AppThemeMode.LIGHT -> {
            scheme.setColor(EditorColorScheme.WHOLE_BACKGROUND, Color.parseColor("#F8FAFC"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER_BACKGROUND, Color.parseColor("#F1F5F9"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER, Color.parseColor("#6E7781"))
            scheme.setColor(EditorColorScheme.TEXT_NORMAL, Color.parseColor("#1F2328"))
            scheme.setColor(
                EditorColorScheme.CURRENT_LINE,
                if (highlightCurrentLine) Color.parseColor("#EEF2F7") else Color.TRANSPARENT
            )
            scheme.setColor(EditorColorScheme.SELECTION_INSERT, accentColor)
        }
        AppThemeMode.NORD -> {
            scheme.setColor(EditorColorScheme.WHOLE_BACKGROUND, Color.parseColor("#2E3440"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER_BACKGROUND, Color.parseColor("#2E3440"))
            scheme.setColor(EditorColorScheme.LINE_NUMBER, Color.parseColor("#616E88"))
            scheme.setColor(EditorColorScheme.TEXT_NORMAL, Color.parseColor("#ECEFF4"))
            scheme.setColor(
                EditorColorScheme.CURRENT_LINE,
                if (highlightCurrentLine) Color.parseColor("#3B4252") else Color.TRANSPARENT
            )
            scheme.setColor(EditorColorScheme.SELECTION_INSERT, accentColor)
        }
    }
}
