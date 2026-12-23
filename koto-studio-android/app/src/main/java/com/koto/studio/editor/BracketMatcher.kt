package com.koto.studio.editor

object BracketMatcher {
    private val PAIRS = mapOf('(' to ')', '{' to '}', '[' to ']')
    private val REVERSE = PAIRS.entries.associate { (k, v) -> v to k }

    fun findMatchingBracket(text: String, cursorIndex: Int): Pair<Int, Int>? {
        if (text.isEmpty()) return null
        val checkIndex = when {
            cursorIndex in text.indices && (text[cursorIndex] in PAIRS || text[cursorIndex] in REVERSE) -> cursorIndex
            cursorIndex - 1 in text.indices && (text[cursorIndex - 1] in PAIRS || text[cursorIndex - 1] in REVERSE) -> cursorIndex - 1
            else -> return null
        }
        val ch = text[checkIndex]
        if (ch in PAIRS) {
            val close = PAIRS.getValue(ch)
            var depth = 0
            for (i in checkIndex until text.length) {
                when (text[i]) {
                    ch -> depth++
                    close -> {
                        depth--
                        if (depth == 0) return checkIndex to i
                    }
                }
            }
        } else if (ch in REVERSE) {
            val open = REVERSE.getValue(ch)
            var depth = 0
            for (i in checkIndex downTo 0) {
                when (text[i]) {
                    ch -> depth++
                    open -> {
                        depth--
                        if (depth == 0) return i to checkIndex
                    }
                }
            }
        }
        return null
    }
}
