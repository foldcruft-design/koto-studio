import React, { useMemo, useState } from 'react';
import { Download, FolderPlus, MoreVertical, Search, Star } from 'lucide-react';
import { formatRussianFiles } from '../core/editorLogic';
import type { StudioProject } from '../core/types';

interface ProjectsViewProps {
  projects: StudioProject[];
  activeProjectId: string;
  onOpenProject: (id: string) => void;
  onCreateNew: () => void;
  onToggleFavorite: (id: string) => void;
  onRenameProject: (id: string, name: string) => void;
  onExportProjectJson: (project: StudioProject) => void;
  onRemoveProject: (id: string) => void;
}

export const ProjectsView: React.FC<ProjectsViewProps> = ({
  projects,
  activeProjectId,
  onOpenProject,
  onCreateNew,
  onToggleFavorite,
  onRenameProject,
  onExportProjectJson,
  onRemoveProject,
}) => {
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState<'all' | 'favorites'>('all');
  const [menuOpenId, setMenuOpenId] = useState<string | null>(null);
  const [renameTarget, setRenameTarget] = useState<{ id: string; value: string } | null>(null);

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    return projects
      .filter((p) => (filter === 'favorites' ? p.isFavorite : true))
      .filter((p) => !q || p.name.toLowerCase().includes(q) || p.language.toLowerCase().includes(q))
      .sort((a, b) => {
        if (a.isFavorite !== b.isFavorite) return a.isFavorite ? -1 : 1;
        return b.modifiedAt - a.modifiedAt;
      });
  }, [projects, search, filter]);

  const formatDate = (ts: number) =>
    new Date(ts).toLocaleString('ru-RU', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });

  return (
    <div className="max-w-5xl mx-auto w-full px-4 sm:px-6 py-8 space-y-6">
      {/* Hero header */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pb-6 border-b border-[var(--koto-border)]">
        <div className="space-y-1.5">
          <h1 className="text-[28px] sm:text-[32px] font-semibold tracking-tight text-[var(--koto-text)] leading-tight [text-wrap:balance]">
            Koto Studio 0.1
          </h1>
          <p className="text-[14px] text-[var(--koto-text-muted)] max-w-2xl">
            Полный Android-проект на Kotlin и Jetpack Compose для OnePlus Ace 3 с готовым Gradle Wrapper, GitHub Actions сборкой APK и рабочим редактором.
          </p>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <button
            type="button"
            onClick={onCreateNew}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg text-[13px] font-semibold bg-[var(--koto-surface)] hover:bg-[var(--koto-surface-hover)] border border-[var(--koto-border)] text-[var(--koto-text)] whitespace-nowrap shrink-0 transition-colors"
          >
            <FolderPlus className="w-4 h-4" />
            Создать проект
          </button>
          <a
            href="/Koto-Studio-0.1.zip"
            download="Koto-Studio-0.1.zip"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg text-[13px] font-semibold bg-[var(--koto-accent)] text-[var(--koto-accent-fg)] hover:opacity-90 whitespace-nowrap shrink-0 transition-opacity"
          >
            <Download className="w-4 h-4" />
            Скачать APK-проект ZIP
          </a>
        </div>
      </div>

      {/* Controls */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="relative flex-1 max-w-md">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-[var(--koto-text-subtle)]" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Поиск по названию или языку…"
            aria-label="Поиск проектов"
            className="w-full pl-9 pr-3 py-2 text-[13px] rounded-lg bg-[var(--koto-bg-elevated)] border border-[var(--koto-border)] text-[var(--koto-text)] placeholder:text-[var(--koto-text-subtle)]"
          />
        </div>
        <div className="inline-flex items-center gap-1 p-1 rounded-lg bg-[var(--koto-surface)] self-start">
          <button
            type="button"
            onClick={() => setFilter('all')}
            className={`px-3 py-1.5 rounded-md text-[12px] font-medium whitespace-nowrap transition-colors ${
              filter === 'all' ? 'bg-[var(--koto-bg-elevated)] text-[var(--koto-text)]' : 'text-[var(--koto-text-muted)]'
            }`}
          >
            Все · <span className="tabular-nums">{projects.length}</span>
          </button>
          <button
            type="button"
            onClick={() => setFilter('favorites')}
            className={`px-3 py-1.5 rounded-md text-[12px] font-medium whitespace-nowrap transition-colors ${
              filter === 'favorites' ? 'bg-[var(--koto-bg-elevated)] text-[var(--koto-text)]' : 'text-[var(--koto-text-muted)]'
            }`}
          >
            Избранные · <span className="tabular-nums">{projects.filter((p) => p.isFavorite).length}</span>
          </button>
        </div>
      </div>

      {/* Project list */}
      <div className="divide-y divide-[var(--koto-border)] border-t border-b border-[var(--koto-border)]">
        {filtered.length === 0 ? (
          <div className="py-12 text-center space-y-2">
            <p className="text-[14px] text-[var(--koto-text-muted)]">Проекты не найдены</p>
            <button
              type="button"
              onClick={() => {
                setSearch('');
                setFilter('all');
              }}
              className="text-[12.5px] font-medium text-[var(--koto-silver)] underline underline-offset-4"
            >
              Сбросить фильтр
            </button>
          </div>
        ) : (
          filtered.map((project) => {
            const isCurrent = project.id === activeProjectId;
            return (
              <div
                key={project.id}
                className="relative flex items-center justify-between gap-4 py-4 px-2 hover:bg-[var(--koto-bg-elevated)] transition-colors"
              >
                <button
                  type="button"
                  onClick={() => onOpenProject(project.id)}
                  className="flex-1 min-w-0 text-left space-y-0.5"
                >
                  <div className="flex items-center gap-2">
                    <span className="text-[15px] font-semibold text-[var(--koto-text)] truncate">
                      {project.name}
                    </span>
                    {isCurrent && (
                      <span className="text-[11px] text-[var(--koto-silver)]">открыт</span>
                    )}
                  </div>
                  <p className="text-[12.5px] text-[var(--koto-text-muted)] tabular-nums">
                    {project.language} · {formatRussianFiles(project.files.length)} · {formatDate(project.modifiedAt)}
                  </p>
                  <p className="text-[11.5px] font-mono text-[var(--koto-text-subtle)] truncate">
                    {project.location}
                  </p>
                </button>

                <div className="flex items-center gap-1 shrink-0">
                  <button
                    type="button"
                    aria-label={project.isFavorite ? `Убрать ${project.name} из избранного` : `Добавить ${project.name} в избранное`}
                    onClick={() => onToggleFavorite(project.id)}
                    className={`p-2 rounded-md hover:bg-[var(--koto-surface-hover)] ${
                      project.isFavorite ? 'text-[var(--koto-silver)]' : 'text-[var(--koto-text-subtle)]'
                    }`}
                  >
                    <Star className="w-4 h-4" fill={project.isFavorite ? 'currentColor' : 'none'} />
                  </button>

                  <div className="relative">
                    <button
                      type="button"
                      aria-label={`Меню проекта ${project.name}`}
                      onClick={() => setMenuOpenId((prev) => (prev === project.id ? null : project.id))}
                      className="p-2 rounded-md hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text-subtle)]"
                    >
                      <MoreVertical className="w-4 h-4" />
                    </button>
                    {menuOpenId === project.id && (
                      <div className="koto-glass absolute right-0 top-10 z-20 w-48 rounded-lg border border-[var(--koto-border-strong)] py-1">
                        {!project.readonlyBundle && (
                          <button
                            type="button"
                            onClick={() => {
                              setMenuOpenId(null);
                              setRenameTarget({ id: project.id, value: project.name });
                            }}
                            className="w-full text-left px-3 py-2 text-[12.5px] hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text)]"
                          >
                            Переименовать
                          </button>
                        )}
                        <button
                          type="button"
                          onClick={() => {
                            setMenuOpenId(null);
                            onExportProjectJson(project);
                          }}
                          className="w-full text-left px-3 py-2 text-[12.5px] hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text)]"
                        >
                          Экспортировать снимок
                        </button>
                        {!project.readonlyBundle && (
                          <button
                            type="button"
                            onClick={() => {
                              setMenuOpenId(null);
                              onRemoveProject(project.id);
                            }}
                            className="w-full text-left px-3 py-2 text-[12.5px] hover:bg-[var(--koto-surface-hover)] text-[var(--koto-error)]"
                          >
                            Убрать из недавних
                          </button>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>

      {renameTarget && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4" role="dialog" aria-modal="true">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (renameTarget.value.trim()) onRenameProject(renameTarget.id, renameTarget.value.trim());
              setRenameTarget(null);
            }}
            className="koto-glass w-full max-w-sm rounded-xl border border-[var(--koto-border-strong)] p-5 space-y-4"
          >
            <h3 className="text-[16px] font-semibold text-[var(--koto-text)]">Переименовать проект</h3>
            <input
              type="text"
              value={renameTarget.value}
              onChange={(e) => setRenameTarget({ ...renameTarget, value: e.target.value })}
              autoFocus
              className="w-full px-3 py-2 text-[13px] rounded-md bg-[var(--koto-surface)] border border-[var(--koto-border)] text-[var(--koto-text)]"
            />
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setRenameTarget(null)}
                className="px-3 py-1.5 text-[12.5px] text-[var(--koto-text-muted)]"
              >
                Отмена
              </button>
              <button
                type="submit"
                className="px-3 py-1.5 text-[12.5px] font-semibold rounded-md bg-[var(--koto-accent)] text-[var(--koto-accent-fg)]"
              >
                Сохранить
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};
