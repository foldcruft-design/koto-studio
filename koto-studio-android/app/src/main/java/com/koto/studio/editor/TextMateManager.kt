package com.koto.studio.editor

import android.content.Context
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
 */
object TextMateManager {
    @Volatile
    private var initialized = false

    val isReady: Boolean get() = initialized

    @Synchronized
    fun ensureInitialized(context: Context) {
        if (initialized) return
        runCatching {
            val appAssets = context.applicationContext.assets
            FileProviderRegistry.getInstance().addFileProvider(AssetsFileResolver(appAssets))
            val themeRegistry = ThemeRegistry.getInstance()
            loadThemeAsset(themeRegistry, "koto-graphite", true)
            loadThemeAsset(themeRegistry, "koto-amoled", true)
            loadThemeAsset(themeRegistry, "nord", true)
            loadThemeAsset(themeRegistry, "koto-silver", false)
            themeRegistry.setTheme("koto-graphite")
            GrammarRegistry.getInstance().loadGrammars("textmate/languages.json")
            initialized = true
        }
    }

    private fun loadThemeAsset(registry: ThemeRegistry, name: String, isDark: Boolean) {
        val path = "textmate/themes/$name.json"
        val stream = FileProviderRegistry.getInstance().tryGetInputStream(path) ?: return
        registry.loadTheme(
            ThemeModel(
                IThemeSource.fromInputStream(stream, path, null),
                name
            ).apply {
                this.isDark = isDark
            }
        )
    }

    fun selectTheme(themeMode: AppThemeMode, colorScheme: SyntaxColorScheme): String {
        val target = when (themeMode) {
            AppThemeMode.LIGHT -> "koto-silver"
            AppThemeMode.AMOLED -> "koto-amoled"
            AppThemeMode.NORD -> "nord"
            AppThemeMode.DARK -> if (colorScheme == SyntaxColorScheme.NORD_SILVER) "nord" else "koto-graphite"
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
        CodeLanguage.JAVA, CodeLanguage.PLAIN_TEXT -> null
    }
}
