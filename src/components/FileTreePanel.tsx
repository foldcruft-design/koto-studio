import React, { useMemo, useState } from 'react';
import {
  ChevronDown,
  ChevronRight,
  FileCode2,
  FilePlus2,
  Folder,
  FolderOpen,
  Search,
  Trash2,
  X,
} from 'lucide-react';
import { buildFileTree, formatBytes, formatRussianFiles } from '../core/editorLogic';
import type { FileTreeNode, StudioFile } from '../core/types';

interface FileTreePanelProps {
  projectName: string;
  files: StudioFile[];
  activePath: string | null;
  readOnly?: boolean;
  onSelectFile: (path: string, line?: number) => void;
  onCreateFile: (path: string) => void;
  onDeleteFile: (path: string) => void;
  onCloseMobile?: () => void;
}

export const FileTreePanel: React.FC<FileTreePanelProps> = ({
  projectName,
  files,
  activePath,
  readOnly = false,
  onSelectFile,
  onCreateFile,
  onDeleteFile,
  onCloseMobile,
}) => {
  const [searchMode, setSearchMode] = useState<'name' | 'content'>('name');
  const [query, setQuery] = useState('');
  const [expanded, setExpanded] = useState<Set<string>>(
    () => new Set(['.github', '.github/workflows', 'app', 'app/src', 'app/src/main', 'app/src/main/java', 'app/src/main/java/com', 'app/src/main/java/com/koto', 'app/src/main/java/com/koto/studio', 'gradle']),
  );
  const [creating, setCreating] = useState(false);
  const [newFilePath, setNewFilePath] = useState('');
  const [pendingDelete, setPendingDelete] = useState<string | null>(null);

  const tree = useMemo(() => buildFileTree(files), [files]);

  const filteredByName = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q || searchMode !== 'name') return null;
    return files.filter((f) => f.path.toLowerCase().includes(q));
  }, [files, query, searchMode]);

  const contentHits = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q || searchMode !== 'content') return null;
    const hits: Array<{ path: string; line: number; preview: string }> = [];
    for (const file of files) {
      if (hits.length >= 60) break;
      const lines = file.content.split('\n');
      for (let i = 0; i < lines.length; i++) {
        if (lines[i].toLowerCase().includes(q)) {
          hits.push({ path: file.path, line: i + 1, preview: lines[i].trim().slice(0, 80) });
          if (hits.length >= 60) break;
        }
      }
    }
    return hits;
  }, [files, query, searchMode]);

  const toggleDir = (dirPath: string) => {
    setExpanded((prev) => {
      const next = new Set(prev);
      if (next.has(dirPath)) next.delete(dirPath);
      else next.add(dirPath);
      return next;
    });
  };

  const handleCreateSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = newFilePath.trim();
    if (!trimmed) return;
    onCreateFile(trimmed);
    setNewFilePath('');
    setCreating(false);
  };

  const renderNode = (node: FileTreeNode, depth: number) => {
    const isExpanded = expanded.has(node.path);
    const isActive = !node.isDirectory && node.path === activePath;

    if (node.isDirectory) {
      return (
        <div key={node.path}>
          <button
            type="button"
            onClick={() => toggleDir(node.path)}
            style={{ paddingLeft: `${8 + depth * 12}px` }}
            className="w-full flex items-center gap-1.5 pr-2 py-1.5 text-left text-[13px] hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text-muted)] transition-colors rounded-md"
          >
            {isExpanded ? <ChevronDown className="w-3.5 h-3.5 shrink-0" /> : <ChevronRight className="w-3.5 h-3.5 shrink-0" />}
            {isExpanded ? <FolderOpen className="w-3.5 h-3.5 shrink-0 text-[var(--koto-silver)]" /> : <Folder className="w-3.5 h-3.5 shrink-0 text-[var(--koto-text-subtle)]" />}
            <span className="truncate">{node.name}</span>
          </button>
          {isExpanded && node.children.map((child) => renderNode(child, depth + 1))}
        </div>
      );
    }

    return (
      <div
        key={node.path}
        className={`group flex items-center rounded-md transition-colors ${
          isActive ? 'bg-[var(--koto-surface-hover)] text-[var(--koto-text)]' : 'text-[var(--koto-text-muted)] hover:bg-[var(--koto-surface)]'
        }`}
      >
        <button
          type="button"
          onClick={() => {
            onSelectFile(node.path);
            onCloseMobile?.();
          }}
          style={{ paddingLeft: `${22 + depth * 12}px` }}
          className="flex-1 min-w-0 flex items-center gap-1.5 py-1.5 pr-1 text-left text-[12.5px] font-mono"
        >
          <FileCode2 className="w-3.5 h-3.5 shrink-0 opacity-70" />
          <span className="truncate">{node.name}</span>
        </button>
        <span className="text-[10.5px] font-mono tabular-nums text-[var(--koto-text-subtle)] pr-1.5 group-hover:hidden">
          {formatBytes(node.size)}
        </span>
        {!readOnly && (
          <button
            type="button"
            aria-label={`Удалить ${node.name}`}
            onClick={() => setPendingDelete(node.path)}
            className="hidden group-hover:flex p-1 mr-1 rounded hover:text-[var(--koto-error)] text-[var(--koto-text-subtle)]"
          >
            <Trash2 className="w-3.5 h-3.5" />
          </button>
        )}
      </div>
    );
  };

  return (
    <aside className="flex flex-col h-full bg-[var(--koto-bg-elevated)] border-r border-[var(--koto-border)] select-none">
      <div className="flex items-center justify-between gap-2 px-3 py-2.5 border-b border-[var(--koto-border)]">
        <div className="min-w-0">
          <p className="text-[13px] font-semibold truncate text-[var(--koto-text)]">{projectName}</p>
          <p className="text-[11px] text-[var(--koto-text-subtle)] tabular-nums">
            {formatRussianFiles(files.length)}{readOnly ? ' · только чтение' : ''}
          </p>
        </div>
        <div className="flex items-center gap-1 shrink-0">
          {!readOnly && (
            <button
              type="button"
              aria-label="Создать файл"
              onClick={() => setCreating((v) => !v)}
              className="p-1.5 rounded-md hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text-muted)]"
            >
              <FilePlus2 className="w-4 h-4" />
            </button>
          )}
          {onCloseMobile && (
            <button
              type="button"
              aria-label="Закрыть дерево файлов"
              onClick={onCloseMobile}
              className="p-1.5 rounded-md hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text-muted)] lg:hidden"
            >
              <X className="w-4 h-4" />
            </button>
          )}
        </div>
      </div>

      <div className="px-2.5 py-2 border-b border-[var(--koto-border)] space-y-2">
        <div className="relative">
          <Search className="w-3.5 h-3.5 absolute left-2.5 top-1/2 -translate-y-1/2 text-[var(--koto-text-subtle)]" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={searchMode === 'name' ? 'Поиск файла…' : 'Поиск по коду…'}
            aria-label="Поиск в проекте"
            className="w-full pl-8 pr-2.5 py-1.5 text-[12px] rounded-md bg-[var(--koto-surface)] border border-[var(--koto-border)] text-[var(--koto-text)] placeholder:text-[var(--koto-text-subtle)]"
          />
        </div>
        <div className="grid grid-cols-2 gap-1 p-0.5 rounded-md bg-[var(--koto-surface)]">
          <button
            type="button"
            onClick={() => setSearchMode('name')}
            className={`py-1 text-[11px] font-medium rounded transition-colors ${
              searchMode === 'name'
                ? 'bg-[var(--koto-bg-elevated)] text-[var(--koto-text)]'
                : 'text-[var(--koto-text-subtle)] hover:text-[var(--koto-text)]'
            }`}
          >
            По имени
          </button>
          <button
            type="button"
            onClick={() => setSearchMode('content')}
            className={`py-1 text-[11px] font-medium rounded transition-colors ${
              searchMode === 'content'
                ? 'bg-[var(--koto-bg-elevated)] text-[var(--koto-text)]'
                : 'text-[var(--koto-text-subtle)] hover:text-[var(--koto-text)]'
            }`}
          >
            По коду
          </button>
        </div>
      </div>

      {creating && (
        <form onSubmit={handleCreateSubmit} className="px-2.5 py-2 border-b border-[var(--koto-border)] flex gap-1.5">
          <input
            type="text"
            value={newFilePath}
            onChange={(e) => setNewFilePath(e.target.value)}
            placeholder="src/helper.js"
            aria-label="Путь нового файла"
            autoFocus
            className="flex-1 min-w-0 px-2 py-1 text-[12px] font-mono rounded bg-[var(--koto-surface)] border border-[var(--koto-border)] text-[var(--koto-text)]"
          />
          <button
            type="submit"
            className="px-2.5 py-1 text-[11.5px] font-medium rounded bg-[var(--koto-accent)] text-[var(--koto-accent-fg)]"
          >
            Ок
          </button>
        </form>
      )}

      {pendingDelete && (
        <div className="px-3 py-2 border-b border-[var(--koto-border)] bg-[var(--koto-error-bg)] text-[12px]">
          <p className="text-[var(--koto-text)] mb-1.5 truncate">Удалить {pendingDelete}?</p>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => {
                onDeleteFile(pendingDelete);
                setPendingDelete(null);
              }}
              className="px-2.5 py-1 rounded text-[11px] font-medium bg-[var(--koto-error)] text-white"
            >
              Удалить
            </button>
            <button
              type="button"
              onClick={() => setPendingDelete(null)}
              className="px-2.5 py-1 rounded text-[11px] font-medium text-[var(--koto-text-muted)] hover:text-[var(--koto-text)]"
            >
              Отмена
            </button>
          </div>
        </div>
      )}

      <div className="flex-1 overflow-y-auto koto-scroll px-1.5 py-1.5">
        {filteredByName ? (
          filteredByName.length === 0 ? (
            <p className="px-3 py-6 text-[12px] text-[var(--koto-text-subtle)] text-center">Файлы не найдены</p>
          ) : (
            filteredByName.map((file) => (
              <button
                key={file.path}
                type="button"
                onClick={() => {
                  onSelectFile(file.path);
                  onCloseMobile?.();
                }}
                className="w-full text-left px-2.5 py-1.5 rounded-md hover:bg-[var(--koto-surface-hover)] text-[12px] font-mono text-[var(--koto-text)] truncate"
              >
                {file.path}
              </button>
            ))
          )
        ) : contentHits ? (
          contentHits.length === 0 ? (
            <p className="px-3 py-6 text-[12px] text-[var(--koto-text-subtle)] text-center">Совпадений в коде нет</p>
          ) : (
            contentHits.map((hit, idx) => (
              <button
                key={`${hit.path}:${hit.line}:${idx}`}
                type="button"
                onClick={() => {
                  onSelectFile(hit.path, hit.line);
                  onCloseMobile?.();
                }}
                className="w-full text-left px-2.5 py-1.5 rounded-md hover:bg-[var(--koto-surface-hover)] block"
              >
                <span className="block text-[11.5px] font-mono text-[var(--koto-silver)] truncate">
                  {hit.path}:{hit.line}
                </span>
                <span className="block text-[11px] font-mono text-[var(--koto-text-subtle)] truncate">
                  {hit.preview}
                </span>
              </button>
            ))
          )
        ) : (
          tree.map((node) => renderNode(node, 0))
        )}
      </div>
    </aside>
  );
};
