package com.koto.studio

import com.koto.studio.core.FileSafetyUtils
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.nio.file.Files

class FileSafetyUtilsTest {
    @Test
    fun rejectsTraversalAndAbsolutePaths() {
        val base = Files.createTempDirectory("koto-safe-test").toFile()
        try {
            val ok = FileSafetyUtils.resolveSafeChild(base, "src/main/Main.kt")
            assertEquals("Main.kt", ok.name)
            assertFalse(FileSafetyUtils.isValidFileName("../evil"))
            assertTrue(FileSafetyUtils.isValidFileName("Main.kt"))

            val failedTraversal = runCatching { FileSafetyUtils.resolveSafeChild(base, "../../etc/passwd") }.isFailure
            assertTrue(failedTraversal)
            val failedAbs = runCatching { FileSafetyUtils.resolveSafeChild(base, "/etc/passwd") }.isFailure
            assertTrue(failedAbs)
        } finally {
            base.deleteRecursively()
        }
    }
}
