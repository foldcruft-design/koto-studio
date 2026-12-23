package com.koto.studio

import com.koto.studio.core.AppResult
import com.koto.studio.filesystem.ProjectFileOps
import org.junit.Assert.assertTrue
import org.junit.Test
import java.nio.file.Files

class ProjectFileOpsTest {
    @Test
    fun createsFolderRenamesCopiesAndMovesSafely() {
        val root = Files.createTempDirectory("koto-fops-test").toFile()
        try {
            root.resolve("a.py").writeText("print(1)")
            assertTrue(ProjectFileOps.createDirectory(root, "pkg") is AppResult.Success)
            assertTrue(ProjectFileOps.copy(root, "a.py", "b.py") is AppResult.Success)
            assertTrue(ProjectFileOps.rename(root, "b.py", "c.py") is AppResult.Success)
            assertTrue(ProjectFileOps.move(root, "c.py", "pkg") is AppResult.Success)
            assertTrue(root.resolve("pkg/c.py").readText() == "print(1)")
        } finally {
            root.deleteRecursively()
        }
    }
}
