import { getLanguageSpec } from './languages';
import type {
  CodeLanguageId,
  FileTreeNode,
  FindReplaceOptions,
  StudioFile,
  StudioSettings,
} from './types';

export const DEFAULT_SETTINGS: StudioSettings = {
  themeMode: 'dark',
  fontSize: 13,
  fontFamily: 'jetbrains',
  syntaxScheme: 'graphite',
  tabSize: 4,
  autoIndent: true,
  autoSave: true,
  wordWrap: false,
  showLineNumbers: true,
  highlightCurrentLine: true,
  autoClosePairs: true,
};

export function isSafeRelativePath(rawPath: string): boolean {
  const cleaned = rawPath.replace(/\\/g, '/').trim();
  if (!cleaned || cleaned.startsWith('/') || cleaned.includes('\0')) return false;
  return cleaned.split('/').every((seg) => seg !== '..' && seg !== '');
}

export function buildFileTree(files: StudioFile[]): FileTreeNode[] {
  const root: FileTreeNode[] = [];
  const dirMap = new Map<string, FileTreeNode>();

  const ensureDir = (dirPath: string): FileTreeNode => {
    const existing = dirMap.get(dirPath);
    if (existing) return existing;
    const parts = dirPath.split('/');
    const name = parts[parts.length - 1];
    const node: FileTreeNode = {
      path: dirPath,
      name,
      isDirectory: true,
      size: 0,
      children: [],
    };
    dirMap.set(dirPath, node);
    if (parts.length === 1) {
      root.push(node);
    } else {
      const parentPath = parts.slice(0, -1).join('/');
      ensureDir(parentPath).children.push(node);
    }
    return node;
  };

  for (const file of files) {
    const parts = file.path.split('/');
    const fileNode: FileTreeNode = {
      path: file.path,
      name: parts[parts.length - 1],
      isDirectory: false,
      size: file.size,
      children: [],
    };
    if (parts.length === 1) {
      root.push(fileNode);
    } else {
      ensureDir(parts.slice(0, -1).join('/')).children.push(fileNode);
    }
  }

  const sortNodes = (nodes: FileTreeNode[]): FileTreeNode[] =>
    nodes
      .sort((a, b) => {
        if (a.isDirectory !== b.isDirectory) return a.isDirectory ? -1 : 1;
        return a.name.localeCompare(b.name);
      })
      .map((n) => (n.isDirectory ? { ...n, children: sortNodes(n.children) } : n));

  return sortNodes(root);
}

export function findMatches(text: string, options: FindReplaceOptions): Array<{ start: number; end: number; line: number }> {
  if (!options.query) return [];
  const regex = buildFindRegex(options);
  if (!regex) return [];
  const results: Array<{ start: number; end: number; line: number }> = [];
  let match: RegExpExecArray | null;
  while ((match = regex.exec(text)) !== null) {
    if (match[0].length === 0) break;
    const line = text.slice(0, match.index).split('\n').length;
    results.push({ start: match.index, end: match.index + match[0].length, line });
  }
  return results;
}

export function replaceAllMatches(text: string, options: FindReplaceOptions): { text: string; count: number } {
  if (!options.query) return { text, count: 0 };
  const regex = buildFindRegex(options);
  if (!regex) return { text, count: 0 };
  let count = 0;
  const next = text.replace(regex, () => {
    count += 1;
    return options.replacement;
  });
  return { text: next, count };
}

function buildFindRegex(options: FindReplaceOptions): RegExp | null {
  try {
    const escaped = options.query.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const source = options.useRegex
      ? options.query
      : options.wholeWord
        ? `\\b${escaped}\\b`
        : escaped;
    return new RegExp(source, options.caseSensitive ? 'g' : 'gi');
  } catch {
    return null;
  }
}

