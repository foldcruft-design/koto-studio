"""Generates Koto Studio 2.0 unit tests for polyglot core, run configs, stdlib, binary detection, companion bridge, git, and turtle parser."""

from typing import Dict


def get_v2_tests_files() -> Dict[str, str]:
    test = "app/src/test/java/com/koto/studio"
    return {
        f"{test}/KotoStudio2CoreTest.kt": """package com.koto.studio

import com.koto.studio.core.AppResult
import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.domain.model.ProjectTemplateType
import com.koto.studio.domain.model.RuntimeKind
import com.koto.studio.editor.LanguageDetector
import com.koto.studio.git.GitFileStatusKind
import com.koto.studio.git.GitWorkspaceManager
import com.koto.studio.integration.companion.LocalCompanionWorkspaceService
import com.koto.studio.packages.StdlibClassifier
import com.koto.studio.preview.BinaryFileDetector
import com.koto.studio.preview.KOTO_TURTLE_PREFIX
import com.koto.studio.preview.PreviewKind
import com.koto.studio.preview.TurtleCommandParser
import com.koto.studio.projects.ProjectTemplates
import com.koto.studio.runtime.LanguageProviderRegistry
import com.koto.studio.runtime.RunConfigurationStore
import com.koto.studio.runtime.RunConfigurationV2
import com.koto.studio.runtime.RunTargetMode
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.nio.file.Files

class KotoStudio2CoreTest {

    @Test
    fun emptyProjectTemplateCreatesZeroFiles() {
        val files = ProjectTemplates.generateFiles(ProjectTemplateType.EMPTY, "MyApp")
        assertTrue(files.isEmpty())
    }

    @Test
    fun languageDetectorHandlesDockerfileAndLua() {
        assertEquals(CodeLanguage.DOCKERFILE, LanguageDetector.detectFromFileName("Dockerfile"))
        assertEquals(CodeLanguage.DOCKERFILE, LanguageDetector.detectFromFileName("app.dockerfile"))
        assertEquals(CodeLanguage.DOCKERFILE, LanguageDetector.detectFromFileName("dockerfile.prod"))
        assertEquals(CodeLanguage.LUA, LanguageDetector.detectFromFileName("init.lua"))
        assertEquals(CodeLanguage.PYTHON, LanguageDetector.detectFromFileName("main.py"))
        assertEquals(CodeLanguage.KOTLIN, LanguageDetector.detectFromFileName("App.kt"))
        assertEquals(CodeLanguage.HTML, LanguageDetector.detectFromFileName("index.html"))
        assertEquals(CodeLanguage.JSON, LanguageDetector.detectFromFileName("config.json"))
    }

    @Test
    fun languageProviderRegistryReportsHonestThreeAxisCapabilities() {
        val py = LanguageProviderRegistry.forLanguage(CodeLanguage.PYTHON)
        assertTrue(py.editingSupported)
        assertTrue(py.analysisSupported)
        assertTrue(py.executionSupported)
        assertEquals(RuntimeKind.PYTHON_CHAQUOPY, py.executionKind)

        val html = LanguageProviderRegistry.forLanguage(CodeLanguage.HTML)
        assertTrue(html.executionSupported)
        assertEquals(RuntimeKind.WEB_PREVIEW, html.executionKind)

        listOf(CodeLanguage.KOTLIN, CodeLanguage.CPP, CodeLanguage.RUST, CodeLanguage.LUA).forEach { lang ->
            val cap = LanguageProviderRegistry.forLanguage(lang)
            assertTrue(cap.editingSupported)
            assertFalse("${lang.name} must not pretend to have an embedded compiler", cap.executionSupported)
            assertEquals(RuntimeKind.UNAVAILABLE, cap.executionKind)
        }

        val detected = LanguageProviderRegistry.detectPrimaryLanguages(
            listOf("a.py", "b.py", "c.py", "index.html", "style.css", "README.md", "notes.txt"),
            maxCount = 2
        )
        assertEquals(listOf(CodeLanguage.PYTHON, CodeLanguage.HTML), detected)
    }

    @Test
    fun stdlibClassifierCatchesTurtleTkinterAndBuiltins() {
        val turtle = StdlibClassifier.classify("turtle")
        assertNotNull(turtle)
        assertTrue(turtle!!.requiresTkGui)
        assertTrue(turtle.hasTurtleCanvasShim)

        val tkinter = StdlibClassifier.classify("tkinter")
        assertNotNull(tkinter)
        assertTrue(tkinter!!.requiresTkGui)
        assertFalse(tkinter.hasTurtleCanvasShim)

        assertNotNull(StdlibClassifier.classify("math"))
        assertNull(StdlibClassifier.classify("requests"))
    }

    @Test
    fun runConfigurationStorePersistsAndResolvesEntries() {
        val dir = Files.createTempDirectory("koto-run-cfg").toFile()
        try {
            val store = RunConfigurationStore()
            val cfg = RunConfigurationV2(
                id = "cfg-1",
                name = "Run CLI",
                mode = RunTargetMode.ENTRY_FILE,
                entryRelativePath = "src/main.py",
                arguments = "--debug",
                envVars = mapOf("MODE" to "dev", "TOKEN" to "abc=123")
            )
            store.upsert(dir, cfg)
            val loaded = store.load(dir)
            assertEquals(1, loaded.size)
            assertEquals("Run CLI", loaded.first().name)
            assertEquals("src/main.py", store.resolveEffectiveEntry(loaded.first(), "other.py"))

            val currentMode = cfg.copy(id = "cfg-2", mode = RunTargetMode.CURRENT_FILE)
            assertEquals("active.py", store.resolveEffectiveEntry(currentMode, "active.py"))

            val parsed = store.parseEnvVars("# comment\\nFOO=bar\\nEQ=a=b\\ninvalid\\n")
            assertEquals(mapOf("FOO" to "bar", "EQ" to "a=b"), parsed)

            val afterDelete = store.delete(dir, "cfg-1")
            assertTrue(afterDelete.isEmpty())
        } finally {
            dir.deleteRecursively()
        }
    }

    @Test
    fun binaryFileDetectorIdentifiesBinaryAndPreviewKinds() {
        assertTrue(BinaryFileDetector.isBinaryExtension("photo.png"))
        assertTrue(BinaryFileDetector.isBinaryExtension("release.apk"))
        assertTrue(BinaryFileDetector.isBinaryExtension("archive.zip"))
        assertFalse(BinaryFileDetector.isBinaryExtension("main.py"))

        assertTrue(BinaryFileDetector.isBinaryBytes(byteArrayOf(0x41, 0x00, 0x42)))
        assertFalse(BinaryFileDetector.isBinaryBytes("print('hello')".toByteArray(Charsets.UTF_8)))

        assertEquals(PreviewKind.HTML, BinaryFileDetector.previewKindForFileName("index.html"))
        assertEquals(PreviewKind.MARKDOWN, BinaryFileDetector.previewKindForFileName("README.md"))
        assertEquals(PreviewKind.IMAGE, BinaryFileDetector.previewKindForFileName("icon.webp"))
        assertEquals(PreviewKind.SVG, BinaryFileDetector.previewKindForFileName("logo.svg"))
        assertEquals(PreviewKind.NONE, BinaryFileDetector.previewKindForFileName("main.py"))
    }

    @Test
    fun companionBridgeRequiresConfirmationAndSupportsUndo() {
        val dir = Files.createTempDirectory("koto-companion").toFile()
        try {
            val file = File(dir, "main.py")
            file.writeText("x = 1\\n", Charsets.UTF_8)

            val service = LocalCompanionWorkspaceService()
            val summary = service.analyzeStructure("Demo", dir)
            assertEquals(1, summary.totalFiles)
            assertEquals(listOf("main.py"), summary.keyEntryFiles)

            val propResult = service.proposePatch(dir, "main.py", "x = 2\\n", "Update x")
            assertTrue(propResult is AppResult.Success)
            val proposal = (propResult as AppResult.Success).value
            assertTrue(proposal.unifiedDiff.contains("-x = 1"))
            assertTrue(proposal.unifiedDiff.contains("+x = 2"))

            val denied = service.applyConfirmedPatch(dir, proposal, userConfirmed = false)
            assertTrue(denied is AppResult.Failure)
            assertEquals("x = 1\\n", file.readText(Charsets.UTF_8))

            val applied = service.applyConfirmedPatch(dir, proposal, userConfirmed = true)
            assertTrue(applied is AppResult.Success)
            assertEquals("x = 2\\n", file.readText(Charsets.UTF_8))

            val undone = service.undoLastPatch(dir)
            assertTrue(undone is AppResult.Success)
            assertEquals("x = 1\\n", file.readText(Charsets.UTF_8))
        } finally {
            dir.deleteRecursively()
        }
    }

    @Test
    fun gitWorkspaceManagerTracksStatusBranchesCommitsAndArchiveUrls() {
        val dir = Files.createTempDirectory("koto-git").toFile()
        try {
            val git = GitWorkspaceManager()
            assertTrue(git.initRepository(dir, "main") is AppResult.Success)
            assertTrue(git.isInitialized(dir))

            File(dir, "app.py").writeText("print(1)\\n", Charsets.UTF_8)
            val status1 = git.getStatus(dir)
            assertTrue(status1.changes.any { it.relativePath == "app.py" && it.kind == GitFileStatusKind.UNTRACKED })

            assertTrue(git.stageAll(dir) is AppResult.Success)
            val commitRes = git.commit(dir, "Initial commit", "Tester")
            assertTrue(commitRes is AppResult.Success)

            val statusClean = git.getStatus(dir)
            assertTrue(statusClean.changes.isEmpty())
            assertEquals(1, statusClean.commits.size)

            assertTrue(git.createBranch(dir, "feature/ui") is AppResult.Success)
            assertEquals("feature/ui", git.getStatus(dir).branch)
            assertTrue(git.switchBranch(dir, "main") is AppResult.Success)
            assertEquals("main", git.getStatus(dir).branch)

            val gh = git.resolveArchiveDownload("https://github.com/octocat/hello-world.git")
            assertNotNull(gh)
            assertTrue(gh!!.first.contains("api.github.com/repos/octocat/hello-world/zipball"))

            val gl = git.resolveArchiveDownload("https://gitlab.com/group/sub/project")
            assertNotNull(gl)
            assertTrue(gl!!.first.contains("gitlab.com/group/sub/project/-/archive/main/"))

            assertNull(git.resolveArchiveDownload("git@github.com:octocat/hello-world.git"))
            assertNull(git.resolveArchiveDownload("https://example.com/repo.git"))
        } finally {
            dir.deleteRecursively()
        }
    }

    @Test
    fun turtleCommandParserParsesPrefixedJsonAndIgnoresNormalStdout() {
        assertNull(TurtleCommandParser.parseLine("hello world"))
        val cmd = TurtleCommandParser.parseLine(
            "${KOTO_TURTLE_PREFIX}{\\"op\\":\\"line\\",\\"x1\\":0,\\"y1\\":0,\\"x2\\":50,\\"y2\\":25,\\"color\\":\\"#58A6FF\\",\\"width\\":3}"
        )
        assertNotNull(cmd)
        assertEquals("line", cmd!!.op)
        assertEquals(50f, cmd.x2, 0.001f)
        assertEquals(25f, cmd.y2, 0.001f)
        assertEquals("#58A6FF", cmd.color)
        assertEquals(3f, cmd.width, 0.001f)
    }
}
""",
    }
