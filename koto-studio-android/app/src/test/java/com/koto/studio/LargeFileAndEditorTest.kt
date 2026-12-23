package com.koto.studio

import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.editor.BracketMatcher
import com.koto.studio.editor.CommentToggler
import com.koto.studio.editor.LargeFileReader
import com.koto.studio.editor.UndoRedoStack
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.nio.file.Files

class LargeFileAndEditorTest {
    @Test
    fun readsLargeFileAndSupportsUndoBracketComment() {
        val temp = Files.createTempFile("koto-large", ".kt").toFile()
        try {
            val content = (1..5000).joinToString("\n") { "val line$it = $it" }
            temp.writeText(content)
            val loaded = LargeFileReader.readSafely(temp)
            assertEquals(5000, loaded.lineCount)
            assertTrue(!loaded.isTruncated)

            val window = LargeFileReader.readLineWindow(loaded.text, 100, 10)
            assertEquals(10, window.size)

            val stack = UndoRedoStack()
            stack.pushSnapshot("v1")
            assertEquals("v1", stack.undo("v2"))
            assertEquals("v2", stack.redo("v1"))

            val commented = CommentToggler.toggleLines("val x = 1", 1, 1, CodeLanguage.KOTLIN)
            assertEquals("// val x = 1", commented)

            val match = BracketMatcher.findMatchingBracket("fun a() { return 1 }", 8)
            assertNotNull(match)
        } finally {
            temp.delete()
        }
    }
}
