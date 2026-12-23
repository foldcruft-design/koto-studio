package com.koto.studio.editor

import android.content.Context
import android.util.Log
import com.koto.studio.domain.model.AppThemeMode
import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.SyntaxColorScheme
import io.github.rosemoe.sora.langs.textmate.registry.FileProviderRegistry
import io.github.rosemoe.sora.langs.textmate.registry.GrammarRegistry
import io.github.rosemoe.sora.langs.textmate.registry.ThemeRegistry
import io.github.rosemoe.sora.langs.textmate.registry.model.ThemeModel
import io.github.rosemoe.sora.langs.textmate.registry.provider.AssetsFileResolver
import org.eclipse.tm4e.core.registry.IThemeSource

/**
 * Loads bundled offline TextMate grammars, language configs, and themes into Sora Editor 0.23.6.
 * Loads themes and grammars in isolated blocks so one asset issue cannot disable Python highlighting.
 */
object TextMateManager {
    private const val TAG = "KotoTextMate"

    @Volatile
    private var initialized = false

    @Volatile
    var lastError: String? = null
        private set

    val isReady: Boolean get() = initialized

    @Synchronized
    fun ensureInitialized(context: Context) {
        if (initialized) return
        val errors = mutableListOf<String>()
        val appAssets = context.applicationContext.assets
        runCatching {
            FileProviderRegistry.getInstance().addFileProvider(AssetsFileResolver(appAssets))
        }.onFailure {
            errors.add("FileProvider: ${it.message}")
            Log.e(TAG, "Failed to register AssetsFileResolver", it)
        }

        val themeRegistry = ThemeRegistry.getInstance()
        listOf(
            "koto-graphite" to true,
            "koto-amoled" to true,
            "nord" to true,
            "koto-silver" to false
        ).forEach { (name, isDark) ->
            runCatching {
                loadThemeAsset(themeRegistry, name, isDark)
            }.onFailure {
                errors.add("Theme $name: ${it.message}")
                Log.e(TAG, "Failed to load theme $name", it)
            }
        }
        runCatching { themeRegistry.setTheme("koto-graphite") }

        runCatching {
            val registry = GrammarRegistry.getInstance()
            registry.loadGrammars("textmate/languages.json")
            initialized = true
        }.onFailure {
            errors.add("Grammars: ${it.message}")
            Log.e(TAG, "Failed to load TextMate grammars", it)
        }

        lastError = if (errors.isEmpty()) null else errors.joinToString("; ")
    }

    private fun loadThemeAsset(registry: ThemeRegistry, name: String, isDark: Boolean) {
        val path = "textmate/themes/$name.json"
        val stream = FileProviderRegistry.getInstance().tryGetInputStream(path)
            ?: error("Asset not found: $path")
        stream.use { input ->
            registry.loadTheme(
                ThemeModel(
                    IThemeSource.fromInputStream(input, path, null),
                    name
                ).apply {
                    this.isDark = isDark
                }
            )
        }
    }

    fun selectTheme(themeMode: AppThemeMode, colorScheme: SyntaxColorScheme): String {
        val target = when (themeMode) {
            AppThemeMode.LIGHT -> "koto-silver"
            AppThemeMode.AMOLED -> "koto-amoled"
            AppThemeMode.NORD -> "nord"
            AppThemeMode.DARK, AppThemeMode.SYSTEM ->
                if (colorScheme == SyntaxColorScheme.NORD_SILVER) "nord"
                else if (colorScheme == SyntaxColorScheme.MINIMAL_MONO) "koto-graphite"
                else "koto-graphite"
        }
        runCatching { ThemeRegistry.getInstance().setTheme(target) }
        return target
    }

    fun scopeForLanguage(language: CodeLanguage): String? = when (language) {
        CodeLanguage.PYTHON -> "source.python"
        CodeLanguage.KOTLIN, CodeLanguage.GRADLE -> "source.kotlin"
        CodeLanguage.JAVASCRIPT -> "source.js"
        CodeLanguage.TYPESCRIPT -> "source.ts"
        CodeLanguage.HTML -> "text.html.basic"
        CodeLanguage.CSS -> "source.css"
        CodeLanguage.C -> "source.c"
        CodeLanguage.CPP -> "source.cpp"
        CodeLanguage.RUST -> "source.rust"
        CodeLanguage.GO -> "source.go"
        CodeLanguage.PHP -> "source.php"
        CodeLanguage.SQL -> "source.sql"
        CodeLanguage.JSON -> "source.json"
        CodeLanguage.XML -> "text.xml"
        CodeLanguage.YAML -> "source.yaml"
        CodeLanguage.MARKDOWN -> "text.html.markdown"
        CodeLanguage.BASH -> "source.shell"
        CodeLanguage.LUA -> "source.lua"
        CodeLanguage.DOCKERFILE -> "source.dockerfile"
        CodeLanguage.JAVA, CodeLanguage.PLAIN_TEXT -> null
    }
}
