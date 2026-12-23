import type { ProjectTemplateId, ProjectTemplateSpec, StudioFile, StudioProject } from './types';

export const PROJECT_TEMPLATES: ProjectTemplateSpec[] = [
  { id: 'web', title: 'HTML / CSS / JS', language: 'HTML', description: 'Веб-проект с локальным предпросмотром и консолью JS', previewable: true },
  { id: 'kotlin', title: 'Kotlin', language: 'Kotlin', description: 'Main.kt, build.gradle.kts и README с инструкцией', previewable: false },
  { id: 'android', title: 'Android Kotlin', language: 'Kotlin', description: 'Структура Activity и settings.gradle.kts', previewable: false },
  { id: 'python', title: 'Python', language: 'Python', description: 'main.py, requirements.txt и README.md', previewable: false },
  { id: 'java', title: 'Java', language: 'Java', description: 'src/Main.java и инструкция компиляции', previewable: false },
  { id: 'node', title: 'Node.js', language: 'JavaScript', description: 'package.json, index.js и .gitignore', previewable: false },
  { id: 'cpp', title: 'C++', language: 'C++', description: 'main.cpp, CMakeLists.txt и README.md', previewable: false },
  { id: 'json', title: 'JSON', language: 'JSON', description: 'data.json и schema.json с живой проверкой', previewable: false },
  { id: 'empty', title: 'Пустой проект', language: 'Text', description: 'Чистый проект с README.md', previewable: false },
];

