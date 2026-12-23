package com.koto.studio.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.koto.studio.domain.model.CodeLanguage
import com.koto.studio.editor.LanguageDetector

data class LanguageBadgeSpec(val code: String, val bg: Color, val fg: Color)

fun badgeForLanguage(language: CodeLanguage): LanguageBadgeSpec = when (language) {
    CodeLanguage.PYTHON -> LanguageBadgeSpec("PY", Color(0xFF1F4E79), Color(0xFFF2C94C))
    CodeLanguage.KOTLIN, CodeLanguage.GRADLE -> LanguageBadgeSpec("KT", Color(0xFF2B4C7E), Color(0xFF9EC5F8))
    CodeLanguage.JAVA -> LanguageBadgeSpec("JV", Color(0xFF5C3A21), Color(0xFFF2A65A))
    CodeLanguage.JAVASCRIPT -> LanguageBadgeSpec("JS", Color(0xFF5C4D14), Color(0xFFF5D76E))
    CodeLanguage.TYPESCRIPT -> LanguageBadgeSpec("TS", Color(0xFF1D4D7B), Color(0xFF8CC4FF))
    CodeLanguage.HTML -> LanguageBadgeSpec("HT", Color(0xFF6B2D24), Color(0xFFF29A83))
    CodeLanguage.CSS -> LanguageBadgeSpec("CS", Color(0xFF1D4A6B), Color(0xFF79C0FF))
    CodeLanguage.C -> LanguageBadgeSpec("C", Color(0xFF2A3B4C), Color(0xFFB6CCE0))
    CodeLanguage.CPP -> LanguageBadgeSpec("C+", Color(0xFF223C59), Color(0xFF8AB4F8))
    CodeLanguage.RUST -> LanguageBadgeSpec("RS", Color(0xFF4F3428), Color(0xFFE6A47E))
    CodeLanguage.GO -> LanguageBadgeSpec("GO", Color(0xFF1B4F5C), Color(0xFF7FD4E6))
    CodeLanguage.PHP -> LanguageBadgeSpec("PH", Color(0xFF2E3C54), Color(0xFFAAB8D0))
    CodeLanguage.SQL -> LanguageBadgeSpec("SQ", Color(0xFF1F4A44), Color(0xFF7CD4C4))
    CodeLanguage.JSON -> LanguageBadgeSpec("{}", Color(0xFF3A404B), Color(0xFFE5C07B))
    CodeLanguage.XML -> LanguageBadgeSpec("<>", Color(0xFF3F3D4B), Color(0xFFD0A97E))
    CodeLanguage.YAML -> LanguageBadgeSpec("YM", Color(0xFF47373B), Color(0xFFE5989B))
    CodeLanguage.MARKDOWN -> LanguageBadgeSpec("MD", Color(0xFF2D333B), Color(0xFFC9D1D9))
    CodeLanguage.BASH -> LanguageBadgeSpec("SH", Color(0xFF21422C), Color(0xFF7EE787))
    CodeLanguage.LUA -> LanguageBadgeSpec("LU", Color(0xFF1F3B63), Color(0xFF8AB4F8))
    CodeLanguage.DOCKERFILE -> LanguageBadgeSpec("DK", Color(0xFF1A435C), Color(0xFF76C7F0))
    CodeLanguage.PLAIN_TEXT -> LanguageBadgeSpec("TX", Color(0xFF2D333B), Color(0xFF9AA4B2))
}

fun badgeForFileName(fileName: String): LanguageBadgeSpec =
    badgeForLanguage(LanguageDetector.detectFromFileName(fileName))

fun badgeForProjectLabel(label: String): LanguageBadgeSpec {
    val norm = label.lowercase()
    val lang = when {
        "python" in norm -> CodeLanguage.PYTHON
        "kotlin" in norm || "android" in norm -> CodeLanguage.KOTLIN
        "java" in norm && "script" !in norm -> CodeLanguage.JAVA
        "typescript" in norm -> CodeLanguage.TYPESCRIPT
        "javascript" in norm || "node" in norm -> CodeLanguage.JAVASCRIPT
        "html" in norm || "web" in norm -> CodeLanguage.HTML
        "css" in norm -> CodeLanguage.CSS
        "c++" in norm || "cpp" in norm -> CodeLanguage.CPP
        "rust" in norm -> CodeLanguage.RUST
        "go" in norm -> CodeLanguage.GO
        "lua" in norm -> CodeLanguage.LUA
        "docker" in norm -> CodeLanguage.DOCKERFILE
        "json" in norm -> CodeLanguage.JSON
        else -> CodeLanguage.PLAIN_TEXT
    }
    return badgeForLanguage(lang)
}

@Composable
fun LanguageBadge(
    spec: LanguageBadgeSpec,
    size: Dp = 20.dp,
    modifier: Modifier = Modifier
) {
    Box(
        modifier = modifier
            .size(size)
            .clip(RoundedCornerShape(4.dp))
            .background(spec.bg),
        contentAlignment = Alignment.Center
    ) {
        Text(
            text = spec.code,
            color = spec.fg,
            fontFamily = FontFamily.Monospace,
            fontWeight = FontWeight.Bold,
            fontSize = (size.value * 0.42f).sp,
            maxLines = 1,
            softWrap = false
        )
    }
}
