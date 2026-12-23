import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  ChevronDown,
  ChevronRight,
  CornerDownLeft,
  Hash,
  MessageSquareCode,
  Redo2,
  Save,
  Search,
  Undo2,
  X,
} from 'lucide-react';
import {
  detectFoldRegions,
  findMatches,
  replaceAllMatches,
  toggleCommentForLines,
} from '../core/editorLogic';
import { getLanguageSpec, tokenizeLine } from '../core/languages';
import type {
  DiagnosticItem,
  EditorTab,
  StudioSettings,
  SyntaxTokenKind,
} from '../core/types';

interface CodeEditorPaneProps {
  tab: EditorTab;
  settings: StudioSettings;
  diagnostics: DiagnosticItem[];
  jumpToLine?: { line: number; token: number } | null;
  readOnly?: boolean;
  onChangeContent: (next: string) => void;
  onSave: () => void;
  onCursorLineChange: (line: number) => void;
}

const TOKEN_COLOR: Record<SyntaxTokenKind, string> = {
  plain: 'var(--koto-text)',
  keyword: 'var(--syn-keyword)',
  type: 'var(--syn-type)',
  string: 'var(--syn-string)',
  number: 'var(--syn-number)',
  comment: 'var(--syn-comment)',
  annotation: 'var(--syn-annotation)',
  tag: 'var(--syn-tag)',
  attr: 'var(--syn-attr)',
  punct: 'var(--syn-punct)',
};

const AUTO_CLOSE: Record<string, string> = {
  '(': ')',
  '{': '}',
  '[': ']',
  '"': '"',
  "'": "'",
};

