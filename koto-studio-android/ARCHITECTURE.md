# Архитектура Koto Studio

Проект построен по схеме **MVVM + Clean Subsystem Separation** (Kotlin Coroutines, StateFlow, Room, DataStore, Storage Access Framework).

## Пакеты `app/src/main/java/com/koto/studio/`

| Пакет | Назначение |
| --- | --- |
| `core/` | `AppResult`, диспетчеры корутин, безопасные операции с путями (`FileSafetyUtils`), хоткеи, контроль производительности |
| `domain/` | Независимые модели (`CodeLanguage`, `Project`, `EditorTab`, `DiagnosticItem`, `StudioSettings`) и интерфейсы репозиториев |
| `data/` | Room БД (`projects`, `file_history`, `unsaved_drafts`), DataStore для настроек, реализации репозиториев |
| `editor/` | Детектор 19 языков, токенизатор подсветки, фолдинг блоков, парные скобки, авто-отступы, комментирование, поиск/замена, Undo/Redo стек, чтение больших файлов, `SoraCodeEditorHost` |
| `projects/` | `ProjectManager`, 9 шаблонов проектов, `SafeZipManager` (Zip Slip защита), бэкапы, обнаружение конфликтов |
| `filesystem/` | `SafFileTreeManager`, асинхронный поиск по имени и содержимому, сортировка узлов |
| `preview/` | Изолированный WebView (`WebPreviewHost`) с перехватом локальных ресурсов и консолью JS-ошибок |
| `diagnostics/` | Реальный анализатор JSON, XML/HTML, скобок, строк и отступов YAML |
| `settings/` | `SettingsViewModel`, экран настроек и экспорт диагностики |
| `integration/` | Контракты будущей ИИ-системы (`AiProvider`, `DiffEngine`, `CodePatch`, `ToolRegistry` и др.) и IPC-контракт `KotoBridgeContract` |
| `ui/` | Дизайн-система Koto Studio (Graphite Dark / Light / AMOLED), компоненты, экраны `HomeScreen`, `EditorWorkspaceScreen`, `WebPreviewScreen` |
| `navigation/` | Маршруты и адаптивная навигация (портрет / ландшафт) |

## Безопасность

- Нет `MANAGE_EXTERNAL_STORAGE` — доступ только к папкам, выбранным пользователем через SAF.
- Защита от Zip Slip (`canonicalPath` проверка) при распаковке архивов.
- Web Preview работает без привилегированных `@JavascriptInterface`, доступ к `content://` и приватным файлам закрыт.
- В репозитории нет API-ключей, паролей и сертификатов подписи.
