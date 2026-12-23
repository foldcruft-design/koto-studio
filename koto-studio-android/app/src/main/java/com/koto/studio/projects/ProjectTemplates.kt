package com.koto.studio.projects

import com.koto.studio.domain.model.ProjectTemplateType

object ProjectTemplates {
    fun generateFiles(type: ProjectTemplateType, projectName: String): Map<String, String> {
        val safeName = projectName.trim().ifEmpty { "KotoProject" }
        return when (type) {
            ProjectTemplateType.EMPTY -> mapOf(
                "README.md" to "# $safeName\n\nСоздано в Koto Studio.\n"
            )
            ProjectTemplateType.PYTHON -> mapOf(
                "main.py" to "def main():\n    name = input(\"Как вас зовут? \")\n    print(f\"Привет из $safeName, {name}!\")\n\nif __name__ == \"__main__\":\n    main()\n",
                "requirements.txt" to "# Добавьте pure-Python зависимости (например: colorama)\n# requests, rich и sympy уже встроены в APK (Chaquopy 17.2).\n",
                "README.md" to "# $safeName (Python 3.12)\n\nНажмите кнопку Run в верхней панели Koto Studio — скрипт выполнится на встроенном CPython 3.12 (Chaquopy ARM64) с интерактивным `input()`.\n"
            )
            ProjectTemplateType.WEB -> mapOf(
                "index.html" to "<!doctype html>\n<html lang=\"ru\">\n<head>\n  <meta charset=\"UTF-8\" />\n  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\" />\n  <title>$safeName</title>\n  <link rel=\"stylesheet\" href=\"styles.css\" />\n</head>\n<body>\n  <main class=\"card\">\n    <h1>$safeName</h1>\n    <p>Интерактивный веб-проект в Koto Studio.</p>\n    <button id=\"actionBtn\">Нажать</button>\n    <p id=\"output\"></p>\n  </main>\n  <script src=\"app.js\"></script>\n</body>\n</html>\n",
                "styles.css" to "body { margin: 0; font-family: system-ui, sans-serif; background: #0c0e11; color: #eef1f5; display: grid; place-items: center; min-height: 100vh; }\n.card { padding: 24px; border: 1px solid rgba(255,255,255,0.12); border-radius: 12px; max-width: 420px; background: #14171c; }\nbutton { margin-top: 12px; padding: 10px 18px; border: 0; border-radius: 8px; background: #d8dee8; color: #0c0e11; font-weight: 600; }\n",
                "app.js" to "let count = 0;\ndocument.getElementById('actionBtn').addEventListener('click', () => {\n  count += 1;\n  document.getElementById('output').textContent = 'Нажатий: ' + count;\n});\n",
                "README.md" to "# $safeName (Web)\n\nОткройте встроенный Web Preview в Koto Studio для запуска `index.html`.\n"
            )
            ProjectTemplateType.KOTLIN -> mapOf(
                "src/main/kotlin/Main.kt" to "fun main() {\n    println(\"Привет из $safeName (Kotlin)!\")\n}\n",
                "build.gradle.kts" to "plugins {\n    kotlin(\"jvm\") version \"2.0.21\"\n    application\n}\n\napplication {\n    mainClass.set(\"MainKt\")\n}\n",
                "README.md" to "# $safeName (Kotlin)\n\nЛокальная компиляция Kotlin внутри APK пока не встроена. Соберите через Gradle на ПК или в CI.\n"
            )
            ProjectTemplateType.JAVA -> mapOf(
                "src/Main.java" to "public class Main {\n    public static void main(String[] args) {\n        System.out.println(\"Hello from $safeName!\");\n    }\n}\n",
                "README.md" to "# $safeName (Java)\n\nЗапуск на ПК: `javac src/Main.java && java -cp src Main`.\n"
            )
            ProjectTemplateType.NODE_JS -> mapOf(
                "package.json" to "{\n  \"name\": \"${safeName.lowercase().replace(' ', '-')}\",\n  \"version\": \"0.1.0\",\n  \"main\": \"index.js\",\n  \"scripts\": {\n    \"start\": \"node index.js\"\n  }\n}\n",
                "index.js" to "console.log('Node.js проект $safeName запущен');\n",
                ".gitignore" to "node_modules/\n.env\n",
                "README.md" to "# $safeName (Node.js)\n\nЗапуск: `npm start` (требуется Node.js).\n"
            )
            ProjectTemplateType.ANDROID_KOTLIN -> mapOf(
                "app/src/main/java/com/example/app/MainActivity.kt" to "package com.example.app\n\nimport android.os.Bundle\nimport androidx.activity.ComponentActivity\n\nclass MainActivity : ComponentActivity() {\n    override fun onCreate(savedInstanceState: Bundle?) {\n        super.onCreate(savedInstanceState)\n    }\n}\n",
                "settings.gradle.kts" to "rootProject.name = \"$safeName\"\ninclude(\":app\")\n",
                "README.md" to "# $safeName (Android Kotlin)\n\nСборка APK выполняется через Android Gradle Plugin на ПК или в GitHub Actions.\n"
            )
            ProjectTemplateType.CPP -> mapOf(
                "main.cpp" to "#include <iostream>\n\nint main() {\n    std::cout << \"Hello from $safeName!\" << std::endl;\n    return 0;\n}\n",
                "CMakeLists.txt" to "cmake_minimum_required(VERSION 3.20)\nproject($safeName)\nset(CMAKE_CXX_STANDARD 20)\nadd_executable(app main.cpp)\n",
                "README.md" to "# $safeName (C++)\n\nСборка на ПК: `cmake -B build && cmake --build build`.\n"
            )
            ProjectTemplateType.JSON -> mapOf(
                "data.json" to "{\n  \"name\": \"$safeName\",\n  \"version\": 1,\n  \"items\": []\n}\n",
                "schema.json" to "{\n  \"type\": \"object\",\n  \"required\": [\"name\", \"version\"]\n}\n",
                "README.md" to "# $safeName (JSON)\n\nВстроенная диагностика Koto Studio проверяет корректность JSON в реальном времени.\n"
            )
        }
    }
}
