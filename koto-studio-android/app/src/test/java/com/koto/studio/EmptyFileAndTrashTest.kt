package com.koto.studio

import com.koto.studio.core.AppResult
import com.koto.studio.domain.model.ProjectRecord
import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.domain.model.TrashItemKind
import com.koto.studio.filesystem.AutoSaveGuard
import com.koto.studio.filesystem.StandaloneFilesManager
import com.koto.studio.filesystem.TrashManager
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import java.io.File
import kotlin.io.path.createTempDirectory

class EmptyFileAndTrashTest {
    private lateinit var tempRoot: File
    private lateinit var trashManager: TrashManager
    private lateinit var standalone: StandaloneFilesManager

    @Before
    fun setUp() {
        AutoSaveGuard.resetForTest()
        tempRoot = createTempDirectory("koto_empty_trash_test").toFile()
        trashManager = TrashManager(tempRoot)
        standalone = StandaloneFilesManager(tempRoot)
    }

    @After
    fun tearDown() {
        AutoSaveGuard.resetForTest()
        tempRoot.deleteRecursively()
    }

    @Test
    fun newFilesAreStrictlyZeroBytesWithoutBoilerplate() {
        val names = listOf("script.py", "app.js", "index.html", "Main.kt", "Main.java", "style.css")
        names.forEach { name ->
            val res = standalone.createEmptyFile(relativePath = name)
            assertTrue("Failed to create $name", res is AppResult.Success)
            val file = (res as AppResult.Success).value
            assertTrue(file.exists())
            assertEquals("Expected 0 bytes for $name", 0L, file.length())
            assertEquals("Expected empty text for $name", "", file.readText(Charsets.UTF_8))
        }
    }

    @Test
    fun duplicateFileCreatesExactCopy() {
        val created = (standalone.createEmptyFile(relativePath = "main.py") as AppResult.Success).value
        created.writeText("x = 42")
        val dupRes = standalone.duplicate(standalone.rootDir, "main.py")
        assertTrue(dupRes is AppResult.Success)
        val dup = (dupRes as AppResult.Success).value
        assertEquals("main_copy1.py", dup.name)
        assertEquals("x = 42", dup.readText(Charsets.UTF_8))
    }

    @Test
    fun fileMoveToTrashAndRestoreWorksAndGuardsAutoSave() {
        val file = (standalone.createEmptyFile(relativePath = "todo.py") as AppResult.Success).value
        file.writeText("print('ok')")

        val trashed = trashManager.moveFileOrDirToTrash(file)
        assertTrue(trashed is AppResult.Success)
        val item = (trashed as AppResult.Success).value

        assertFalse(file.exists())
        assertTrue(AutoSaveGuard.isBlocked(file.absolutePath))
        assertEquals(TrashItemKind.FILE, item.kind)
        assertEquals(1, trashManager.listItems().size)

        val restored = trashManager.restoreItem(item.id)
        assertTrue(restored is AppResult.Success)
        assertTrue(file.exists())
        assertFalse(AutoSaveGuard.isBlocked(file.absolutePath))
        assertEquals("print('ok')", file.readText(Charsets.UTF_8))
        assertEquals(0, trashManager.listItems().size)
    }

    @Test
    fun projectMoveToTrashAndPermanentDeleteWork() {
        val projectDir = File(tempRoot, "projects/p1").apply { mkdirs() }
        File(projectDir, "main.py").writeText("a = 1")
        File(projectDir, "utils.py").writeText("b = 2")
        val record = ProjectRecord(
            id = "p1",
            name = "Demo",
            language = "Python",
            locationUri = projectDir.absolutePath,
            modifiedAtMillis = System.currentTimeMillis(),
            templateType = ProjectTemplateType.PYTHON
        )

        val trashed = trashManager.moveProjectToTrash(record)
        assertTrue(trashed is AppResult.Success)
        val item = (trashed as AppResult.Success).value
        assertEquals(TrashItemKind.PROJECT, item.kind)
        assertEquals(2, item.fileCount)
        assertFalse(projectDir.exists())
        assertTrue(AutoSaveGuard.isBlocked(File(projectDir, "main.py").absolutePath))

        val restoredRec = trashManager.restoreProjectRecord(item)
        assertEquals("p1", restoredRec.id)
        assertEquals("Demo", restoredRec.name)

        trashManager.deletePermanently(item.id)
        assertEquals(0, trashManager.listItems().size)
    }
}
