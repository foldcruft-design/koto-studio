import React from 'react';
import { Download } from 'lucide-react';
import { formatRussianSpaces } from '../core/editorLogic';
import type {
  AppThemeMode,
  EditorFontMode,
  StudioSettings,
  SyntaxSchemeMode,
} from '../core/types';

interface SettingsViewProps {
  settings: StudioSettings;
  onUpdate: (patch: Partial<StudioSettings>) => void;
  onExportDiagnostics: () => void;
}

export const SettingsView: React.FC<SettingsViewProps> = ({
  settings,
  onUpdate,
  onExportDiagnostics,
}) => {
  const themes: Array<{ id: AppThemeMode; label: string }> = [
    { id: 'dark', label: 'Тёмная (Графит)' },
    { id: 'light', label: 'Светлая' },
    { id: 'amoled', label: 'AMOLED' },
  ];

  const schemes: Array<{ id: SyntaxSchemeMode; label: string }> = [
    { id: 'graphite', label: 'Koto Graphite' },
    { id: 'nord', label: 'Nord Silver' },
    { id: 'minimal', label: 'Minimal Mono' },
  ];

  const fonts: Array<{ id: EditorFontMode; label: string }> = [
    { id: 'jetbrains', label: 'JetBrains Mono' },
    { id: 'system-mono', label: 'Системный моно' },
  ];

  const toggles: Array<{ key: keyof StudioSettings; label: string; hint: string }> = [
    { key: 'autoIndent', label: 'Автоматические отступы', hint: 'Сохранять отступ и добавлять уровень после { ( :' },
    { key: 'autoSave', label: 'Автосохранение', hint: 'Фиксировать правки в локальном хранилище автоматически' },
    { key: 'wordWrap', label: 'Перенос длинных строк', hint: 'Переносить строки по ширине редактора' },
    { key: 'showLineNumbers', label: 'Нумерация строк', hint: 'Показывать номера строк и индикаторы диагностики' },
    { key: 'highlightCurrentLine', label: 'Подсветка текущей строки', hint: 'Выделять активную строку с курсором' },
    { key: 'autoClosePairs', label: 'Автозакрытие скобок и кавычек', hint: 'Добавлять закрывающую пару при вводе' },
  ];

  return (
    <div className="max-w-3xl mx-auto w-full px-4 sm:px-6 py-8 space-y-8">
      <div className="pb-5 border-b border-[var(--koto-border)]">
        <h1 className="text-[26px] font-semibold tracking-tight text-[var(--koto-text)]">
          Настройки
        </h1>
        <p className="text-[13.5px] text-[var(--koto-text-muted)] mt-1">
          Все параметры применяются мгновенно и сохраняются после перезапуска.
        </p>
      </div>

      {/* Theme */}
      <section className="space-y-3">
        <h2 className="text-[15px] font-semibold text-[var(--koto-text)]">Тема оформления</h2>
        <div className="inline-flex flex-wrap gap-1 p-1 rounded-lg bg-[var(--koto-surface)]">
          {themes.map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => onUpdate({ themeMode: t.id })}
              className={`px-3.5 py-1.5 rounded-md text-[12.5px] font-medium transition-colors whitespace-nowrap ${
                settings.themeMode === t.id
                  ? 'bg-[var(--koto-bg-elevated)] text-[var(--koto-text)]'
                  : 'text-[var(--koto-text-muted)] hover:text-[var(--koto-text)]'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </section>

      {/* Syntax Scheme */}
      <section className="space-y-3">
        <h2 className="text-[15px] font-semibold text-[var(--koto-text)]">Цветовая схема синтаксиса</h2>
        <div className="inline-flex flex-wrap gap-1 p-1 rounded-lg bg-[var(--koto-surface)]">
          {schemes.map((s) => (
            <button
              key={s.id}
              type="button"
              onClick={() => onUpdate({ syntaxScheme: s.id })}
              className={`px-3.5 py-1.5 rounded-md text-[12.5px] font-medium transition-colors whitespace-nowrap ${
                settings.syntaxScheme === s.id
                  ? 'bg-[var(--koto-bg-elevated)] text-[var(--koto-text)]'
                  : 'text-[var(--koto-text-muted)] hover:text-[var(--koto-text)]'
              }`}
            >
              {s.label}
            </button>
          ))}
        </div>
      </section>

      {/* Font & Tab */}
      <section className="grid grid-cols-1 sm:grid-cols-2 gap-6 pt-2">
        <div className="space-y-2">
          <label htmlFor="font-size-slider" className="flex justify-between text-[13px] font-medium text-[var(--koto-text)]">
            <span>Размер шрифта редактора</span>
            <span className="font-mono tabular-nums text-[var(--koto-silver)]">{settings.fontSize} px</span>
          </label>
          <input
            id="font-size-slider"
            type="range"
            min={11}
            max={22}
            value={settings.fontSize}
            onChange={(e) => onUpdate({ fontSize: Number(e.target.value) })}
            className="w-full accent-[var(--koto-silver)]"
          />
        </div>

        <div className="space-y-2">
          <label htmlFor="tab-size-slider" className="flex justify-between text-[13px] font-medium text-[var(--koto-text)]">
            <span>Размер табуляции</span>
            <span className="font-mono tabular-nums text-[var(--koto-silver)]">{formatRussianSpaces(settings.tabSize)}</span>
          </label>
          <input
            id="tab-size-slider"
            type="range"
            min={2}
            max={8}
            step={2}
            value={settings.tabSize}
            onChange={(e) => onUpdate({ tabSize: Number(e.target.value) })}
            className="w-full accent-[var(--koto-silver)]"
          />
        </div>
      </section>

      <section className="space-y-2">
        <h2 className="text-[15px] font-semibold text-[var(--koto-text)]">Шрифт кода</h2>
        <div className="inline-flex gap-1 p-1 rounded-lg bg-[var(--koto-surface)]">
          {fonts.map((f) => (
            <button
              key={f.id}
              type="button"
              onClick={() => onUpdate({ fontFamily: f.id })}
              className={`px-3.5 py-1.5 rounded-md text-[12.5px] font-medium transition-colors whitespace-nowrap ${
                settings.fontFamily === f.id
                  ? 'bg-[var(--koto-bg-elevated)] text-[var(--koto-text)]'
                  : 'text-[var(--koto-text-muted)] hover:text-[var(--koto-text)]'
              }`}
            >
              {f.label}
            </button>
          ))}
        </div>
      </section>

      {/* Switches */}
      <section className="divide-y divide-[var(--koto-border)] border-t border-b border-[var(--koto-border)]">
        {toggles.map((item) => {
          const checked = Boolean(settings[item.key]);
          return (
            <div key={item.key} className="flex items-center justify-between gap-4 py-3.5">
              <div>
                <p className="text-[13.5px] font-medium text-[var(--koto-text)]">{item.label}</p>
                <p className="text-[12px] text-[var(--koto-text-muted)]">{item.hint}</p>
              </div>
              <button
                type="button"
                role="switch"
                aria-checked={checked}
                aria-label={item.label}
                onClick={() => onUpdate({ [item.key]: !checked } as Partial<StudioSettings>)}
                className={`relative w-11 h-6 rounded-full shrink-0 transition-colors ${
                  checked ? 'bg-[var(--koto-accent)]' : 'bg-[var(--koto-surface-hover)]'
                }`}
              >
                <span
                  className={`block w-4 h-4 rounded-full transition-transform ${
                    checked
                      ? 'translate-x-6 bg-[var(--koto-accent-fg)]'
                      : 'translate-x-1 bg-[var(--koto-text-muted)]'
                  }`}
                />
              </button>
            </div>
          );
        })}
      </section>

      <section className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pt-2">
        <div>
          <h2 className="text-[14px] font-semibold text-[var(--koto-text)]">Экспорт диагностики</h2>
          <p className="text-[12px] text-[var(--koto-text-muted)]">
            Сохранить конфигурацию среды и настройки редактора в JSON-отчёт.
          </p>
        </div>
        <button
          type="button"
          onClick={onExportDiagnostics}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg text-[13px] font-medium bg-[var(--koto-surface)] hover:bg-[var(--koto-surface-hover)] border border-[var(--koto-border)] text-[var(--koto-text)] whitespace-nowrap shrink-0"
        >
          <Download className="w-4 h-4" />
          Экспортировать
        </button>
      </section>
    </div>
  );
};