export function toggleCommentForLines(
  text: string,
  startLine: number,
  endLine: number,
  language: CodeLanguageId,
): string {
  const prefix = getLanguageSpec(language).lineComment;
  if (!prefix) return text;
  const lines = text.split('\n');
  const from = Math.max(0, Math.min(lines.length - 1, startLine - 1));
  const to = Math.max(from, Math.min(lines.length - 1, endLine - 1));
  const slice = lines.slice(from, to + 1).filter((l) => l.trim().length > 0);
  const uncomment = slice.length > 0 && slice.every((l) => l.trimStart().startsWith(prefix));

  for (let i = from; i <= to; i++) {
    const line = lines[i];
    if (!line.trim()) continue;
    if (uncomment) {
      const idx = line.indexOf(prefix);
      if (idx >= 0) {
        const after = line.slice(idx + prefix.length);
        lines[i] = line.slice(0, idx) + (after.startsWith(' ') ? after.slice(1) : after);
      }
    } else {
      const indent = line.match(/^\s*/)?.[0] ?? '';
      lines[i] = `${indent}${prefix} ${line.slice(indent.length)}`;
    }
  }
  return lines.join('\n');
}

export function detectFoldRegions(text: string): Map<number, number> {
  const lines = text.split('\n');
  const stack: number[] = [];
  const regions = new Map<number, number>();
  lines.forEach((line, idx) => {
    const lineNo = idx + 1;
    const trimmed = line.trim();
    if (trimmed.includes('{') && !trimmed.includes('}')) {
      stack.push(lineNo);
    } else if (trimmed.includes('}') && !trimmed.includes('{')) {
      const open = stack.pop();
      if (open !== undefined && lineNo > open + 1) {
        regions.set(open, lineNo);
      }
    }
  });
  return regions;
}

export function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export function formatRussianFiles(count: number): string {
  const mod100 = count % 100;
  const mod10 = count % 10;
  if (mod100 >= 11 && mod100 <= 14) return `${count} файлов`;
  if (mod10 === 1) return `${count} файл`;
  if (mod10 >= 2 && mod10 <= 4) return `${count} файла`;
  return `${count} файлов`;
}

export function formatRussianSpaces(count: number): string {
  const mod100 = count % 100;
  const mod10 = count % 10;
  if (mod100 >= 11 && mod100 <= 14) return `${count} пробелов`;
  if (mod10 === 1) return `${count} пробел`;
  if (mod10 >= 2 && mod10 <= 4) return `${count} пробела`;
  return `${count} пробелов`;
}

export function buildSandboxedPreviewHtml(files: StudioFile[]): string {
  const entry = files.find((f) => f.path === 'index.html' || f.path.endsWith('/index.html'));
  if (!entry) {
    return '<!doctype html><html><body style="font-family:system-ui;background:#0c0e11;color:#9aa4b2;padding:24px;">Файл index.html не найден в текущем проекте.</body></html>';
  }
  let html = entry.content;

  // Inline local CSS files safely
  html = html.replace(/<link[^>]+href=["']([^"']+\.css)["'][^>]*>/gi, (full, href: string) => {
    const normalized = href.replace(/^\.\//, '');
    const css = files.find((f) => f.path === normalized || f.path.endsWith(`/${normalized}`));
    return css ? `<style>\n${css.content}\n</style>` : full;
  });

  // Console capture bridge (posts messages to parent window via safe postMessage only)
  const consoleInterceptor = `<script>
(function() {
  var send = function(level, args) {
    try {
      parent.postMessage({ type: 'koto-preview-log', level: level, message: Array.from(args).map(String).join(' ') }, '*');
    } catch (e) {}
  };
  var origLog = console.log; console.log = function() { send('LOG', arguments); origLog.apply(console, arguments); };
  var origWarn = console.warn; console.warn = function() { send('WARN', arguments); origWarn.apply(console, arguments); };
  var origErr = console.error; console.error = function() { send('ERROR', arguments); origErr.apply(console, arguments); };
  window.addEventListener('error', function(e) { send('ERROR', [e.message + ' (L' + (e.lineno || 0) + ')']); });
})();
</script>`;

  html = html.replace(/<script[^>]+src=["']([^"']+\.js)["'][^>]*>\s*<\/script>/gi, (full, src: string) => {
    const normalized = src.replace(/^\.\//, '');
    const js = files.find((f) => f.path === normalized || f.path.endsWith(`/${normalized}`));
    return js ? `<script>\n${js.content}\n</script>` : full;
  });

  if (html.includes('</head>')) {
    return html.replace('</head>', `${consoleInterceptor}</head>`);
  }
  return consoleInterceptor + html;
}
