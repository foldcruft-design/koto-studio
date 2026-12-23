package com.koto.studio.preview

import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

const val KOTO_TURTLE_PREFIX = "__KOTO_TURTLE__:"

@Serializable
data class TurtleCommand(
    val op: String,
    val x1: Float = 0f,
    val y1: Float = 0f,
    val x2: Float = 0f,
    val y2: Float = 0f,
    val heading: Float = 0f,
    val color: String = "#79B8FF",
    val width: Float = 2f,
    val radius: Float = 0f,
    val points: List<Float> = emptyList(),
    val text: String = ""
)

object TurtleCommandParser {
    private val json = Json { ignoreUnknownKeys = true }

    fun parseLine(line: String): TurtleCommand? {
        if (!line.startsWith(KOTO_TURTLE_PREFIX)) return null
        val payload = line.removePrefix(KOTO_TURTLE_PREFIX).trim()
        return runCatching {
            json.decodeFromString<TurtleCommand>(payload)
        }.getOrNull()
    }
}
