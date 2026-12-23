package com.koto.studio.editor

class UndoRedoStack(private val maxHistory: Int = 150) {
    private val undoDeque = ArrayDeque<String>()
    private val redoDeque = ArrayDeque<String>()

    val canUndo: Boolean get() = undoDeque.isNotEmpty()
    val canRedo: Boolean get() = redoDeque.isNotEmpty()

    fun pushSnapshot(previousState: String) {
        if (undoDeque.lastOrNull() == previousState) return
        if (undoDeque.size >= maxHistory) undoDeque.removeFirst()
        undoDeque.addLast(previousState)
        redoDeque.clear()
    }

    fun undo(currentState: String): String? {
        val prev = undoDeque.removeLastOrNull() ?: return null
        redoDeque.addLast(currentState)
        return prev
    }

    fun redo(currentState: String): String? {
        val next = redoDeque.removeLastOrNull() ?: return null
        undoDeque.addLast(currentState)
        return next
    }

    fun clear() {
        undoDeque.clear()
        redoDeque.clear()
    }
}
