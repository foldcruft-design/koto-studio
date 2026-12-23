package com.koto.studio

import com.koto.studio.domain.model.FileNode
import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.runtime.EntryFileSelector
import org.junit.Assert.assertEquals
import org.junit.Test

class EntryFileSelectorTest {
    @Test
    fun selectsMainPyForPythonAndIndexHtmlForWeb() {
        val pyFiles = listOf(
            FileNode("1", "README.md", "README.md", false, 10, 0),
            FileNode("2", "main.py", "main.py", false, 20, 0)
        )
        assertEquals("main.py", EntryFileSelector.selectBestEntry(pyFiles, ProjectTemplateType.PYTHON)?.name)

        val webFiles = listOf(
            FileNode("1", "styles.css", "styles.css", false, 10, 0),
            FileNode("2", "index.html", "index.html", false, 20, 0)
        )
        assertEquals("index.html", EntryFileSelector.selectBestEntry(webFiles, ProjectTemplateType.WEB)?.name)
    }
}
