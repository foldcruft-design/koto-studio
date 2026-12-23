package com.koto.studio.integration

import kotlinx.coroutines.flow.Flow

/**
 * Architectural contracts for future AI model integrations (cloud APIs, local GGUF, agents).
 * No active AI calls or fake buttons are surfaced in Koto Studio 0.1.
 */
data class AiRequest(
    val prompt: String,
    val modelId: String,
    val contextFiles: List<String> = emptyList(),
    val maxTokens: Int = 2048
)

data class AiResponse(
    val text: String,
    val modelId: String,
    val tokensUsed: Int? = null,
    val patches: List<CodePatch> = emptyList()
)

interface AiProvider {
    val providerId: String
    val supportsStreaming: Boolean
    suspend fun complete(request: AiRequest): AiResponse
    fun stream(request: AiRequest): Flow<String>
}

interface CodeContextProvider {
    suspend fun buildContext(activeFilePath: String, selection: String?): String
}

interface ProjectIndexer {
    suspend fun indexProject(projectId: String)
    suspend fun querySymbols(query: String): List<String>
}

sealed interface FileOperation {
    data class Create(val relativePath: String, val content: String) : FileOperation
    data class Replace(val relativePath: String, val updatedContent: String) : FileOperation
    data class Delete(val relativePath: String) : FileOperation
}

data class CodePatch(
    val relativePath: String,
    val originalContent: String,
    val patchedContent: String,
    val summary: String
)

interface DiffEngine {
    fun unifiedDiff(original: String, updated: String, filePath: String): String
    fun applyPatch(original: String, patch: CodePatch): String
}

interface ToolRegistry {
    fun listToolNames(): List<String>
    suspend fun execute(name: String, arguments: Map<String, String>): String
}

interface TaskExecutor {
    suspend fun executeOperations(operations: List<FileOperation>): Boolean
}
