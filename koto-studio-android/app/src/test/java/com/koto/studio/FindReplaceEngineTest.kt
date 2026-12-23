package com.koto.studio

import com.koto.studio.domain.model.FindOptions
import com.koto.studio.editor.FindReplaceEngine
import org.junit.Assert.assertEquals
import org.junit.Test

class FindReplaceEngineTest {
    @Test
    fun findsAndReplacesWholeWords() {
        val source = "val foo = 1\nval foobar = 2\nprintln(foo)"
        val matches = FindReplaceEngine.findAll(source, FindOptions(query = "foo", wholeWord = true))
        assertEquals(2, matches.size)

        val (updated, count) = FindReplaceEngine.replaceAll(
            source,
            FindOptions(query = "foo", replacement = "bar", wholeWord = true)
        )
        assertEquals(2, count)
        assertEquals("val bar = 1\nval foobar = 2\nprintln(bar)", updated)
    }
}