export const CodeEditorPane: React.FC<CodeEditorPaneProps> = ({
  tab,
  settings,
  diagnostics,
  jumpToLine,
  readOnly = false,
  onChangeContent,
  onSave,
  onCursorLineChange,
}) => {
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);
  const highlightRef = useRef<HTMLPreElement | null>(null);
  const gutterRef = useRef<HTMLDivElement | null>(null);

  const [undoStack, setUndoStack] = useState<string[]>([]);
  const [redoStack, setRedoStack] = useState<string[]>([]);
  const [showFind, setShowFind] = useState(false);
  const [findQuery, setFindQuery] = useState('');
  const [replaceQuery, setReplaceQuery] = useState('');
  const [wholeWord, setWholeWord] = useState(false);
  const [caseSensitive, setCaseSensitive] = useState(false);
  const [showGoTo, setShowGoTo] = useState(false);
  const [goToValue, setGoToValue] = useState('');
  const [foldedLines, setFoldedLines] = useState<Set<number>>(new Set());

  const lines = useMemo(() => tab.content.split('\n'), [tab.content]);
  const foldRegions = useMemo(() => detectFoldRegions(tab.content), [tab.content]);
  const langSpec = getLanguageSpec(tab.language);

  const errorLines = useMemo(() => {
    const map = new Map<number, 'error' | 'warning'>();
    for (const d of diagnostics) {
      if (d.severity === 'error' || !map.has(d.line)) {
        map.set(d.line, d.severity);
      }
    }
    return map;
  }, [diagnostics]);

  const matches = useMemo(
    () =>
      findMatches(tab.content, {
        query: findQuery,
        replacement: replaceQuery,
        caseSensitive,
        wholeWord,
        useRegex: false,
      }),
    [tab.content, findQuery, replaceQuery, caseSensitive, wholeWord],
  );

  // Clear history when switching file
  useEffect(() => {
    setUndoStack([]);
    setRedoStack([]);
    setFoldedLines(new Set());
  }, [tab.projectId, tab.path]);

  // Jump to line when requested from diagnostics or search
  useEffect(() => {
    if (!jumpToLine || !textareaRef.current) return;
    const lineHeight = settings.fontSize * 1.65;
    const targetTop = Math.max(0, (jumpToLine.line - 3) * lineHeight);
    textareaRef.current.scrollTop = targetTop;
    if (highlightRef.current) highlightRef.current.scrollTop = targetTop;
    if (gutterRef.current) gutterRef.current.scrollTop = targetTop;
    onCursorLineChange(jumpToLine.line);
  }, [jumpToLine, settings.fontSize, onCursorLineChange]);

  const pushEdit = (next: string) => {
    if (next === tab.content || readOnly) return;
    setUndoStack((prev) => [...prev.slice(-99), tab.content]);
    setRedoStack([]);
    onChangeContent(next);
  };

  const handleUndo = () => {
    if (undoStack.length === 0 || readOnly) return;
    const prev = undoStack[undoStack.length - 1];
    setUndoStack((s) => s.slice(0, -1));
    setRedoStack((s) => [...s, tab.content]);
    onChangeContent(prev);
  };

  const handleRedo = () => {
    if (redoStack.length === 0 || readOnly) return;
    const next = redoStack[redoStack.length - 1];
    setRedoStack((s) => s.slice(0, -1));
    setUndoStack((s) => [...s, tab.content]);
    onChangeContent(next);
  };

  const syncScroll = () => {
    const el = textareaRef.current;
    if (!el) return;
    if (highlightRef.current) {
      highlightRef.current.scrollTop = el.scrollTop;
      highlightRef.current.scrollLeft = el.scrollLeft;
    }
    if (gutterRef.current) {
      gutterRef.current.scrollTop = el.scrollTop;
    }
  };

  const updateCursorLine = () => {
    const el = textareaRef.current;
    if (!el) return;
    const line = el.value.slice(0, el.selectionStart).split('\n').length;
    onCursorLineChange(line);
  };

  const insertAtCursor = (snippet: string, moveOffset = snippet.length) => {
    if (readOnly) return;
    const el = textareaRef.current;
    if (!el) {
      pushEdit(tab.content + snippet);
      return;
    }
    const start = el.selectionStart;
    const end = el.selectionEnd;
    const next = tab.content.slice(0, start) + snippet + tab.content.slice(end);
    pushEdit(next);
    requestAnimationFrame(() => {
      el.focus();
      el.setSelectionRange(start + moveOffset, start + moveOffset);
      updateCursorLine();
    });
  };

  const moveCursor = (delta: number) => {
    const el = textareaRef.current;
    if (!el) return;
    const nextPos = Math.max(0, Math.min(tab.content.length, el.selectionStart + delta));
    el.focus();
    el.setSelectionRange(nextPos, nextPos);
    updateCursorLine();
  };

  const handleToggleComment = () => {
    if (readOnly) return;
    const el = textareaRef.current;
    const startLine = el ? tab.content.slice(0, el.selectionStart).split('\n').length : tab.cursorLine;
    const endLine = el ? tab.content.slice(0, el.selectionEnd).split('\n').length : tab.cursorLine;
    pushEdit(toggleCommentForLines(tab.content, startLine, endLine, tab.language));
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    const ctrl = e.ctrlKey || e.metaKey;
    if (ctrl && e.key.toLowerCase() === 's') {
      e.preventDefault();
      onSave();
      return;
    }
    if (ctrl && e.key.toLowerCase() === 'f') {
      e.preventDefault();
      setShowFind((v) => !v);
      return;
    }
    if (ctrl && e.key.toLowerCase() === 'g') {
      e.preventDefault();
      setShowGoTo((v) => !v);
      return;
    }
    if (ctrl && e.key === '/') {
      e.preventDefault();
      handleToggleComment();
      return;
    }
    if (ctrl && e.key.toLowerCase() === 'z' && !e.shiftKey) {
      e.preventDefault();
      handleUndo();
      return;
    }
    if (ctrl && (e.key.toLowerCase() === 'y' || (e.key.toLowerCase() === 'z' && e.shiftKey))) {
      e.preventDefault();
      handleRedo();
      return;
    }
    if (readOnly) return;

    if (e.key === 'Tab') {
      e.preventDefault();
      insertAtCursor(' '.repeat(settings.tabSize));
      return;
    }
    if (e.key === 'Enter' && settings.autoIndent) {
      e.preventDefault();
      const el = e.currentTarget;
      const before = tab.content.slice(0, el.selectionStart);
      const currentLine = before.split('\n').pop() ?? '';
      const baseIndent = currentLine.match(/^\s*/)?.[0] ?? '';
      const extra = /[{(:]$/.test(currentLine.trimEnd()) ? ' '.repeat(settings.tabSize) : '';
      insertAtCursor(`\n${baseIndent}${extra}`);
      return;
    }
    if (settings.autoClosePairs && AUTO_CLOSE[e.key] && e.currentTarget.selectionStart === e.currentTarget.selectionEnd) {
      e.preventDefault();
      insertAtCursor(`${e.key}${AUTO_CLOSE[e.key]}`, 1);
    }
  };

  const handleReplaceAll = () => {
    if (!findQuery || readOnly) return;
    const res = replaceAllMatches(tab.content, {
      query: findQuery,
      replacement: replaceQuery,
      caseSensitive,
      wholeWord,
      useRegex: false,
    });
    if (res.count > 0) pushEdit(res.text);
  };

  const handleGoToSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const target = Math.max(1, Math.min(lines.length, Number(goToValue) || 1));
    onCursorLineChange(target);
    if (textareaRef.current) {
      const top = Math.max(0, (target - 3) * settings.fontSize * 1.65);
      textareaRef.current.scrollTop = top;
      syncScroll();
    }
    setShowGoTo(false);
    setGoToValue('');
  };

  const toggleFold = (lineNo: number) => {
    setFoldedLines((prev) => {
      const next = new Set(prev);
      if (next.has(lineNo)) next.delete(lineNo);
      else next.add(lineNo);
      return next;
    });
  };

  const schemeClass =
    settings.syntaxScheme === 'nord'
      ? 'scheme-nord'
      : settings.syntaxScheme === 'minimal'
        ? 'scheme-minimal'
        : '';

  const fontStack =
    settings.fontFamily === 'jetbrains'
      ? '"JetBrains Mono", ui-monospace, SFMono-Regular, monospace'
      : 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace';

  const devKeys: Array<{ label: string; action: () => void; aria: string }> = [
    { label: 'Tab', action: () => insertAtCursor(' '.repeat(settings.tabSize)), aria: 'Вставить отступ' },
    { label: '{', action: () => insertAtCursor(settings.autoClosePairs ? '{}' : '{', 1), aria: 'Вставить фигурную скобку' },
    { label: '}', action: () => insertAtCursor('}'), aria: 'Закрыть фигурную скобку' },
    { label: '(', action: () => insertAtCursor(settings.autoClosePairs ? '()' : '(', 1), aria: 'Вставить круглую скобку' },
    { label: ')', action: () => insertAtCursor(')'), aria: 'Закрыть круглую скобку' },
    { label: '[', action: () => insertAtCursor(settings.autoClosePairs ? '[]' : '[', 1), aria: 'Вставить квадратную скобку' },
    { label: ']', action: () => insertAtCursor(']'), aria: 'Закрыть квадратную скобку' },
    { label: ';', action: () => insertAtCursor(';'), aria: 'Точка с запятой' },
    { label: '"', action: () => insertAtCursor(settings.autoClosePairs ? '""' : '"', 1), aria: 'Двойная кавычка' },
    { label: "'", action: () => insertAtCursor(settings.autoClosePairs ? "''" : "'", 1), aria: 'Одинарная кавычка' },
    { label: '=', action: () => insertAtCursor(' = '), aria: 'Оператор равно' },
    { label: '->', action: () => insertAtCursor(' -> '), aria: 'Стрелка Kotlin' },
    { label: '←', action: () => moveCursor(-1), aria: 'Курсор влево' },
    { label: '→', action: () => moveCursor(1), aria: 'Курсор вправо' },
  ];

  const lineHeightPx = Math.round(settings.fontSize * 1.65);

  return (
    <div className={`flex flex-col h-full min-h-0 ${schemeClass}`}>
      {/* Compact Editor Toolbar */}
      <div className="flex items-center justify-between gap-2 px-3 py-1.5 border-b border-[var(--koto-border)] bg-[var(--koto-bg-elevated)] text-[12px]">
        <div className="flex items-center gap-2 min-w-0 text-[var(--koto-text-muted)]">
          <span className="font-mono text-[var(--koto-text)] truncate">{tab.path}</span>
          <span aria-hidden="true">·</span>
          <span className="shrink-0">{langSpec.displayName}</span>
          {readOnly && (
            <>
              <span aria-hidden="true">·</span>
              <span className="shrink-0 text-[var(--koto-text-subtle)]">просмотр</span>
            </>
          )}
        </div>
        <div className="flex items-center gap-1 shrink-0">
          <button
            type="button"
            onClick={() => setShowFind((v) => !v)}
            aria-label="Поиск и замена"
            className="p-1.5 rounded hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text-muted)]"
          >
            <Search className="w-3.5 h-3.5" />
          </button>
          <button
            type="button"
            onClick={() => setShowGoTo((v) => !v)}
            aria-label="Перейти к строке"
            className="p-1.5 rounded hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text-muted)]"
          >
            <Hash className="w-3.5 h-3.5" />
          </button>
          {!readOnly && (
            <>
              <button
                type="button"
                onClick={handleToggleComment}
                aria-label="Комментировать строку"
                className="p-1.5 rounded hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text-muted)]"
              >
                <MessageSquareCode className="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                onClick={handleUndo}
                disabled={undoStack.length === 0}
                aria-label="Отменить"
                className="p-1.5 rounded hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text-muted)] disabled:opacity-35"
              >
                <Undo2 className="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                onClick={handleRedo}
                disabled={redoStack.length === 0}
                aria-label="Повторить"
                className="p-1.5 rounded hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text-muted)] disabled:opacity-35"
              >
                <Redo2 className="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                onClick={onSave}
                aria-label="Сохранить файл"
                className="inline-flex items-center gap-1 px-2.5 py-1 rounded text-[11.5px] font-medium bg-[var(--koto-surface)] hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text)] whitespace-nowrap shrink-0"
              >
                <Save className="w-3.5 h-3.5" />
                Сохранить
              </button>
            </>
          )}
        </div>
      </div>

      {/* Find & Replace overlay bar */}
      {showFind && (
        <div className="koto-glass flex flex-wrap items-center gap-2 px-3 py-2 border-b border-[var(--koto-border)]">
          <input
            type="text"
            value={findQuery}
            onChange={(e) => setFindQuery(e.target.value)}
            placeholder="Найти…"
            aria-label="Строка поиска"
            autoFocus
            className="w-44 px-2.5 py-1 text-[12px] font-mono rounded bg-[var(--koto-surface)] border border-[var(--koto-border)] text-[var(--koto-text)]"
          />
          {!readOnly && (
            <input
              type="text"
              value={replaceQuery}
              onChange={(e) => setReplaceQuery(e.target.value)}
              placeholder="Заменить на…"
              aria-label="Строка замены"
              className="w-44 px-2.5 py-1 text-[12px] font-mono rounded bg-[var(--koto-surface)] border border-[var(--koto-border)] text-[var(--koto-text)]"
            />
          )}
          <button
            type="button"
            onClick={() => setCaseSensitive((v) => !v)}
            className={`px-2 py-1 text-[11px] rounded font-mono ${caseSensitive ? 'bg-[var(--koto-accent)] text-[var(--koto-accent-fg)]' : 'bg-[var(--koto-surface)] text-[var(--koto-text-muted)]'}`}
          >
            Aa
          </button>
          <button
            type="button"
            onClick={() => setWholeWord((v) => !v)}
            className={`px-2 py-1 text-[11px] rounded font-mono ${wholeWord ? 'bg-[var(--koto-accent)] text-[var(--koto-accent-fg)]' : 'bg-[var(--koto-surface)] text-[var(--koto-text-muted)]'}`}
          >
            \b
          </button>
          <span className="text-[11.5px] font-mono tabular-nums text-[var(--koto-text-muted)]">
            {matches.length} совп.
          </span>
          {!readOnly && (
            <button
              type="button"
              onClick={handleReplaceAll}
              className="px-2.5 py-1 text-[11.5px] font-medium rounded bg-[var(--koto-surface-hover)] text-[var(--koto-text)]"
            >
              Заменить всё
            </button>
          )}
          <button
            type="button"
            onClick={() => setShowFind(false)}
            aria-label="Закрыть поиск"
            className="ml-auto p-1 rounded hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text-muted)]"
          >
            <X className="w-3.5 h-3.5" />
          </button>
        </div>
      )}

      {showGoTo && (
        <form
          onSubmit={handleGoToSubmit}
          className="koto-glass flex items-center gap-2 px-3 py-1.5 border-b border-[var(--koto-border)]"
        >
          <label htmlFor="goto-line-input" className="text-[12px] text-[var(--koto-text-muted)]">
            Перейти к строке (1–{lines.length}):
          </label>
          <input
            id="goto-line-input"
            type="number"
            min={1}
            max={lines.length}
            value={goToValue}
            onChange={(e) => setGoToValue(e.target.value)}
            autoFocus
            className="w-24 px-2 py-1 text-[12px] font-mono rounded bg-[var(--koto-surface)] border border-[var(--koto-border)] text-[var(--koto-text)]"
          />
          <button
            type="submit"
            className="inline-flex items-center gap-1 px-2.5 py-1 text-[11.5px] font-medium rounded bg-[var(--koto-accent)] text-[var(--koto-accent-fg)]"
          >
            <CornerDownLeft className="w-3 h-3" />
            Перейти
          </button>
          <button
            type="button"
            onClick={() => setShowGoTo(false)}
            aria-label="Закрыть переход к строке"
            className="ml-auto p-1 text-[var(--koto-text-muted)]"
          >
            <X className="w-3.5 h-3.5" />
          </button>
        </form>
      )}

      {/* Main Editor Canvas */}
      <div className="relative flex-1 min-h-0 flex bg-[var(--koto-editor-bg)] overflow-hidden">
        {settings.showLineNumbers && (
          <div
            ref={gutterRef}
            aria-hidden="true"
            className="shrink-0 overflow-hidden select-none bg-[var(--koto-editor-gutter)] border-r border-[var(--koto-border)] py-3 text-right pr-2 pl-2"
            style={{ fontFamily: fontStack, fontSize: `${settings.fontSize}px`, lineHeight: `${lineHeightPx}px`, minWidth: '56px' }}
          >
            {lines.map((_, idx) => {
              const lineNo = idx + 1;
              const isCurrent = settings.highlightCurrentLine && tab.cursorLine === lineNo;
              const severity = errorLines.get(lineNo);
              const hasFold = foldRegions.has(lineNo);
              const isFolded = foldedLines.has(lineNo);
              return (
                <div
                  key={lineNo}
                  className={`flex items-center justify-end gap-1 tabular-nums ${
                    severity === 'error'
                      ? 'text-[var(--koto-error)] font-semibold'
                      : severity === 'warning'
                        ? 'text-[var(--koto-warn)]'
                        : isCurrent
                          ? 'text-[var(--koto-text)] font-medium'
                          : 'text-[var(--koto-text-subtle)]'
                  }`}
                  style={{ height: `${lineHeightPx}px` }}
                >
                  {hasFold ? (
                    <button
                      type="button"
                      tabIndex={-1}
                      onClick={() => toggleFold(lineNo)}
                      className="pointer-events-auto opacity-70 hover:opacity-100"
                    >
                      {isFolded ? <ChevronRight className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                    </button>
                  ) : (
                    <span className="w-3" />
                  )}
                  <span>{lineNo}</span>
                </div>
              );
            })}
          </div>
        )}

        <div className="relative flex-1 min-w-0 overflow-hidden">
          <pre
            ref={highlightRef}
            aria-hidden="true"
            className={`absolute inset-0 m-0 py-3 px-4 overflow-hidden pointer-events-none ${
              settings.wordWrap ? 'whitespace-pre-wrap break-words' : 'whitespace-pre'
            }`}
            style={{ fontFamily: fontStack, fontSize: `${settings.fontSize}px`, lineHeight: `${lineHeightPx}px` }}
          >
            {lines.map((lineText, idx) => {
              const lineNo = idx + 1;
              const isCurrent = settings.highlightCurrentLine && tab.cursorLine === lineNo;
              const tokens = tokenizeLine(lineText, tab.language);
              return (
                <div
                  key={lineNo}
                  style={{
                    minHeight: `${lineHeightPx}px`,
                    backgroundColor: isCurrent ? 'var(--koto-editor-active-line)' : 'transparent',
                  }}
                >
                  {tokens.map((tok, tIdx) => (
                    <span key={tIdx} style={{ color: TOKEN_COLOR[tok.kind] }}>
                      {tok.text}
                    </span>
                  ))}
                  {foldedLines.has(lineNo) && (
                    <span className="ml-2 px-1.5 py-0.5 text-[10px] rounded bg-[var(--koto-surface)] text-[var(--koto-text-muted)]">
                      …{foldRegions.get(lineNo)! - lineNo} строк
                    </span>
                  )}
                  {lineText === '' ? ' ' : null}
                </div>
              );
            })}
          </pre>

          <textarea
            ref={textareaRef}
            value={tab.content}
            readOnly={readOnly}
            spellCheck={false}
            autoCapitalize="off"
            autoComplete="off"
            autoCorrect="off"
            aria-label={`Редактор кода ${tab.fileName}`}
            onChange={(e) => pushEdit(e.target.value)}
            onScroll={syncScroll}
            onClick={updateCursorLine}
            onKeyUp={updateCursorLine}
            onKeyDown={handleKeyDown}
            className={`relative z-10 w-full h-full m-0 py-3 px-4 bg-transparent text-transparent caret-[var(--koto-text)] resize-none outline-none overflow-auto koto-scroll ${
              settings.wordWrap ? 'whitespace-pre-wrap break-words' : 'whitespace-pre'
            }`}
            style={{ fontFamily: fontStack, fontSize: `${settings.fontSize}px`, lineHeight: `${lineHeightPx}px` }}
          />
        </div>
      </div>

      {/* Mobile Developer Keyboard Toolbar */}
      {!readOnly && (
        <div
          className="koto-glass flex items-center gap-1 px-2 py-1.5 border-t border-[var(--koto-border)] overflow-x-auto koto-scroll"
          role="toolbar"
          aria-label="Панель символов разработчика"
        >
          {devKeys.map((k) => (
            <button
              key={k.label}
              type="button"
              aria-label={k.aria}
              onClick={k.action}
              className="min-w-[34px] h-8 px-2 rounded-md font-mono text-[12.5px] bg-[var(--koto-surface)] hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text)] shrink-0 transition-colors"
            >
              {k.label}
            </button>
          ))}
        </div>
      )}
    </div>
  );
};
