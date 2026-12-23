package com.koto.studio.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.JsConsoleMessage
import com.koto.studio.preview.WebPreviewHost
import java.io.File

@Composable
fun WebPreviewScreen(
    projectDir: File,
    entryFileName: String = "index.html",
    onBack: () -> Unit
) {
    var reloadToken by remember { mutableIntStateOf(1) }
    var mobileMode by remember { mutableStateOf(true) }
    var zoomPercent by remember { mutableIntStateOf(100) }
    val consoleLogs = remember { mutableStateListOf<JsConsoleMessage>() }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Web Preview") },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Назад")
                    }
                },
                actions = {
                    TextButton(onClick = { mobileMode = !mobileMode }) {
                        Text(if (mobileMode) "Мобильный" else "Широкий")
                    }
                    TextButton(onClick = { zoomPercent = if (zoomPercent >= 125) 75 else zoomPercent + 25 }) {
                        Text("$zoomPercent%")
                    }
                    IconButton(onClick = {
                        consoleLogs.clear()
                        reloadToken++
                    }) {
                        Icon(Icons.Default.Refresh, contentDescription = "Обновить")
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier.fillMaxSize().padding(padding).navigationBarsPadding(),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            WebPreviewHost(
                projectDir = projectDir,
                entryFileName = entryFileName,
                reloadToken = reloadToken,
                zoomPercent = zoomPercent,
                modifier = if (mobileMode) {
                    Modifier.width(390.dp).weight(1f)
                } else {
                    Modifier.fillMaxWidth().weight(1f)
                },
                onConsoleMessage = { consoleLogs.add(it) }
            )
            if (consoleLogs.isNotEmpty()) {
                LazyColumn(modifier = Modifier.fillMaxWidth().heightIn(max = 120.dp).padding(8.dp)) {
                    items(consoleLogs) { msg ->
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            Text(msg.level, fontFamily = FontFamily.Monospace, fontSize = 11.sp, color = MaterialTheme.colorScheme.error)
                            Text("L${msg.line}: ${msg.message}", fontFamily = FontFamily.Monospace, fontSize = 11.sp)
                        }
                    }
                }
            }
        }
    }
}
