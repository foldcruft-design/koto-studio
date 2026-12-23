import React, { useState } from 'react';
import { ArrowUpRight, Copy, Download, Check } from 'lucide-react';
import { formatRussianFiles } from '../core/editorLogic';

interface BuildGuideViewProps {
  totalAndroidFiles: number;
  onInspectFile: (path: string) => void;
}

const SUBSYSTEMS: Array<[string, string]> = [
  ['core/', 'AppResult, DispatchersProvider, FileSafetyUtils (Zip Slip защита), хоткеи, лимиты памяти'],
  ['domain/', 'Модели CodeLanguage (19 языков), ProjectRecord, EditorTab, DiagnosticItem, StudioSettings'],
  ['data/', 'Room (projects, file_history, unsaved_drafts), DataStore, реализации репозиториев'],
  ['editor/', 'LanguageDetector, KotoSyntaxTokenizer, CodeFolding, BracketMatcher, Find/Replace, Undo/Redo, SoraCodeEditorHost'],
  ['projects/', 'ProjectManager, 9 реальных шаблонов, SafeZipManager, бэкапы и ConflictDetector'],
  ['filesystem/', 'SafFileTreeManager (SAF без MANAGE_EXTERNAL_STORAGE), поиск по имени и содержимому, сортировка'],
  ['preview/', 'Изолированный WebView без @JavascriptInterface, перехват локальных ресурсов и JS-консоль'],
  ['diagnostics/', 'Настоящий анализатор JSON, XML/HTML, парных скобок и отступов YAML'],
  ['settings/', 'SettingsViewModel, SettingsScreen (Dark/Light/AMOLED) и DiagnosticsExporter'],
  ['integration/', 'Интерфейсы ИИ (AiProvider, DiffEngine, ToolRegistry и др.) и KotoBridgeContract IPC'],
  ['ui/ + navigation/', 'Material 3 с дизайн-системой Koto (графит, чёрный, серебро, жидкое стекло) и адаптивная навигация'],
];

const KEY_FILES = [
  { path: '.github/workflows/build.yml', note: 'GitHub Actions: проверки, тесты, lintDebug и сборка Debug APK' },
  { path: '.github/workflows/release-apk.yml', note: 'Публикация APK при пуше тега v*' },
  { path: 'app/build.gradle.kts', note: 'Зависимости Compose, Room, DataStore, WebKit и Sora Editor 0.23.6' },
  { path: 'gradle/libs.versions.toml', note: 'Каталог совместимых версий AGP 8.7.3 / Kotlin 2.0.21 / Compose BOM' },
  { path: 'app/src/main/AndroidManifest.xml', note: 'Конфигурация без необоснованного доступа к файловой системе' },
  { path: 'BUILD.md', note: 'Пошаговая инструкция сборки и установки APK на OnePlus Ace 3' },
  { path: 'ARCHITECTURE.md', note: 'Описание модулей, безопасности и будущей интеграции Koto Bridge' },
];

const GRADLE_COMMANDS = `./gradlew :app:compileDebugKotlin
./gradlew :app:compileDebugUnitTestKotlin
./gradlew :app:testDebugUnitTest
./gradlew :app:lintDebug
./gradlew :app:assembleDebug`;

export const BuildGuideView: React.FC<BuildGuideViewProps> = ({
  totalAndroidFiles,
  onInspectFile,
}) => {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard?.writeText(GRADLE_COMMANDS).catch(() => {});
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  return (
    <div className="max-w-5xl mx-auto w-full px-4 sm:px-6 py-8 space-y-8">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pb-6 border-b border-[var(--koto-border)]">
        <div className="space-y-1.5">
          <h1 className="text-[26px] font-semibold tracking-tight text-[var(--koto-text)]">
            Сборка Android APK и GitHub Actions
          </h1>
          <p className="text-[13.5px] text-[var(--koto-text-muted)] tabular-nums">
            Архив Koto-Studio-0.1.zip · {formatRussianFiles(totalAndroidFiles)} · Kotlin 2.0.21 · AGP 8.7.3 · Gradle 8.10.2 · API 35
          </p>
        </div>
        <a
          href="/Koto-Studio-0.1.zip"
          download="Koto-Studio-0.1.zip"
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg text-[13px] font-semibold bg-[var(--koto-accent)] text-[var(--koto-accent-fg)] hover:opacity-90 whitespace-nowrap shrink-0"
        >
          <Download className="w-4 h-4" />
          Скачать Koto-Studio-0.1.zip
        </a>
      </div>

      {/* Key CI / Gradle files */}
      <section className="space-y-3">
        <h2 className="text-[16px] font-semibold text-[var(--koto-text)]">Ключевые файлы сборки</h2>
        <div className="divide-y divide-[var(--koto-border)] border-t border-b border-[var(--koto-border)]">
          {KEY_FILES.map((item) => (
            <button
              key={item.path}
              type="button"
              onClick={() => onInspectFile(item.path)}
              className="w-full flex items-center justify-between gap-4 py-3 px-2 text-left hover:bg-[var(--koto-bg-elevated)] transition-colors"
            >
              <div className="min-w-0">
                <p className="text-[13px] font-mono text-[var(--koto-text)] truncate">{item.path}</p>
                <p className="text-[12px] text-[var(--koto-text-muted)]">{item.note}</p>
              </div>
              <ArrowUpRight className="w-4 h-4 shrink-0 text-[var(--koto-text-subtle)]" />
            </button>
          ))}
        </div>
      </section>

      {/* Gradle Commands */}
      <section className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-[16px] font-semibold text-[var(--koto-text)]">Команды проверки и сборки</h2>
          <button
            type="button"
            onClick={handleCopy}
            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded text-[12px] bg-[var(--koto-surface)] hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text)]"
          >
            {copied ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
            {copied ? 'Скопировано' : 'Копировать'}
          </button>
        </div>
        <pre className="p-4 rounded-lg bg-[var(--koto-editor-bg)] border border-[var(--koto-border)] font-mono text-[12.5px] leading-relaxed overflow-x-auto text-[var(--koto-silver)]">
          {GRADLE_COMMANDS}
        </pre>
        <p className="text-[12.5px] text-[var(--koto-text-muted)]">
          Файлы <span className="font-mono text-[var(--koto-text)]">.github/workflows/build.yml</span> и <span className="font-mono text-[var(--koto-text)]">release-apk.yml</span> добавлены в корень репозитория (автоматически собирают <span className="font-mono text-[var(--koto-text)]">koto-studio-android/</span> при любом push) и в корень архива <span className="font-mono text-[var(--koto-text)]">Koto-Studio-0.1.zip</span>.
        </p>
      </section>

      {/* Architecture table */}
      <section className="space-y-3">
        <h2 className="text-[16px] font-semibold text-[var(--koto-text)]">Подсистемы Android-проекта</h2>
        <div className="divide-y divide-[var(--koto-border)] border-t border-b border-[var(--koto-border)]">
          {SUBSYSTEMS.map(([pkg, desc]) => (
            <div key={pkg} className="grid grid-cols-1 sm:grid-cols-[180px_1fr] gap-1 sm:gap-4 py-2.5 px-2 text-[13px]">
              <span className="font-mono text-[var(--koto-silver)]">{pkg}</span>
              <span className="text-[var(--koto-text-muted)]">{desc}</span>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
};
