# Архитектура Koto Studio 0.2

Проект построен по схеме **MVVM + Clean Subsystem Separation** (Kotlin Coroutines, StateFlow, Room, DataStore, Storage Access Framework, Chaquopy 17.2, Sora Editor 0.23.6 + TextMate).

## Пакеты `app/src/main/java/com/koto/studio/`

| Пакет | Назначение |
| --- | --- |
| `core/` | `AppResult`, диспетчеры корутин, безопасные операции с путями (`FileSafetyUtils`), хоткеи, контроль производительности |
| `domain/` | Модели `CodeLanguage`, `ProjectRecord`, `EditorTab`, `DiagnosticItem`, `StudioSettings`, `RuntimeModels` |
| `data/` | Room БД (`projects`, `file_history`, `unsaved_drafts`), DataStore для настроек, реализации репозиториев |
| `editor/` | `TextMateManager` (17 офлайн-грамматик + 3 темы), `SoraCodeEditorHost`, детектор 19 языков, поиск/замена, Undo/Redo, чтение больших файлов |
| `python/` | `PythonRuntimeManager` и мост `koto_runner.py` (Chaquopy CPython 3.12, `stdout`/`stderr`, интерактивный `input()`, `sys.settrace` стоп, `cwd`, `argv`) |
| `runtime/` | `EntryFileSelector` (автооткрытие `main.py`/`index.html`), `RunManager` (маршрутизация запуска и конфигурации) |
| `packages/` | `RequirementsParser`, `PyPiClient`, `WheelInstaller` (SHA-256, Zip Slip защита, `.koto-venv/site-packages`), `PackageManagerController` |
| `projects/` | `ProjectManager`, 9 шаблонов проектов, `SafeZipManager`, бэкапы, обнаружение конфликтов |
| `filesystem/` | `SafFileTreeManager`, `ProjectFileOps` (create/rename/copy/move), поиск по имени и содержимому, сортировка узлов |
| `preview/` | Изолированный WebView (`WebPreviewHost`) без `@JavascriptInterface` |
| `diagnostics/` | Реальный анализатор JSON, XML/HTML, скобок, строк и отступов YAML |
| `settings/` | `SettingsViewModel`, адаптивный `SettingsScreen` (`FlowRow`), `ProjectSessionStore`, `DiagnosticsExporter` |
| `integration/` | Контракты будущей ИИ-системы и IPC-контракт `KotoBridgeContract` |
| `ui/` | Дизайн-система Koto Studio, `ConsoleAndPackagesPanel` (5 вкладок), `FileTreePanel`, `HomeScreen`, `EditorWorkspaceScreen`, `WebPreviewScreen` |
| `navigation/` | `KotoNavHost` с SAF launchers, восстановлением сессий и полным обновлением дерева файлов |

## Безопасность

- Нет `MANAGE_EXTERNAL_STORAGE` — используется SAF (`OpenDocumentTree`, `OpenDocument`, `CreateDocument`).
- Разрешение `INTERNET` используется исключительно для PyPI и пользовательских Python-скриптов.
- Защита от Zip Slip (`canonicalPath`) при импорте ZIP и установке `.whl`.
- Проверка SHA-256 при установке колёс с PyPI.
- Web Preview без привилегированных `@JavascriptInterface`.
