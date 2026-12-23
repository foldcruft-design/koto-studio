import React, { useEffect, useMemo, useState } from 'react';
import { Monitor, RefreshCw, Smartphone, Terminal, ZoomIn, ZoomOut } from 'lucide-react';
import { buildSandboxedPreviewHtml } from '../core/editorLogic';
import type { StudioProject } from '../core/types';

interface WebPreviewPaneProps {
  project: StudioProject;
}

interface ConsoleEntry {
  level: string;
  message: string;
  time: string;
}

export const WebPreviewPane: React.FC<WebPreviewPaneProps> = ({ project }) => {
  const [viewport, setViewport] = useState<'mobile' | 'wide'>('mobile');
  const [zoom, setZoom] = useState(100);
  const [refreshKey, setRefreshKey] = useState(1);
  const [logs, setLogs] = useState<ConsoleEntry[]>([]);

  const srcDoc = useMemo(() => buildSandboxedPreviewHtml(project.files), [project.files]);

  useEffect(() => {
    const onMessage = (event: MessageEvent) => {
      if (event.data?.type === 'koto-preview-log') {
        setLogs((prev) => [
          ...prev.slice(-49),
          {
            level: String(event.data.level || 'LOG'),
            message: String(event.data.message || ''),
            time: new Date().toLocaleTimeString('ru-RU'),
          },
        ]);
      }
    };
    window.addEventListener('message', onMessage);
    return () => window.removeEventListener('message', onMessage);
  }, []);

  const handleRefresh = () => {
    setLogs([]);
    setRefreshKey((v) => v + 1);
  };

  return (
    <div className="flex flex-col h-full min-h-0 bg-[var(--koto-bg)]">
      <div className="koto-glass flex flex-wrap items-center justify-between gap-3 px-4 py-2.5 border-b border-[var(--koto-border)]">
        <div className="min-w-0">
          <h2 className="text-[14px] font-semibold text-[var(--koto-text)] truncate">
            Web Preview · {project.name}
          </h2>
          <p className="text-[11.5px] text-[var(--koto-text-subtle)]">
            Изолированный sandbox без доступа к данным приложения и системным разрешениям
          </p>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <div className="flex items-center p-0.5 rounded-md bg-[var(--koto-surface)]">
            <button
              type="button"
              onClick={() => setViewport('mobile')}
              aria-label="Мобильный режим"
              className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded text-[12px] whitespace-nowrap shrink-0 transition-colors ${
                viewport === 'mobile'
                  ? 'bg-[var(--koto-bg-elevated)] text-[var(--koto-text)]'
                  : 'text-[var(--koto-text-subtle)] hover:text-[var(--koto-text)]'
              }`}
            >
              <Smartphone className="w-3.5 h-3.5" />
              390px
            </button>
            <button
              type="button"
              onClick={() => setViewport('wide')}
              aria-label="Широкий режим"
              className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded text-[12px] whitespace-nowrap shrink-0 transition-colors ${
                viewport === 'wide'
                  ? 'bg-[var(--koto-bg-elevated)] text-[var(--koto-text)]'
                  : 'text-[var(--koto-text-subtle)] hover:text-[var(--koto-text)]'
              }`}
            >
              <Monitor className="w-3.5 h-3.5" />
              Широкий
            </button>
          </div>

          <div className="flex items-center gap-1 text-[12px] font-mono tabular-nums text-[var(--koto-text-muted)]">
            <button
              type="button"
              aria-label="Уменьшить масштаб"
              onClick={() => setZoom((z) => Math.max(60, z - 10))}
              className="p-1.5 rounded hover:bg-[var(--koto-surface-hover)]"
            >
              <ZoomOut className="w-3.5 h-3.5" />
            </button>
            <span className="w-10 text-center">{zoom}%</span>
            <button
              type="button"
              aria-label="Увеличить масштаб"
              onClick={() => setZoom((z) => Math.min(140, z + 10))}
              className="p-1.5 rounded hover:bg-[var(--koto-surface-hover)]"
            >
              <ZoomIn className="w-3.5 h-3.5" />
            </button>
          </div>

          <button
            type="button"
            onClick={handleRefresh}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md text-[12px] font-medium bg-[var(--koto-surface)] hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text)] whitespace-nowrap shrink-0"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            Обновить
          </button>
        </div>
      </div>

      <div className="flex-1 min-h-0 overflow-auto flex justify-center items-start p-5 koto-scroll">
        <div
          className="bg-[#0c0e11] border border-[var(--koto-border)] shadow-xl rounded-xl overflow-hidden transition-transform origin-top"
          style={{
            width: viewport === 'mobile' ? '390px' : '100%',
            maxWidth: '1120px',
            height: viewport === 'mobile' ? 'min(640px, calc(100% - 8px))' : 'calc(100% - 8px)',
            minHeight: '380px',
            transform: `scale(${zoom / 100})`,
          }}
        >
          <iframe
            key={refreshKey}
            title={`Предпросмотр ${project.name}`}
            sandbox="allow-scripts"
            srcDoc={srcDoc}
            className="w-full h-full border-0 bg-[#0c0e11]"
          />
        </div>
      </div>

      <div className="border-t border-[var(--koto-border)] bg-[var(--koto-bg-elevated)] px-4 py-2 max-h-40 overflow-y-auto koto-scroll">
        <div className="flex items-center justify-between mb-1">
          <div className="flex items-center gap-1.5 text-[12px] font-medium text-[var(--koto-text-muted)]">
            <Terminal className="w-3.5 h-3.5" />
            Консоль JavaScript · <span className="tabular-nums">{logs.length}</span>
          </div>
          {logs.length > 0 && (
            <button
              type="button"
              onClick={() => setLogs([])}
              className="text-[11px] text-[var(--koto-text-subtle)] hover:text-[var(--koto-text)]"
            >
              Очистить
            </button>
          )}
        </div>
        {logs.length === 0 ? (
          <p className="text-[11.5px] text-[var(--koto-text-subtle)]">
            Сообщений и ошибок JavaScript пока нет. Взаимодействуйте с предпросмотром выше.
          </p>
        ) : (
          <div className="space-y-1">
            {logs.map((entry, idx) => (
              <div key={idx} className="flex items-start gap-2 text-[11.5px] font-mono">
                <span className="text-[var(--koto-text-subtle)] tabular-nums shrink-0">{entry.time}</span>
                <span
                  className={
                    entry.level === 'ERROR'
                      ? 'text-[var(--koto-error)] font-semibold shrink-0'
                      : entry.level === 'WARN'
                        ? 'text-[var(--koto-warn)] shrink-0'
                        : 'text-[var(--koto-silver)] shrink-0'
                  }
                >
                  {entry.level}
                </span>
                <span className="text-[var(--koto-text)] break-words">{entry.message}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
