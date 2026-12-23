import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  AlertCircle,
  Download,
  PanelLeft,
  X,
} from 'lucide-react';
import androidBundleRaw from './data/androidProjectFiles.json';
import { analyzeDocument } from './core/diagnostics';
import { DEFAULT_SETTINGS, isSafeRelativePath } from './core/editorLogic';
import { detectLanguageFromPath, getLanguageSpec } from './core/languages';
import { createProjectFromTemplate } from './core/templates';
import type {
  EditorTab,
  ProjectTemplateId,
  StudioProject,
  StudioSettings,
} from './core/types';
import { BuildGuideView } from './components/BuildGuideView';
import { CodeEditorPane } from './components/CodeEditorPane';
import { CreateProjectModal } from './components/CreateProjectModal';
import { FileTreePanel } from './components/FileTreePanel';
import { ProjectsView } from './components/ProjectsView';
import { SettingsView } from './components/SettingsView';
import { WebPreviewPane } from './components/WebPreviewPane';

type WorkspaceSection = 'projects' | 'editor' | 'preview' | 'build' | 'settings';

const SETTINGS_KEY = 'koto_studio_settings_v1';
const CUSTOM_PROJECTS_KEY = 'koto_studio_custom_projects_v1';
const FAVORITES_KEY = 'koto_studio_favorites_v1';

const ANDROID_PROJECT_ID = 'koto-studio-android-0.2';

function buildAndroidProject(): StudioProject {
  const entries = androidBundleRaw as Array<{ path: string; content: string; size: number }>;
  return {
    id: ANDROID_PROJECT_ID,
    name: 'Koto Studio 0.2 (Android)',
    language: 'Kotlin / Compose / Python 3.12',
    location: 'Koto-Studio-0.2.zip · Chaquopy 17.2 · Gradle 8.11.1',
    modifiedAt: new Date('2026-12-23T05:15:00Z').getTime(),
    isFavorite: true,
    templateId: 'android',
    readonlyBundle: true,
    files: entries.map((e) => ({
      path: e.path,
      content: e.content,
      size: e.size,
      updatedAt: new Date('2026-12-23T03:30:00Z').getTime(),
    })),
  };
}

function loadSettings(): StudioSettings {
  try {
    const raw = localStorage.getItem(SETTINGS_KEY);
    if (!raw) return DEFAULT_SETTINGS;
    return { ...DEFAULT_SETTINGS, ...JSON.parse(raw) };
  } catch {
    return DEFAULT_SETTINGS;
  }
}

function loadCustomProjects(): StudioProject[] {
  try {
    const raw = localStorage.getItem(CUSTOM_PROJECTS_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (Array.isArray(parsed) && parsed.length > 0) return parsed;
    }
  } catch {
    // ignore storage errors
  }
  return [createProjectFromTemplate('Koto Web Demo', 'web', new Date('2026-12-23T03:20:00Z').getTime())];
}

function loadFavoriteIds(): string[] {
  try {
    const raw = localStorage.getItem(FAVORITES_KEY);
    if (raw) return JSON.parse(raw);
  } catch {
    // ignore
  }
  return [ANDROID_PROJECT_ID];
}

