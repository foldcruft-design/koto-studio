package com.koto.studio.packages

data class RequirementSpec(
    val name: String,
    val pinnedVersion: String? = null,
    val rawLine: String
)

/**
 * Parses standard requirements.txt lines, ignoring comments, blank lines, and pip flags.
 */
object RequirementsParser {
    private val SPEC_REGEX = Regex("^([A-Za-z0-9][A-Za-z0-9._-]*)(?:\\[[^]]*])?(?:==([A-Za-z0-9._+-]+)|[<>!=~]=?.*)?$")

    fun parse(content: String): List<RequirementSpec> =
        content.lineSequence()
            .map { it.substringBefore('#').trim() }
            .filter { it.isNotEmpty() && !it.startsWith("-") }
            .mapNotNull { line -> parseSingle(line) }
            .toList()

    fun parseSingle(raw: String): RequirementSpec? {
        val clean = raw.substringBefore(';').trim()
        if (clean.isEmpty()) return null
        val match = SPEC_REGEX.matchEntire(clean) ?: return null
        val name = match.groupValues[1].trim()
        val pinned = match.groupValues.getOrNull(2)?.takeIf { it.isNotBlank() }
        return RequirementSpec(name = name, pinnedVersion = pinned, rawLine = raw)
    }

    fun normalizeName(name: String): String =
        name.trim().lowercase().replace(Regex("[-_.]+"), "-")
}
