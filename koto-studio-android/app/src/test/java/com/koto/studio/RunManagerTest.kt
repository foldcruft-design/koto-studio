package com.koto.studio

import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.RuntimeKind
import com.koto.studio.python.PythonRuntimeManager
import com.koto.studio.runtime.RunManager
import io.mockk.mockk
import org.junit.Assert.assertEquals
import org.junit.Test

class RunManagerTest {
    @Test
    fun routesRuntimesAndParsesQuotedArguments() {
        val manager = RunManager(mockk<PythonRuntimeManager>(relaxed = true))
        assertEquals(RuntimeKind.PYTHON_CHAQUOPY, manager.resolveRuntime(CodeLanguage.PYTHON))
        assertEquals(RuntimeKind.WEB_PREVIEW, manager.resolveRuntime(CodeLanguage.HTML))
        assertEquals(RuntimeKind.UNAVAILABLE, manager.resolveRuntime(CodeLanguage.KOTLIN))

        val args = manager.parseArguments("--name \"Koto Studio\" 'one two' 42")
        assertEquals(listOf("--name", "Koto Studio", "one two", "42"), args)
    }
}
