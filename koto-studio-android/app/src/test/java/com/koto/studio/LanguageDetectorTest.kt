package com.koto.studio

import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.editor.LanguageDetector
import org.junit.Assert.assertEquals
import org.junit.Test

class LanguageDetectorTest {
    @Test
    fun detectsAllRequiredLanguages() {
        assertEquals(CodeLanguage.KOTLIN, LanguageDetector.detectFromFileName("Main.kt"))
        assertEquals(CodeLanguage.KOTLIN, LanguageDetector.detectFromFileName("build.gradle.kts"))
        assertEquals(CodeLanguage.JAVA, LanguageDetector.detectFromFileName("App.java"))
        assertEquals(CodeLanguage.PYTHON, LanguageDetector.detectFromFileName("main.py"))
        assertEquals(CodeLanguage.JAVASCRIPT, LanguageDetector.detectFromFileName("index.js"))
        assertEquals(CodeLanguage.TYPESCRIPT, LanguageDetector.detectFromFileName("app.tsx"))
        assertEquals(CodeLanguage.HTML, LanguageDetector.detectFromFileName("index.html"))
        assertEquals(CodeLanguage.CSS, LanguageDetector.detectFromFileName("styles.css"))
        assertEquals(CodeLanguage.C, LanguageDetector.detectFromFileName("util.c"))
        assertEquals(CodeLanguage.CPP, LanguageDetector.detectFromFileName("main.cpp"))
        assertEquals(CodeLanguage.RUST, LanguageDetector.detectFromFileName("lib.rs"))
        assertEquals(CodeLanguage.GO, LanguageDetector.detectFromFileName("main.go"))
        assertEquals(CodeLanguage.PHP, LanguageDetector.detectFromFileName("index.php"))
        assertEquals(CodeLanguage.SQL, LanguageDetector.detectFromFileName("schema.sql"))
        assertEquals(CodeLanguage.JSON, LanguageDetector.detectFromFileName("data.json"))
        assertEquals(CodeLanguage.XML, LanguageDetector.detectFromFileName("AndroidManifest.xml"))
        assertEquals(CodeLanguage.YAML, LanguageDetector.detectFromFileName("build.yml"))
        assertEquals(CodeLanguage.MARKDOWN, LanguageDetector.detectFromFileName("README.md"))
        assertEquals(CodeLanguage.GRADLE, LanguageDetector.detectFromFileName("build.gradle"))
        assertEquals(CodeLanguage.BASH, LanguageDetector.detectFromFileName("deploy.sh"))
    }
}
