package com.koto.studio

import com.koto.studio.diagnostics.DiagnosticsEngine
import com.koto.studio.domain.model.CodeLanguage
import org.junit.Assert.assertTrue
import org.junit.Test

class DiagnosticsEngineTest {
    @Test
    fun reportsRealJsonAndBracketErrors() {
        val badJson = DiagnosticsEngine.analyze("bad.json", "bad.json", CodeLanguage.JSON, "{ broken ")
        assertTrue(badJson.isNotEmpty())

        val goodJson = DiagnosticsEngine.analyze("ok.json", "ok.json", CodeLanguage.JSON, "{\"ok\": true}")
        assertTrue(goodJson.isEmpty())

        val badKotlin = DiagnosticsEngine.analyze("Main.kt", "Main.kt", CodeLanguage.KOTLIN, "fun main() {")
        assertTrue(badKotlin.isNotEmpty())

        val badYaml = DiagnosticsEngine.analyze("ci.yml", "ci.yml", CodeLanguage.YAML, "\tkey: value")
        assertTrue(badYaml.isNotEmpty())
    }
}
