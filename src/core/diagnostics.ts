import type { CodeLanguageId, DiagnosticItem } from './types';

const VOID_HTML_TAGS = new Set([
  'meta', 'link', 'br', 'hr', 'img', 'input', 'source', 'area', 'base', 'col', 'embed', 'wbr', 'path',
]);

export function analyzeDocument(
  path: string,
  language: CodeLanguageId,
  content: string,
): DiagnosticItem[] {
  const fileName = path.split('/').pop() ?? path;
  if (!content.trim()) return [];

  switch (language) {
    case 'json':
      return analyzeJson(path, fileName, content);
    case 'yaml':
      return analyzeYaml(path, fileName, content);
    case 'html':
    case 'xml':
      return analyzeMarkup(path, fileName, content);
    case 'text':
    case 'markdown':
      return [];
    default:
      return analyzeBrackets(path, fileName, content);
  }
}

function analyzeJson(path: string, fileName: string, content: string): DiagnosticItem[] {
  try {
    JSON.parse(content);
    return [];
  } catch (err) {
    const message = err instanceof Error ? err.message : 'Invalid JSON syntax';
    const lineMatch = message.match(/line\s+(\d+)/i);
    let line = lineMatch ? Number(lineMatch[1]) : 1;
    if (!lineMatch) {
      const posMatch = message.match(/position\s+(\d+)/i);
      if (posMatch) {
        const pos = Number(posMatch[1]);
        line = content.slice(0, pos).split('\n').length;
      }
    }
    return [
      {
        id: `${path}:${line}:json`,
        path,
        fileName,
        line,
        column: 1,
        severity: 'error',
        message: message.slice(0, 160),
        source: 'JSON Validator',
      },
    ];
  }
}

function analyzeYaml(path: string, fileName: string, content: string): DiagnosticItem[] {
  const items: DiagnosticItem[] = [];
  content.split('\n').forEach((line, idx) => {
    if (line.startsWith('\t')) {
      items.push({
        id: `${path}:${idx + 1}:yamltab`,
        path,
        fileName,
        line: idx + 1,
        column: 1,
        severity: 'error',
        message: 'YAML не допускает табуляцию в отступах — используйте пробелы.',
        source: 'YAML Checker',
      });
    }
  });
  return items;
}

function analyzeMarkup(path: string, fileName: string, content: string): DiagnosticItem[] {
  const cleaned = content.replace(/<!--[\s\S]*?-->/g, (m) => m.replace(/[^\n]/g, ' '));
  const stack: Array<{ tag: string; line: number }> = [];
  const items: DiagnosticItem[] = [];
  const regex = /<(\/?)([A-Za-z][A-Za-z0-9:_-]*)(?:\s[^<>]*)?(\/?)>/g;

  let match: RegExpExecArray | null;
  while ((match = regex.exec(cleaned)) !== null) {
    const isClose = match[1] === '/';
    const tag = match[2].toLowerCase();
    const isSelfClose = match[3] === '/' || VOID_HTML_TAGS.has(tag);
    if (isSelfClose) continue;
    const line = cleaned.slice(0, match.index).split('\n').length;

    if (!isClose) {
      stack.push({ tag, line });
    } else {
      const top = stack.pop();
      if (!top || top.tag !== tag) {
        items.push({
          id: `${path}:${line}:tag:${tag}:${items.length}`,
          path,
          fileName,
          line,
          column: 1,
          severity: 'warning',
          message: `Несоответствие закрывающего тега </${tag}>`,
          source: 'Markup Checker',
        });
      }
    }
  }

  for (const unclosed of stack) {
    items.push({
      id: `${path}:${unclosed.line}:open:${unclosed.tag}`,
      path,
      fileName,
      line: unclosed.line,
      column: 1,
      severity: 'warning',
      message: `Незакрытый тег <${unclosed.tag}>`,
      source: 'Markup Checker',
    });
  }
  return items;
}

function analyzeBrackets(path: string, fileName: string, content: string): DiagnosticItem[] {
  const openToClose: Record<string, string> = { '(': ')', '{': '}', '[': ']' };
  const closeToOpen: Record<string, string> = { ')': '(', '}': '{', ']': '[' };
  const stack: Array<{ ch: string; line: number }> = [];
  const items: DiagnosticItem[] = [];
  const lines = content.split('\n');
  let inString: string | null = null;
  let inBlockComment = false;

  lines.forEach((rawLine, lineIdx) => {
    const lineNum = lineIdx + 1;
    for (let i = 0; i < rawLine.length; i++) {
      const c = rawLine[i];
      const next = rawLine[i + 1];

      if (inBlockComment) {
        if (c === '*' && next === '/') { inBlockComment = false; i++; }
        continue;
      }
      if (!inString && c === '/' && next === '*') { inBlockComment = true; i++; continue; }
      if (!inString && c === '/' && next === '/') break;
      if (!inString && c === '#' && /\.(py|sh|bash)$/.test(fileName)) break;

      if (c === '"' || c === "'") {
        if (!inString) inString = c;
        else if (inString === c && rawLine[i - 1] !== '\\') inString = null;
        continue;
      }
      if (inString) continue;

      if (openToClose[c]) {
        stack.push({ ch: c, line: lineNum });
      } else if (closeToOpen[c]) {
        const popped = stack.pop();
        if (!popped || popped.ch !== closeToOpen[c]) {
          items.push({
            id: `${path}:${lineNum}:b:${i}`,
            path,
            fileName,
            line: lineNum,
            column: i + 1,
            severity: 'error',
            message: `Неожиданная закрывающая скобка '${c}'`,
            source: 'Bracket Analyzer',
          });
        }
      }
    }
  });

  for (const left of stack) {
    items.push({
      id: `${path}:${left.line}:unclosed:${left.ch}`,
      path,
      fileName,
      line: left.line,
      column: 1,
      severity: 'error',
      message: `Незакрытая скобка '${left.ch}'`,
      source: 'Bracket Analyzer',
    });
  }

  return items;
}
