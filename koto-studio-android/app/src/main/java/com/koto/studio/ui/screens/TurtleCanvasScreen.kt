package com.koto.studio.ui.screens

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.DeleteSweep
import androidx.compose.material.icons.filled.Pause
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Replay
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Slider
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Fill
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.preview.TurtleCommand
import com.koto.studio.ui.glass.GlassButton
import com.koto.studio.ui.glass.GlassIconButton
import com.koto.studio.ui.glass.GlassStatusBadge
import com.koto.studio.ui.glass.GlassSurface
import kotlinx.coroutines.delay
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

@Composable
fun TurtleCanvasScreen(
    commands: List<TurtleCommand>,
    onBack: () -> Unit,
    onClear: () -> Unit
) {
    var playing by remember(commands.size) { mutableStateOf(commands.isNotEmpty()) }
    var visibleCount by remember(commands.size) { mutableIntStateOf(if (commands.isEmpty()) 0 else 1) }
    var speedFactor by remember { mutableFloatStateOf(3f) }

    val bgHex = remember(commands) {
        commands.lastOrNull { it.op == "bgcolor" }?.color ?: "#0E1117"
    }
    val canvasBg = remember(bgHex) { parseSafeColor(bgHex, Color(0xFF0E1117)) }

    LaunchedEffect(playing, commands.size, speedFactor) {
        while (playing && visibleCount < commands.size) {
            delay((45f / speedFactor.coerceIn(0.5f, 10f)).toLong().coerceAtLeast(4L))
            visibleCount = (visibleCount + 1).coerceAtMost(commands.size)
        }
        if (visibleCount >= commands.size) playing = false
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .statusBarsPadding()
            .navigationBarsPadding()
    ) {
        GlassSurface(
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 12.dp, vertical = 8.dp),
            shape = RoundedCornerShape(18.dp)
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 8.dp, vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                GlassIconButton(Icons.AutoMirrored.Filled.ArrowBack, "Назад", onBack)
                Column(modifier = Modifier.weight(1f)) {
                    Text("Turtle Canvas", fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
                    Text(
                        "Android-совместимый набор команд turtle",
                        fontSize = 11.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1
                    )
                }
                GlassIconButton(Icons.Default.DeleteSweep, "Очистить холст", onClear)
            }
        }

        Box(
            modifier = Modifier
                .weight(1f)
                .fillMaxWidth()
                .padding(horizontal = 12.dp)
        ) {
            GlassSurface(
                modifier = Modifier.fillMaxSize(),
                shape = RoundedCornerShape(20.dp),
                tintColor = canvasBg
            ) {
                if (commands.isEmpty()) {
                    Column(
                        modifier = Modifier
                            .fillMaxSize()
                            .padding(24.dp),
                        verticalArrangement = Arrangement.Center,
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        GlassStatusBadge("Готов к запуску", MaterialTheme.colorScheme.primary)
                        Text(
                            text = "Запустите Python-скрипт с import turtle",
                            style = MaterialTheme.typography.titleMedium,
                            modifier = Modifier.padding(top = 12.dp)
                        )
                        Text(
                            text = "Поддерживаются: forward, backward, left, right, penup, pendown, color, pensize, circle, goto, begin_fill/end_fill, dot, bgcolor и циклы.\n\nОбычный модуль Tk/GUI не поддерживается на Android — это безопасный встроенный холст Koto Studio.",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.padding(top = 8.dp)
                        )
                    }
                } else {
                    val activeSlice = commands.take(visibleCount)
                    Canvas(modifier = Modifier.fillMaxSize()) {
                        val cx = size.width / 2f
                        val cy = size.height / 2f
                        var turtleX = 0f
                        var turtleY = 0f
                        var heading = 0f
                        var turtleColor = Color(0xFF79B8FF)

                        activeSlice.forEach { cmd ->
                            when (cmd.op) {
                                "line" -> {
                                    val c = parseSafeColor(cmd.color, Color(0xFF79B8FF))
                                    drawLine(
                                        color = c,
                                        start = Offset(cx + cmd.x1, cy - cmd.y1),
                                        end = Offset(cx + cmd.x2, cy - cmd.y2),
                                        strokeWidth = cmd.width.coerceAtLeast(1f),
                                        cap = StrokeCap.Round
                                    )
                                    turtleX = cmd.x2
                                    turtleY = cmd.y2
                                    heading = cmd.heading
                                    turtleColor = c
                                }
                                "move" -> {
                                    turtleX = cmd.x2
                                    turtleY = cmd.y2
                                    heading = cmd.heading
                                }
                                "dot" -> {
                                    val c = parseSafeColor(cmd.color, Color(0xFF79B8FF))
                                    drawCircle(
                                        color = c,
                                        radius = (cmd.width / 2f).coerceAtLeast(2f),
                                        center = Offset(cx + cmd.x1, cy - cmd.y1)
                                    )
                                }
                                "fill" -> {
                                    if (cmd.points.size >= 6) {
                                        val path = Path().apply {
                                            moveTo(cx + cmd.points[0], cy - cmd.points[1])
                                            var i = 2
                                            while (i + 1 < cmd.points.size) {
                                                lineTo(cx + cmd.points[i], cy - cmd.points[i + 1])
                                                i += 2
                                            }
                                            close()
                                        }
                                        drawPath(path, parseSafeColor(cmd.color, Color(0xFF79B8FF)), style = Fill)
                                        drawPath(path, parseSafeColor(cmd.color, Color(0xFF79B8FF)), style = Stroke(width = 1f))
                                    }
                                }
                            }
                        }
                        // Draw small crisp cursor triangle representing turtle heading
                        val rad = (heading * PI / 180.0).toFloat()
                        val tip = Offset(cx + turtleX + cos(rad) * 12f, cy - turtleY - sin(rad) * 12f)
                        val left = Offset(
                            cx + turtleX + cos(rad + 2.4f) * 8f,
                            cy - turtleY - sin(rad + 2.4f) * 8f
                        )
                        val right = Offset(
                            cx + turtleX + cos(rad - 2.4f) * 8f,
                            cy - turtleY - sin(rad - 2.4f) * 8f
                        )
                        val cursor = Path().apply {
                            moveTo(tip.x, tip.y)
                            lineTo(left.x, left.y)
                            lineTo(right.x, right.y)
                            close()
                        }
                        drawPath(cursor, turtleColor)
                    }
                }
            }
        }

        GlassSurface(
            modifier = Modifier
                .fillMaxWidth()
                .padding(12.dp),
            shape = RoundedCornerShape(18.dp)
        ) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(12.dp),
                verticalArrangement = Arrangement.spacedBy(6.dp)
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    GlassButton(
                        onClick = {
                            if (visibleCount >= commands.size) visibleCount = 0
                            playing = !playing
                        },
                        enabled = commands.isNotEmpty(),
                        accent = true
                    ) {
                        Icon(
                            if (playing) Icons.Default.Pause else Icons.Default.PlayArrow,
                            contentDescription = null
                        )
                        Text(if (playing) "Пауза" else "Воспроизвести", maxLines = 1)
                    }
                    GlassButton(
                        onClick = {
                            visibleCount = 0
                            playing = true
                        },
                        enabled = commands.isNotEmpty()
                    ) {
                        Icon(Icons.Default.Replay, contentDescription = null)
                        Text("Сначала", maxLines = 1)
                    }
                    Spacer(Modifier.weight(1f))
                    Text(
                        text = "$visibleCount/${commands.size}",
                        fontSize = 12.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text("Скорость", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Spacer(Modifier.width(10.dp))
                    Slider(
                        value = speedFactor,
                        onValueChange = { speedFactor = it },
                        valueRange = 0.5f..10f,
                        modifier = Modifier.weight(1f)
                    )
                }
            }
        }
    }
}

private fun parseSafeColor(raw: String, fallback: Color): Color {
    val clean = raw.trim().lowercase()
    val named = mapOf(
        "white" to "#FFFFFF",
        "black" to "#000000",
        "red" to "#F85149",
        "green" to "#3FB950",
        "blue" to "#58A6FF",
        "cyan" to "#56D4DD",
        "yellow" to "#E3B341",
        "orange" to "#F0883E",
        "pink" to "#F778BA",
        "gray" to "#8B949E",
        "grey" to "#8B949E",
        "silver" to "#C9D1D9",
        "gold" to "#D29922"
    )
    val hex = named[clean] ?: clean
    return runCatching { Color(android.graphics.Color.parseColor(hex)) }.getOrDefault(fallback)
}
