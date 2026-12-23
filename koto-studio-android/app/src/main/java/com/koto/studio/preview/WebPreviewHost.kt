package com.koto.studio.preview

import android.annotation.SuppressLint
import android.webkit.ConsoleMessage
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.viewinterop.AndroidView
import com.koto.studio.core.FileSafetyUtils
import com.koto.studio.domain.model.JsConsoleMessage
import java.io.File
import java.io.FileInputStream
import java.net.URLConnection

/**
 * Isolated Web Preview for HTML/CSS/JS projects.
 * Security hardening:
 * - Zero privileged @JavascriptInterface bridges attached.
 * - allowContentAccess / allowFileAccessFromFileURLs disabled.
 * - Intercepts only relative assets inside the selected project directory.
 */
@SuppressLint("SetJavaScriptEnabled")
@Composable
fun WebPreviewHost(
    projectDir: File,
    entryFileName: String = "index.html",
    reloadToken: Int,
    zoomPercent: Int,
    modifier: Modifier = Modifier,
    onConsoleMessage: (JsConsoleMessage) -> Unit
) {
    val origin = "https://preview.koto.local"

    AndroidView(
        modifier = modifier,
        factory = { context ->
            WebView(context).apply {
                settings.javaScriptEnabled = true
                settings.domStorageEnabled = false
                settings.allowFileAccess = false
                settings.allowContentAccess = false
                @Suppress("DEPRECATION")
                settings.allowFileAccessFromFileURLs = false
                @Suppress("DEPRECATION")
                settings.allowUniversalAccessFromFileURLs = false
                settings.mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW
                settings.cacheMode = WebSettings.LOAD_NO_CACHE
                settings.builtInZoomControls = false
                settings.textZoom = zoomPercent

                webChromeClient = object : WebChromeClient() {
                    override fun onConsoleMessage(msg: ConsoleMessage): Boolean {
                        onConsoleMessage(
                            JsConsoleMessage(
                                level = msg.messageLevel().name,
                                message = msg.message().orEmpty(),
                                line = msg.lineNumber(),
                                sourceId = msg.sourceId().orEmpty()
                            )
                        )
                        return true
                    }
                }

                webViewClient = object : WebViewClient() {
                    override fun shouldInterceptRequest(
                        view: WebView,
                        request: WebResourceRequest
                    ): WebResourceResponse? {
                        val url = request.url
                        if (url.scheme != "https" || url.host != "preview.koto.local") {
                            return WebResourceResponse("text/plain", "UTF-8", 403, "Blocked", emptyMap(), "".byteInputStream())
                        }
                        val relPath = (url.path ?: "/$entryFileName").removePrefix("/").ifEmpty { entryFileName }
                        return runCatching {
                            val file = FileSafetyUtils.resolveSafeChild(projectDir, relPath)
                            if (!file.exists() || !file.isFile) {
                                WebResourceResponse("text/plain", "UTF-8", 404, "Not Found", emptyMap(), "Not Found".byteInputStream())
                            } else {
                                val mime = URLConnection.guessContentTypeFromName(file.name) ?: "application/octet-stream"
                                WebResourceResponse(mime, "UTF-8", FileInputStream(file))
                            }
                        }.getOrElse {
                            WebResourceResponse("text/plain", "UTF-8", 403, "Forbidden", emptyMap(), "Blocked".byteInputStream())
                        }
                    }
                }
            }
        },
        update = { webView ->
            webView.settings.textZoom = zoomPercent
            val targetUrl = "$origin/$entryFileName?v=$reloadToken"
            if (webView.tag != targetUrl) {
                webView.tag = targetUrl
                webView.loadUrl(targetUrl)
            }
        }
    )
}
