import React, { useState } from 'react';
import { X } from 'lucide-react';
import { PROJECT_TEMPLATES } from '../core/templates';
import type { ProjectTemplateId } from '../core/types';

interface CreateProjectModalProps {
  onClose: () => void;
  onCreate: (name: string, templateId: ProjectTemplateId) => void;
}

export const CreateProjectModal: React.FC<CreateProjectModalProps> = ({ onClose, onCreate }) => {
  const [name, setName] = useState('');
  const [templateId, setTemplateId] = useState<ProjectTemplateId>('web');
  const [error, setError] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = name.trim();
    if (!trimmed) {
      setError('Введите название проекта');
      return;
    }
    if (/[/\\:*?"<>|]/.test(trimmed)) {
      setError('Название не должно содержать символы / \\ : * ? " < > |');
      return;
    }
    onCreate(trimmed, templateId);
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="create-project-title"
    >
      <div className="koto-glass w-full max-w-xl rounded-xl border border-[var(--koto-border-strong)] p-6 text-[var(--koto-text)]">
        <div className="flex items-center justify-between gap-4 mb-4">
          <div>
            <h2 id="create-project-title" className="text-[18px] font-semibold">
              Создать проект
            </h2>
            <p className="text-[12.5px] text-[var(--koto-text-muted)]">
              Выберите шаблон — будут созданы реальные файлы и README.md
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Закрыть окно"
            className="p-1.5 rounded-md hover:bg-[var(--koto-surface-hover)] text-[var(--koto-text-muted)]"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="new-project-name" className="block text-[12.5px] font-medium mb-1.5">
              Название проекта
            </label>
            <input
              id="new-project-name"
              type="text"
              value={name}
              onChange={(e) => {
                setName(e.target.value);
                setError('');
              }}
              placeholder="Например, MyKotlinApp"
              autoFocus
              className="w-full px-3 py-2 text-[13.5px] rounded-md bg-[var(--koto-surface)] border border-[var(--koto-border)] text-[var(--koto-text)]"
            />
            {error && <p className="mt-1 text-[12px] text-[var(--koto-error)]">{error}</p>}
          </div>

          <div>
            <p className="text-[12.5px] font-medium mb-2">Шаблон</p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 max-h-64 overflow-y-auto koto-scroll pr-1">
              {PROJECT_TEMPLATES.map((tpl) => {
                const active = tpl.id === templateId;
                return (
                  <button
                    key={tpl.id}
                    type="button"
                    onClick={() => setTemplateId(tpl.id)}
                    className={`text-left p-3 rounded-lg border transition-colors ${
                      active
                        ? 'bg-[var(--koto-surface-hover)] border-[var(--koto-silver)]'
                        : 'bg-[var(--koto-surface)] border-[var(--koto-border)] hover:border-[var(--koto-border-strong)]'
                    }`}
                  >
                    <p className="text-[13px] font-semibold text-[var(--koto-text)]">{tpl.title}</p>
                    <p className="text-[11.5px] text-[var(--koto-text-muted)] mt-0.5 leading-snug">
                      {tpl.description}
                    </p>
                  </button>
                );
              })}
            </div>
          </div>

          <div className="flex items-center justify-end gap-2 pt-2 border-t border-[var(--koto-border)]">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-[13px] font-medium rounded-md text-[var(--koto-text-muted)] hover:bg-[var(--koto-surface)]"
            >
              Отмена
            </button>
            <button
              type="submit"
              className="px-4 py-2 text-[13px] font-semibold rounded-md bg-[var(--koto-accent)] text-[var(--koto-accent-fg)] hover:opacity-90"
            >
              Создать проект
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
