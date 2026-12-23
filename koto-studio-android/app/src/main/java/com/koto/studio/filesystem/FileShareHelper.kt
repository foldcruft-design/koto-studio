package com.koto.studio.filesystem

import android.content.Context
import android.content.Intent
import java.io.File

object FileShareHelper {
    fun shareTextFile(context: Context, file: File): Boolean {
        if (!file.exists() || !file.isFile) return false
        return runCatching {
            val content = file.readText(Charsets.UTF_8)
            val intent = Intent(Intent.ACTION_SEND).apply {
                type = "text/plain"
                putExtra(Intent.EXTRA_SUBJECT, file.name)
                putExtra(Intent.EXTRA_TEXT, content)
            }
            context.startActivity(Intent.createChooser(intent, "Поделиться ${file.name}"))
        }.isSuccess
    }

    fun shareProjectSummary(context: Context, name: String, fileCount: Int): Boolean {
        return runCatching {
            val intent = Intent(Intent.ACTION_SEND).apply {
                type = "text/plain"
                putExtra(Intent.EXTRA_SUBJECT, name)
                putExtra(Intent.EXTRA_TEXT, "Проект Koto Studio: $name ($fileCount файл.)")
            }
            context.startActivity(Intent.createChooser(intent, "Поделиться проектом"))
        }.isSuccess
    }
}
