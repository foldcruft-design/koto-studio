package com.koto.studio.runtime

import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.RuntimeKind

/**
 * Splits every language capability into 3 independent axes:
 * Editing, Analysis & Diagnostics, and Execution.
 * Keeps runtime support completely honest — never pretends an unsupported compiler exists.
 */
data class LanguageCapabilities(
    val language: CodeLanguage,
    val displayName: String,
    val editingSupported: Boolean,
    val editingDetails: String,
    val analysisSupported: Boolean,
    val analysisDetails: String,
    val executionSupported: Boolean,
    val executionKind: RuntimeKind,
    val runtimeVersionLabel: String,
    val limitationNote: String
)

object LanguageProviderRegistry {
    private val providers: List<LanguageCapabilities> = listOf(
        LanguageCapabilities(
            language = CodeLanguage.PYTHON,
            displayName = "Python",
            editingSupported = true,
            editingDetails = "Подсветка TextMate, отступы, поиск, комментарии, автосохранение",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок, трассировка ошибок CPython при запуске",
            executionSupported = true,
            executionKind = RuntimeKind.PYTHON_CHAQUOPY,
            runtimeVersionLabel = "CPython 3.12 (Chaquopy 17.2)",
            limitationNote = "Работают pure-Python пакеты и встроенные requests/rich/sympy. Tk/GUI-модули (tkinter) не запускаются как окна; для базового turtle доступен Turtle Canvas."
        ),
        LanguageCapabilities(
            language = CodeLanguage.HTML,
            displayName = "HTML",
            editingSupported = true,
            editingDetails = "Подсветка TextMate, теги, комментарии, автозакрытие скобок",
            analysisSupported = true,
            analysisDetails = "Проверка парности тегов и вложенности",
            executionSupported = true,
            executionKind = RuntimeKind.WEB_PREVIEW,
            runtimeVersionLabel = "Android WebView Preview",
            limitationNote = "Изолированный локальный предпросмотр без доступа к файлам вне проекта."
        ),
        LanguageCapabilities(
            language = CodeLanguage.CSS,
            displayName = "CSS",
            editingSupported = true,
            editingDetails = "Подсветка TextMate, свойства и селекторы",
            analysisSupported = true,
            analysisDetails = "Проверка парности скобок",
            executionSupported = true,
            executionKind = RuntimeKind.WEB_PREVIEW,
            runtimeVersionLabel = "Android WebView Preview",
            limitationNote = "Рендерится вместе с HTML-страницей проекта."
        ),
        LanguageCapabilities(
            language = CodeLanguage.JAVASCRIPT,
            displayName = "JavaScript",
            editingSupported = true,
            editingDetails = "Подсветка TextMate, шаблонные строки, комментарии",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок и консоль WebView",
            executionSupported = true,
            executionKind = RuntimeKind.WEB_PREVIEW,
            runtimeVersionLabel = "WebView JS Engine (браузерный)",
            limitationNote = "Node.js CLI и npm не встроены в APK; выполняется браузерный JavaScript в предпросмотре."
        ),
        LanguageCapabilities(
            language = CodeLanguage.TYPESCRIPT,
            displayName = "TypeScript",
            editingSupported = true,
            editingDetails = "Подсветка TextMate и навигация по файлам",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "Компилятор tsc и Node.js отсутствуют в APK. Выполняйте сборку на ПК или в CI."
        ),
        LanguageCapabilities(
            language = CodeLanguage.KOTLIN,
            displayName = "Kotlin",
            editingSupported = true,
            editingDetails = "Подсветка TextMate, автоотступы, комментарии",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "Компилятор kotlinc и ART/DEX toolchain недоступны внутри APK. Собирайте через Gradle / GitHub Actions."
        ),
        LanguageCapabilities(
            language = CodeLanguage.JAVA,
            displayName = "Java",
            editingSupported = true,
            editingDetails = "Sora JavaLanguage с подсветкой и автоотступами",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "JDK (javac/d8) не встроен в APK. Собирайте через Gradle / CI."
        ),
        LanguageCapabilities(
            language = CodeLanguage.C,
            displayName = "C",
            editingSupported = true,
            editingDetails = "Подсветка TextMate и препроцессор",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "Компилятор Clang/NDK не встроен в APK."
        ),
        LanguageCapabilities(
            language = CodeLanguage.CPP,
            displayName = "C++",
            editingSupported = true,
            editingDetails = "Подсветка TextMate, C++20 ключевые слова",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "Компилятор Clang++/LLVM ARM64 не встроен в APK."
        ),
        LanguageCapabilities(
            language = CodeLanguage.RUST,
            displayName = "Rust",
            editingSupported = true,
            editingDetails = "Подсветка TextMate и атрибутов",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "Инструментарий cargo/rustc не встроен в APK."
        ),
        LanguageCapabilities(
            language = CodeLanguage.GO,
            displayName = "Go",
            editingSupported = true,
            editingDetails = "Подсветка TextMate и raw-строк",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "Компилятор Go для ARM64 не встроен в APK."
        ),
        LanguageCapabilities(
            language = CodeLanguage.LUA,
            displayName = "Lua",
            editingSupported = true,
            editingDetails = "Подсветка TextMate, комментарии --",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "Интерпретатор Lua не встроен в текущую версию APK."
        ),
        LanguageCapabilities(
            language = CodeLanguage.SQL,
            displayName = "SQL",
            editingSupported = true,
            editingDetails = "Подсветка TextMate для DDL/DML",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Редактирование",
            limitationNote = "Выполняйте SQL-запросы во внешней СУБД."
        ),
        LanguageCapabilities(
            language = CodeLanguage.BASH,
            displayName = "Shell",
            editingSupported = true,
            editingDetails = "Подсветка TextMate, переменные окружения",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "Выполнение произвольных shell-скриптов ограничено песочницей Android."
        ),
        LanguageCapabilities(
            language = CodeLanguage.JSON,
            displayName = "JSON",
            editingSupported = true,
            editingDetails = "Подсветка TextMate для ключей и значений",
            analysisSupported = true,
            analysisDetails = "Строгая валидация синтаксиса JSON",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Данные",
            limitationNote = "Формат данных; исполнение не требуется."
        ),
        LanguageCapabilities(
            language = CodeLanguage.XML,
            displayName = "XML / SVG",
            editingSupported = true,
            editingDetails = "Подсветка TextMate для тегов и атрибутов",
            analysisSupported = true,
            analysisDetails = "Проверка вложенности тегов",
            executionSupported = true,
            executionKind = RuntimeKind.WEB_PREVIEW,
            runtimeVersionLabel = "SVG Preview (WebView)",
            limitationNote = "Файлы .svg открываются в предпросмотре; XML-конфиги только редактируются."
        ),
        LanguageCapabilities(
            language = CodeLanguage.YAML,
            displayName = "YAML",
            editingSupported = true,
            editingDetails = "Подсветка TextMate и отступы",
            analysisSupported = true,
            analysisDetails = "Проверка запрещённой табуляции в отступах",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Конфигурация",
            limitationNote = "Формат конфигурации; исполнение не требуется."
        ),
        LanguageCapabilities(
            language = CodeLanguage.MARKDOWN,
            displayName = "Markdown",
            editingSupported = true,
            editingDetails = "Подсветка заголовков, кода и ссылок",
            analysisSupported = false,
            analysisDetails = "Свободная разметка",
            executionSupported = true,
            executionKind = RuntimeKind.WEB_PREVIEW,
            runtimeVersionLabel = "Встроенный предпросмотр Markdown",
            limitationNote = "Отображается в разделе «Предпросмотр»."
        ),
        LanguageCapabilities(
            language = CodeLanguage.DOCKERFILE,
            displayName = "Dockerfile",
            editingSupported = true,
            editingDetails = "Подсветка TextMate инструкций FROM/RUN/COPY/CMD",
            analysisSupported = true,
            analysisDetails = "Базовая проверка строк и скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Конфигурация",
            limitationNote = "Docker daemon недоступен внутри Android."
        ),
        LanguageCapabilities(
            language = CodeLanguage.PHP,
            displayName = "PHP",
            editingSupported = true,
            editingDetails = "Подсветка TextMate",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Не встроен",
            limitationNote = "PHP CLI для ARM64 не встроен в APK."
        ),
        LanguageCapabilities(
            language = CodeLanguage.GRADLE,
            displayName = "Gradle",
            editingSupported = true,
            editingDetails = "Подсветка синтаксиса скриптов сборки",
            analysisSupported = true,
            analysisDetails = "Проверка баланса скобок",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Сборка на ПК / CI",
            limitationNote = "Используйте GitHub Actions или ПК с JDK для Gradle."
        ),
        LanguageCapabilities(
            language = CodeLanguage.PLAIN_TEXT,
            displayName = "Plain Text",
            editingSupported = true,
            editingDetails = "Быстрое редактирование без подсветки",
            analysisSupported = false,
            analysisDetails = "Нет анализа для обычного текста",
            executionSupported = false,
            executionKind = RuntimeKind.UNAVAILABLE,
            runtimeVersionLabel = "Текст",
            limitationNote = "Не исполняемый файл."
        )
    )

    fun all(): List<LanguageCapabilities> = providers

    fun forLanguage(language: CodeLanguage): LanguageCapabilities =
        providers.firstOrNull { it.language == language } ?: providers.last()

    fun detectPrimaryLanguages(fileNames: List<String>, maxCount: Int = 3): List<CodeLanguage> {
        val counts = mutableMapOf<CodeLanguage, Int>()
        fileNames.forEach { name ->
            val lang = com.koto.studio.editor.LanguageDetector.detectFromFileName(name)
            if (lang != CodeLanguage.PLAIN_TEXT) {
                counts[lang] = (counts[lang] ?: 0) + 1
            }
        }
        return counts.entries
            .sortedByDescending { it.value }
            .take(maxCount)
            .map { it.key }
    }
}
