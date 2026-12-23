import React, { useState } from 'react';
import { ArrowUpRight, Copy, Download, Check } from 'lucide-react';
import { formatRussianFiles } from '../core/editorLogic';

interface BuildGuideViewProps {
  totalAndroidFiles: number;
  onInspectFile: (path: string) => void;
}

const SUBSYSTEMS: Array<[string, string]> = [
  ['core/', 'AppResult, DispatchersProvider, FileSafetyUtils (Zip Slip защита), хоткеи, лимиты памяти'],
  ['domain/', 'Модели CodeLanguage (19 языков), ProjectRecord, EditorTab, DiagnosticItem, StudioSettings, RuntimeModels'],
  ['data/', 'Room (projects, file_history, unsaved_drafts), DataStore, реализации репозиториев'],
  ['python/', 'PythonRuntimeManager + koto_runner.py (Chaquopy 17.2 / CPython 3.12 ARM64, stdout/stderr, input(), stop)'],
  ['runtime/', 'EntryFileSelector (автооткрытие main.py/index.html) и RunManager (маршрутизация запуска)'],
  ['packages/', 'PyPiClient, RequirementsParser, WheelInstaller (SHA-256, .koto-venv), PackageManagerController'],
  ['editor/', 'TextMateManager (17 офлайн-грамматик, 3 темы), SoraCodeEditorHost (0.23.6), поиск/замена, Undo/Redo'],
  ['projects/', 'ProjectManager, 9 реальных шаблонов, SafeZipManager, бэкапы и ConflictDetector'],
  ['filesystem/', 'SafFileTreeManager, ProjectFileOps (create/rename/copy/move), поиск и сортировка'],
  ['preview/', 'Изолированный WebView без @JavascriptInterface, перехват локальных ресурсов и JS-консоль'],
  ['diagnostics/', 'Настоящий анализатор JSON, XML/HTML, парных скобок и отступов YAML'],
  ['settings/', 'Адаптивный SettingsScreen (FlowRow), ProjectSessionStore и DiagnosticsExporter'],
  ['integration/', 'Интерфейсы ИИ (AiProvider, DiffEngine, ToolRegistry и др.) и KotoBridgeContract IPC'],
  ['ui/ + navigation/', 'ConsoleAndPackagesPanel (5 вкладок), FileTreePanel, KotoNavHost с SAF launchers'],
];

const KEY_FILES = [
  { path: '.github/workflows/build.yml', note: 'GitHub Actions: JDK 17 + Python 3.12, тесты, lintDebug и сборка APK' },
  { path: '.github/workflows/release-apk.yml', note: 'Публикация APK при пуше тега v*' },
  { path: 'app/build.gradle.kts', note: 'Chaquopy 17.2 (Python 3.12), Compose, Room, DataStore и Sora Editor 0.23.6 + TextMate' },
  { path: 'app/src/main/python/koto_runner.py', note: 'Мост выполнения CPython 3.12 с потоковым выводом, input() и отменой' },
  { path: 'gradle/libs.versions.toml', note: 'Каталог совместимых версий AGP 8.7.3 / Kotlin 2.0.21 / Chaquopy 17.2.0' },
  { path: 'app/src/main/AndroidManifest.xml', note: 'INTERNET (для PyPI/скриптов), без MANAGE_EXTERNAL_STORAGE' },
  { path: 'BUILD.md', note: 'Сборка, установка на OnePlus Ace 3 и подключение нативных ARM64 пакетов' },
  { path: 'ARCHITECTURE.md', note: 'Описание модулей, безопасности и совместимости пакетов Python' },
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
            Архив Koto-Studio-0.2.zip · {formatRussianFiles(totalAndroidFiles)} · Python 3.12 (Chaquopy 17.2) · Sora + TextMate · API 35
          </p>
        </div>
        <a
          href="/Koto-Studio-0.2.zip"
          download="Koto-Studio-0.2.zip"
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg text-[13px] font-semibold bg-[var(--koto-accent)] text-[var(--koto-accent-fg)] hover:opacity-90 whitespace-nowrap shrink-0"
        >
          <Download className="w-4 h-4" />
          Скачать Koto-Studio-0.2.zip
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
          Файлы <span className="font-mono text-[var(--koto-text)]">.github/workflows/build.yml</span> и <span className="font-mono text-[var(--koto-text)]">release-apk.yml</span> настроены с JDK 17 + Python 3.12 для Chaquopy 17.2 и автоматически собирают <span className="font-mono text-[var(--koto-text)]">koto-studio-android/</span>. Архив <span className="font-mono text-[var(--koto-text)]">Koto-Studio-0.2.zip</span> содержит готовый проект с 17 TextMate-грамматиками.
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
