package com.koto.studio

import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.projects.ProjectTemplates
import org.junit.Assert.assertTrue
import org.junit.Test

class ProjectTemplatesTest {
    @Test
    fun emptyTemplateCreatesZeroFilesAndOptionalTemplatesCreateFiles() {
        ProjectTemplateType.entries.forEach { template ->
            val files = ProjectTemplates.generateFiles(template, "DemoApp")
            if (template == ProjectTemplateType.EMPTY) {
                assertTrue("EMPTY template must not generate boilerplate files", files.isEmpty())
            } else {
                assertTrue("Template ${template.name} should create files", files.isNotEmpty())
                assertTrue("Template ${template.name} should include README.md", files.containsKey("README.md"))
            }
        }
    }
}