export function createProjectFromTemplate(
  name: string,
  templateId: ProjectTemplateId,
  now = Date.now(),
): StudioProject {
  const safeName = name.trim() || 'KotoProject';
  const slug = safeName.toLowerCase().replace(/[^a-z0-9а-яё_-]+/gi, '-').replace(/^-|-$/g, '') || 'koto-project';
  const spec = PROJECT_TEMPLATES.find((t) => t.id === templateId) ?? PROJECT_TEMPLATES[0];

  const fileMap: Record<string, string> = ((): Record<string, string> => {
    switch (templateId) {
      case 'web':
        return {
          'index.html': `<!doctype html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>${safeName}</title>
  <link rel="stylesheet" href="styles.css" />
</head>
<body>
  <main class="shell">
    <h1>${safeName}</h1>
    <p>Локальный веб-предпросмотр работает прямо внутри Koto Studio.</p>
    <button id="counterBtn">Увеличить счётчик</button>
    <div id="counterOut" class="meta">Нажатий: 0</div>
  </main>
  <script src="app.js"></script>
</body>
</html>
`,
          'styles.css': `body {
  margin: 0;
  min-height: 100vh;
  display: grid;
  place-items: center;
  background: #0c0e11;
  color: #eef1f5;
  font-family: system-ui, -apple-system, sans-serif;
}
.shell {
  width: min(92vw, 400px);
  padding: 28px;
  border-radius: 14px;
  background: #14171c;
  border: 1px solid rgba(226, 232, 240, 0.14);
}
h1 {
  margin: 0 0 10px;
  font-size: 22px;
}
p {
  margin: 0 0 18px;
  color: #9aa4b2;
  line-height: 1.5;
}
button {
  padding: 10px 18px;
  border: 0;
  border-radius: 8px;
  background: #d8dee8;
  color: #0c0e11;
  font-weight: 600;
  cursor: pointer;
}
.meta {
  margin-top: 14px;
  font-family: ui-monospace, monospace;
  font-size: 13px;
  color: #c2cad6;
}
`,
          'app.js': `let count = 0;
const btn = document.getElementById('counterBtn');
const out = document.getElementById('counterOut');

btn.addEventListener('click', () => {
  count += 1;
  out.textContent = 'Нажатий: ' + count;
  console.log('Counter updated:', count);
});
`,
          'README.md': `# ${safeName}\n\nОткройте вкладку Web Preview, чтобы протестировать \`index.html\` в мобильном и широком режимах.\n`,
        };
      case 'python':
        return {
          'main.py': `def main() -> None:\n    print("Привет из ${safeName}!")\n\nif __name__ == "__main__":\n    main()\n`,
          'requirements.txt': '# Укажите зависимости проекта\n',
          'README.md': `# ${safeName} (Python)\n\nЗапуск: \`python3 main.py\` (требуется внешний интерпретатор Python).\n`,
        };
      case 'kotlin':
        return {
          'src/main/kotlin/Main.kt': `fun main() {\n    val appName = "${safeName}"\n    println("Привет из $appName (Kotlin)!")\n}\n`,
          'build.gradle.kts': `plugins {\n    kotlin("jvm") version "2.0.21"\n    application\n}\n\napplication {\n    mainClass.set("MainKt")\n}\n`,
          'README.md': `# ${safeName} (Kotlin)\n\nЛокальная компиляция Kotlin внутри APK пока не встроена. Сборка выполняется через Gradle на ПК или в CI.\n`,
        };
      case 'java':
        return {
          'src/Main.java': `public class Main {\n    public static void main(String[] args) {\n        System.out.println("Hello from ${safeName}!");\n    }\n}\n`,
          'README.md': `# ${safeName} (Java)\n\nКомпиляция на ПК: \`javac src/Main.java && java -cp src Main\`.\n`,
        };
      case 'node':
        return {
          'package.json': `{\n  "name": "${slug}",\n  "version": "0.1.0",\n  "main": "index.js",\n  "scripts": {\n    "start": "node index.js"\n  }\n}\n`,
          'index.js': `console.log('Node.js проект ${safeName} готов');\n`,
          '.gitignore': 'node_modules/\n.env\n',
          'README.md': `# ${safeName} (Node.js)\n\nЗапуск: \`npm start\`.\n`,
        };
      case 'android':
        return {
          'app/src/main/java/com/example/app/MainActivity.kt': `package com.example.app\n\nimport android.os.Bundle\nimport androidx.activity.ComponentActivity\n\nclass MainActivity : ComponentActivity() {\n    override fun onCreate(savedInstanceState: Bundle?) {\n        super.onCreate(savedInstanceState)\n    }\n}\n`,
          'settings.gradle.kts': `rootProject.name = "${safeName}"\ninclude(":app")\n`,
          'README.md': `# ${safeName} (Android Kotlin)\n\nСборка APK выполняется через Android Gradle Plugin на ПК или в GitHub Actions.\n`,
        };
      case 'cpp':
        return {
          'main.cpp': `#include <iostream>\n\nint main() {\n    std::cout << "Hello from ${safeName}!" << std::endl;\n    return 0;\n}\n`,
          'CMakeLists.txt': `cmake_minimum_required(VERSION 3.20)\nproject(${slug})\nset(CMAKE_CXX_STANDARD 20)\nadd_executable(app main.cpp)\n`,
          'README.md': `# ${safeName} (C++)\n\nСборка: \`cmake -B build && cmake --build build\`.\n`,
        };
      case 'json':
        return {
          'data.json': `{\n  "name": "${safeName}",\n  "version": 1,\n  "items": []\n}\n`,
          'schema.json': `{\n  "type": "object",\n  "required": ["name", "version"]\n}\n`,
          'README.md': `# ${safeName} (JSON)\n\nРедактор проверяет синтаксис JSON в реальном времени.\n`,
        };
      default:
        return {
          'README.md': `# ${safeName}\n\nСоздано в Koto Studio.\n`,
        };
    }
  })();

  const files: StudioFile[] = Object.entries(fileMap).map(([path, content]) => ({
    path,
    content,
    size: content.length,
    updatedAt: now,
  }));

  return {
    id: `proj-${slug}-${now}`,
    name: safeName,
    language: spec.language,
    location: `~/KotoProjects/${slug}`,
    modifiedAt: now,
    isFavorite: false,
    templateId,
    files,
  };
}