export default function App() {
  const androidProject = useMemo(() => buildAndroidProject(), []);
  const [customProjects, setCustomProjects] = useState<StudioProject[]>(loadCustomProjects);
  const [favoriteIds, setFavoriteIds] = useState<string[]>(loadFavoriteIds);
  const [settings, setSettings] = useState<StudioSettings>(loadSettings);

  const [section, setSection] = useState<WorkspaceSection>('editor');
  const [activeProjectId, setActiveProjectId] = useState<string>(ANDROID_PROJECT_ID);
  const [tabs, setTabs] = useState<EditorTab[]>(() => {
    const defaultPaths = [
      '.github/workflows/build.yml',
      'app/build.gradle.kts',
      'app/src/main/java/com/koto/studio/MainActivity.kt',
    ];
    return defaultPaths
      .map((path) => androidProject.files.find((f) => f.path === path))
      .filter((f): f is NonNullable<typeof f> => Boolean(f))
      .map((f) => ({
        projectId: ANDROID_PROJECT_ID,
        path: f.path,
        fileName: f.path.split('/').pop() ?? f.path,
        language: detectLanguageFromPath(f.path),
        content: f.content,
        savedContent: f.content,
        cursorLine: 1,
      }));
  });
  const [activeTabPath, setActiveTabPath] = useState<string | null>('.github/workflows/build.yml');
  const [jumpToLine, setJumpToLine] = useState<{ line: number; token: number } | null>(null);
  const [mobileTreeOpen, setMobileTreeOpen] = useState(false);
  const [createModalOpen, setCreateModalOpen] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  const notify = useCallback((msg: string) => {
    setToast(msg);
    setTimeout(() => setToast((curr) => (curr === msg ? null : curr)), 2400);
  }, []);

  // Apply theme class to document root
  useEffect(() => {
    const root = document.documentElement;
    root.classList.remove('dark', 'amoled');
    if (settings.themeMode === 'dark') root.classList.add('dark');
    if (settings.themeMode === 'amoled') root.classList.add('dark', 'amoled');
  }, [settings.themeMode]);

  useEffect(() => {
    try {
      localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings));
    } catch {
      // ignore quota errors
    }
  }, [settings]);

  useEffect(() => {
    try {
      localStorage.setItem(CUSTOM_PROJECTS_KEY, JSON.stringify(customProjects));
    } catch {
      // ignore
    }
  }, [customProjects]);

  useEffect(() => {
    try {
      localStorage.setItem(FAVORITES_KEY, JSON.stringify(favoriteIds));
    } catch {
      // ignore
    }
  }, [favoriteIds]);

  const allProjects = useMemo<StudioProject[]>(() => {
    const list = [androidProject, ...customProjects];
    return list.map((p) => ({ ...p, isFavorite: favoriteIds.includes(p.id) }));
  }, [androidProject, customProjects, favoriteIds]);

  const activeProject = useMemo(
    () => allProjects.find((p) => p.id === activeProjectId) ?? androidProject,
    [allProjects, activeProjectId, androidProject],
  );

  const previewProject = useMemo(
    () =>
      activeProject.files.some((f) => f.path === 'index.html' || f.path.endsWith('/index.html'))
        ? activeProject
        : allProjects.find((p) => p.files.some((f) => f.path === 'index.html')) ?? activeProject,
    [activeProject, allProjects],
  );

  const activeTab = useMemo(
    () => tabs.find((t) => t.projectId === activeProject.id && t.path === activeTabPath) ?? null,
    [tabs, activeProject.id, activeTabPath],
  );

  const projectTabs = useMemo(
    () => tabs.filter((t) => t.projectId === activeProject.id),
    [tabs, activeProject.id],
  );

  const diagnostics = useMemo(() => {
    if (!activeTab) return [];
    return analyzeDocument(activeTab.path, activeTab.language, activeTab.content);
  }, [activeTab]);

  const openFile = useCallback(
    (path: string, line?: number, targetProject?: StudioProject) => {
      const proj = targetProject ?? activeProject;
      const file = proj.files.find((f) => f.path === path);
      if (!file) return;
      setTabs((prev) => {
        const exists = prev.find((t) => t.projectId === proj.id && t.path === path);
        if (exists) return prev;
        return [
          ...prev,
          {
            projectId: proj.id,
            path: file.path,
            fileName: file.path.split('/').pop() ?? file.path,
            language: detectLanguageFromPath(file.path),
            content: file.content,
            savedContent: file.content,
            cursorLine: line ?? 1,
          },
        ];
      });
      setActiveProjectId(proj.id);
      setActiveTabPath(path);
      setSection('editor');
      if (line) {
        setJumpToLine({ line, token: Date.now() });
      }
    },
    [activeProject],
  );

  const handleOpenProject = (id: string) => {
    const proj = allProjects.find((p) => p.id === id);
    if (!proj) return;
    setActiveProjectId(id);
    const existingTab = tabs.find((t) => t.projectId === id);
    if (existingTab) {
      setActiveTabPath(existingTab.path);
      setSection('editor');
    } else {
      const firstFile =
        proj.files.find((f) => f.path === 'index.html' || f.path.endsWith('Main.kt') || f.path === '.github/workflows/build.yml') ??
        proj.files[0];
      if (firstFile) openFile(firstFile.path, undefined, proj);
      else setSection('editor');
    }
  };

  const handleCloseTab = (path: string) => {
    setTabs((prev) => {
      const next = prev.filter((t) => !(t.projectId === activeProject.id && t.path === path));
      if (activeTabPath === path) {
        const remaining = next.filter((t) => t.projectId === activeProject.id);
        setActiveTabPath(remaining.length > 0 ? remaining[remaining.length - 1].path : null);
      }
      return next;
    });
  };

  const handleTabContentChange = (nextContent: string) => {
    if (!activeTab || activeProject.readonlyBundle) return;
    setTabs((prev) =>
      prev.map((t) =>
        t.projectId === activeTab.projectId && t.path === activeTab.path
          ? { ...t, content: nextContent, savedContent: settings.autoSave ? nextContent : t.savedContent }
          : t,
      ),
    );
    if (settings.autoSave) {
      setCustomProjects((prev) =>
        prev.map((p) =>
          p.id === activeTab.projectId
            ? {
                ...p,
                modifiedAt: Date.now(),
                files: p.files.map((f) =>
                  f.path === activeTab.path ? { ...f, content: nextContent, size: nextContent.length, updatedAt: Date.now() } : f,
                ),
              }
            : p,
        ),
      );
    }
  };

  const handleSaveActive = () => {
    if (!activeTab || activeProject.readonlyBundle) return;
    setTabs((prev) =>
      prev.map((t) =>
        t.projectId === activeTab.projectId && t.path === activeTab.path
          ? { ...t, savedContent: t.content }
          : t,
      ),
    );
    setCustomProjects((prev) =>
      prev.map((p) =>
        p.id === activeTab.projectId
          ? {
              ...p,
              modifiedAt: Date.now(),
              files: p.files.map((f) =>
                f.path === activeTab.path ? { ...f, content: activeTab.content, size: activeTab.content.length, updatedAt: Date.now() } : f,
              ),
            }
          : p,
      ),
    );
    notify(`Сохранено: ${activeTab.fileName}`);
  };

  const handleCreateFile = (rawPath: string) => {
    if (activeProject.readonlyBundle) return;
    const path = rawPath.trim().replace(/\\/g, '/');
    if (!isSafeRelativePath(path)) {
      notify('Недопустимый путь к файлу');
      return;
    }
    if (activeProject.files.some((f) => f.path === path)) {
      openFile(path);
      return;
    }
    const newFile = { path, content: '', size: 0, updatedAt: Date.now() };
    setCustomProjects((prev) =>
      prev.map((p) => (p.id === activeProject.id ? { ...p, modifiedAt: Date.now(), files: [...p.files, newFile] } : p)),
    );
    setTabs((prev) => [
      ...prev,
      {
        projectId: activeProject.id,
        path,
        fileName: path.split('/').pop() ?? path,
        language: detectLanguageFromPath(path),
        content: '',
        savedContent: '',
        cursorLine: 1,
      },
    ]);
    setActiveTabPath(path);
    notify(`Создан файл: ${path}`);
  };

  const handleDeleteFile = (path: string) => {
    if (activeProject.readonlyBundle) return;
    setCustomProjects((prev) =>
      prev.map((p) =>
        p.id === activeProject.id ? { ...p, modifiedAt: Date.now(), files: p.files.filter((f) => f.path !== path) } : p,
      ),
    );
    handleCloseTab(path);
    notify(`Удалено: ${path}`);
  };

  const handleCreateProject = (name: string, templateId: ProjectTemplateId) => {
    const project = createProjectFromTemplate(name, templateId);
    setCustomProjects((prev) => [project, ...prev]);
    setCreateModalOpen(false);
    setActiveProjectId(project.id);
    const first = project.files[0];
    if (first) openFile(first.path, undefined, project);
    notify(`Создан проект: ${project.name}`);
  };

  const handleToggleFavorite = (id: string) => {
    setFavoriteIds((prev) => (prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]));
  };

  const handleRenameProject = (id: string, name: string) => {
    setCustomProjects((prev) => prev.map((p) => (p.id === id ? { ...p, name, modifiedAt: Date.now() } : p)));
    notify(`Переименовано в «${name}»`);
  };

  const handleRemoveProject = (id: string) => {
    setCustomProjects((prev) => prev.filter((p) => p.id !== id));
    setTabs((prev) => prev.filter((t) => t.projectId !== id));
    if (activeProjectId === id) {
      setActiveProjectId(ANDROID_PROJECT_ID);
      setActiveTabPath('.github/workflows/build.yml');
    }
    notify('Проект убран из списка недавних');
  };

  const handleExportProjectJson = (project: StudioProject) => {
    const blob = new Blob([JSON.stringify(project, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${project.name.replace(/\s+/g, '-')}-snapshot.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleExportDiagnostics = () => {
    const payload = {
      app: 'Koto Studio 0.2',
      exportedAt: new Date().toISOString(),
      settings,
      projectsCount: allProjects.length,
      androidArchiveFiles: androidProject.files.length,
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'koto-studio-diagnostics.json';
    a.click();
    URL.revokeObjectURL(url);
    notify('Диагностика экспортирована');
  };

  const navItems: Array<{ id: WorkspaceSection; label: string }> = [
    { id: 'projects', label: 'Проекты' },
    { id: 'editor', label: 'Редактор' },
    { id: 'preview', label: 'Превью' },
    { id: 'build', label: 'Сборка' },
    { id: 'settings', label: 'Настройки' },
  ];

  return (
    <div className="h-dvh flex flex-col bg-[var(--koto-bg)] text-[var(--koto-text)] overflow-hidden">
      {/* Top Bar: clean 3-zone contract */}
      <header className="koto-glass shrink-0 flex items-center justify-between gap-4 sm:gap-8 px-4 sm:px-6 h-14 border-b border-[var(--koto-border)] z-30">
        <a
          href="#editor"
          onClick={(e) => {
            e.preventDefault();
            setSection('projects');
          }}
          className="text-[16px] font-semibold tracking-tight text-[var(--koto-text)] whitespace-nowrap shrink-0"
        >
          Koto Studio
        </a>

        <nav className="hidden md:flex items-center gap-6" aria-label="Основная навигация">
          {navItems.map((item) => {
            const active = section === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => setSection(item.id)}
                className={`text-[13px] font-medium whitespace-nowrap shrink-0 py-1 border-b-2 transition-colors ${
                  active
                    ? 'border-[var(--koto-accent)] text-[var(--koto-text)]'
                    : 'border-transparent text-[var(--koto-text-muted)] hover:text-[var(--koto-text)]'
                }`}
              >
                {item.label}
              </button>
            );
          })}
        </nav>

        <a
          href="/Koto-Studio-0.2.zip"
          download="Koto-Studio-0.2.zip"
          className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg text-[12.5px] font-semibold bg-[var(--koto-accent)] text-[var(--koto-accent-fg)] hover:opacity-90 whitespace-nowrap shrink-0 transition-opacity"
        >
          <Download className="w-3.5 h-3.5" />
          <span className="hidden sm:inline">Скачать ZIP</span>
          <span className="sm:hidden">ZIP</span>
        </a>
      </header>

      {/* Main Content */}
      <main className="flex-1 min-h-0 flex overflow-hidden">
        {section === 'projects' && (
          <div className="flex-1 overflow-y-auto koto-scroll">
            <ProjectsView
              projects={allProjects}
              activeProjectId={activeProject.id}
              onOpenProject={handleOpenProject}
              onCreateNew={() => setCreateModalOpen(true)}
              onToggleFavorite={handleToggleFavorite}
              onRenameProject={handleRenameProject}
              onExportProjectJson={handleExportProjectJson}
              onRemoveProject={handleRemoveProject}
            />
          </div>
        )}

        {section === 'build' && (
          <div className="flex-1 overflow-y-auto koto-scroll">
            <BuildGuideView
              totalAndroidFiles={androidProject.files.length}
              onInspectFile={(path) => openFile(path, undefined, androidProject)}
            />
          </div>
        )}

        {section === 'settings' && (
          <div className="flex-1 overflow-y-auto koto-scroll">
            <SettingsView
              settings={settings}
              onUpdate={(patch) => setSettings((prev) => ({ ...prev, ...patch }))}
              onExportDiagnostics={handleExportDiagnostics}
            />
          </div>
        )}

        {section === 'preview' && (
          <div className="flex-1 min-h-0 flex flex-col">
            <WebPreviewPane project={previewProject} />
          </div>
        )}

        {section === 'editor' && (
          <div className="flex-1 min-h-0 flex relative overflow-hidden">
            {/* Desktop sidebar */}
            <div className="hidden lg:block w-72 shrink-0 h-full">
              <FileTreePanel
                projectName={activeProject.name}
                files={activeProject.files}
                activePath={activeTabPath}
                readOnly={activeProject.readonlyBundle}
                onSelectFile={(path, line) => openFile(path, line)}
                onCreateFile={handleCreateFile}
                onDeleteFile={handleDeleteFile}
              />
            </div>

            {/* Mobile slide-over drawer */}
            {mobileTreeOpen && (
              <div className="fixed inset-0 z-40 flex lg:hidden">
                <div className="w-72 max-w-[82vw] h-full shadow-2xl">
                  <FileTreePanel
                    projectName={activeProject.name}
                    files={activeProject.files}
                    activePath={activeTabPath}
                    readOnly={activeProject.readonlyBundle}
                    onSelectFile={(path, line) => openFile(path, line)}
                    onCreateFile={handleCreateFile}
                    onDeleteFile={handleDeleteFile}
                    onCloseMobile={() => setMobileTreeOpen(false)}
                  />
                </div>
                <button
                  type="button"
                  aria-label="Закрыть панель файлов"
                  onClick={() => setMobileTreeOpen(false)}
                  className="flex-1 bg-black/50"
                />
              </div>
            )}

            {/* Editor Column */}
            <div className="flex-1 min-w-0 flex flex-col h-full">
              {/* Tabs bar */}
              <div className="flex items-center bg-[var(--koto-bg-elevated)] border-b border-[var(--koto-border)] shrink-0">
                <button
                  type="button"
                  aria-label="Открыть дерево файлов"
                  onClick={() => setMobileTreeOpen(true)}
                  className="lg:hidden p-2.5 text-[var(--koto-text-muted)] hover:text-[var(--koto-text)] border-r border-[var(--koto-border)]"
                >
                  <PanelLeft className="w-4 h-4" />
                </button>
                <div className="flex-1 flex items-center overflow-x-auto koto-scroll">
                  {projectTabs.map((tab) => {
                    const isSelected = tab.path === activeTabPath;
                    const dirty = tab.content !== tab.savedContent;
                    return (
                      <div
                        key={tab.path}
                        className={`flex items-center border-r border-[var(--koto-border)] shrink-0 transition-colors ${
                          isSelected
                            ? 'bg-[var(--koto-editor-bg)] text-[var(--koto-text)]'
                            : 'bg-[var(--koto-bg-elevated)] text-[var(--koto-text-muted)] hover:bg-[var(--koto-surface)]'
                        }`}
                      >
                        <button
                          type="button"
                          onClick={() => setActiveTabPath(tab.path)}
                          className="pl-3 pr-1.5 py-2 text-[12px] font-mono whitespace-nowrap"
                        >
                          {dirty ? `• ${tab.fileName}` : tab.fileName}
                        </button>
                        <button
                          type="button"
                          aria-label={`Закрыть вкладку ${tab.fileName}`}
                          onClick={() => handleCloseTab(tab.path)}
                          className="p-1.5 mr-1 rounded hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text-subtle)]"
                        >
                          <X className="w-3 h-3" />
                        </button>
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Editor viewport */}
              <div className="flex-1 min-h-0">
                {activeTab ? (
                  <CodeEditorPane
                    tab={activeTab}
                    settings={settings}
                    diagnostics={diagnostics}
                    jumpToLine={jumpToLine}
                    readOnly={activeProject.readonlyBundle}
                    onChangeContent={handleTabContentChange}
                    onSave={handleSaveActive}
                    onCursorLineChange={(line) =>
                      setTabs((prev) =>
                        prev.map((t) =>
                          t.projectId === activeTab.projectId && t.path === activeTab.path
                            ? { ...t, cursorLine: line }
                            : t,
                        ),
                      )
                    }
                  />
                ) : (
                  <div className="h-full flex flex-col items-center justify-center p-8 text-center space-y-2">
                    <p className="text-[14px] text-[var(--koto-text-muted)]">
                      Выберите файл в дереве проекта слева
                    </p>
                    <button
                      type="button"
                      onClick={() => setMobileTreeOpen(true)}
                      className="lg:hidden px-3.5 py-1.5 text-[12.5px] rounded-md bg-[var(--koto-surface)] text-[var(--koto-text)]"
                    >
                      Открыть дерево файлов
                    </button>
                  </div>
                )}
              </div>

              {/* Real Diagnostics & File Info bar */}
              <div className="shrink-0 border-t border-[var(--koto-border)] bg-[var(--koto-bg-elevated)] px-3 py-1.5 text-[11.5px]">
                <div className="flex items-center justify-between gap-4">
                  <div className="flex items-center gap-2 text-[var(--koto-text-muted)] min-w-0">
                    <AlertCircle
                      className={`w-3.5 h-3.5 shrink-0 ${
                        diagnostics.length > 0 ? 'text-[var(--koto-error)]' : 'text-[var(--koto-text-subtle)]'
                      }`}
                    />
                    <span className="truncate tabular-nums">
                      Диагностика: {diagnostics.length}
                      {diagnostics.length === 0 ? ' · замечаний нет' : ''}
                    </span>
                  </div>
                  {activeTab && (
                    <span className="font-mono tabular-nums text-[var(--koto-text-subtle)] whitespace-nowrap shrink-0">
                      Стр {activeTab.cursorLine} · {getLanguageSpec(activeTab.language).displayName} · UTF-8
                    </span>
                  )}
                </div>
                {diagnostics.length > 0 && (
                  <div className="mt-1.5 max-h-24 overflow-y-auto koto-scroll space-y-1">
                    {diagnostics.slice(0, 12).map((d) => (
                      <button
                        key={d.id}
                        type="button"
                        onClick={() => setJumpToLine({ line: d.line, token: Date.now() })}
                        className="w-full text-left flex items-center gap-2 px-1.5 py-0.5 rounded hover:bg-[var(--koto-surface-hover)] font-mono"
                      >
                        <span className={d.severity === 'error' ? 'text-[var(--koto-error)]' : 'text-[var(--koto-warn)]'}>
                          {d.severity === 'error' ? 'ERR' : 'WARN'}
                        </span>
                        <span className="text-[var(--koto-silver)] shrink-0">
                          {d.fileName}:{d.line}
                        </span>
                        <span className="text-[var(--koto-text-muted)] truncate">{d.message}</span>
                      </button>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Mobile Bottom Navigation Bar */}
      <nav
        aria-label="Мобильная навигация"
        className="md:hidden koto-glass shrink-0 grid grid-cols-5 border-t border-[var(--koto-border)] z-30 pb-[env(safe-area-inset-bottom)]"
      >
        {navItems.map((item) => {
          const active = section === item.id;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => setSection(item.id)}
              className={`h-11 text-[11.5px] font-medium whitespace-nowrap transition-colors border-t-2 ${
                active
                  ? 'border-[var(--koto-accent)] text-[var(--koto-text)]'
                  : 'border-transparent text-[var(--koto-text-muted)]'
              }`}
            >
              {item.label}
            </button>
          );
        })}
      </nav>

      {createModalOpen && (
        <CreateProjectModal
          onClose={() => setCreateModalOpen(false)}
          onCreate={handleCreateProject}
        />
      )}

      {toast && (
        <div
          role="status"
          className="koto-glass fixed bottom-12 right-4 z-50 px-3.5 py-2 rounded-lg border border-[var(--koto-border-strong)] text-[12.5px] text-[var(--koto-text)]"
        >
          {toast}
        </div>
      )}
    </div>
  );
}
