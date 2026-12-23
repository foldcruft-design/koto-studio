package com.koto.studio.core

import android.view.KeyEvent

enum class EditorShortcutAction {
    SAVE,
    UNDO,
    REDO,
    FIND,
    GOTO_LINE,
    TOGGLE_COMMENT,
    NEW_TAB,
    CLOSE_TAB
}

object KeyboardShortcutManager {
    fun mapKeyEvent(keyCode: Int, isCtrlPressed: Boolean, isShiftPressed: Boolean): EditorShortcutAction? {
        if (!isCtrlPressed) return null
        return when (keyCode) {
            KeyEvent.KEYCODE_S -> EditorShortcutAction.SAVE
            KeyEvent.KEYCODE_Z -> if (isShiftPressed) EditorShortcutAction.REDO else EditorShortcutAction.UNDO
            KeyEvent.KEYCODE_Y -> EditorShortcutAction.REDO
            KeyEvent.KEYCODE_F -> EditorShortcutAction.FIND
            KeyEvent.KEYCODE_G -> EditorShortcutAction.GOTO_LINE
            KeyEvent.KEYCODE_SLASH -> EditorShortcutAction.TOGGLE_COMMENT
            KeyEvent.KEYCODE_N -> EditorShortcutAction.NEW_TAB
            KeyEvent.KEYCODE_W -> EditorShortcutAction.CLOSE_TAB
            else -> null
        }
    }
}
