package com.koto.studio

import com.koto.studio.packages.RequirementsParser
import org.junit.Assert.assertEquals
import org.junit.Test

class RequirementsParserTest {
    @Test
    fun parsesPinnedAndUnpinnedSpecsIgnoringCommentsAndFlags() {
        val raw = """
            # comment line
            --index-url https://pypi.org/simple
            colorama==0.4.6
            click[extra]>=8.0
            humanize ; python_version >= "3.10"
        """.trimIndent()
        val parsed = RequirementsParser.parse(raw)
        assertEquals(3, parsed.size)
        assertEquals("colorama", parsed[0].name)
        assertEquals("0.4.6", parsed[0].pinnedVersion)
        assertEquals("click", parsed[1].name)
        assertEquals("humanize", parsed[2].name)
        assertEquals("my-pkg-name", RequirementsParser.normalizeName("My_Pkg.Name"))
    }
}
