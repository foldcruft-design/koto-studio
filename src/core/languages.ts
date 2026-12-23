import type { CodeLanguageId, CodeLanguageSpec, SyntaxToken } from './types';

export const SUPPORTED_LANGUAGES: CodeLanguageSpec[] = [
  { id: 'kotlin', displayName: 'Kotlin', extensions: ['kt', 'kts'], lineComment: '//', supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'java', displayName: 'Java', extensions: ['java'], lineComment: '//', supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'python', displayName: 'Python', extensions: ['py', 'pyw'], lineComment: '#', supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'javascript', displayName: 'JavaScript', extensions: ['js', 'mjs', 'cjs', 'jsx'], lineComment: '//', supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'typescript', displayName: 'TypeScript', extensions: ['ts', 'mts', 'cts', 'tsx'], lineComment: '//', supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'html', displayName: 'HTML', extensions: ['html', 'htm'], lineComment: null, supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'css', displayName: 'CSS', extensions: ['css', 'scss'], lineComment: null, supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'c', displayName: 'C', extensions: ['c', 'h'], lineComment: '//', supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'cpp', displayName: 'C++', extensions: ['cpp', 'cc', 'cxx', 'hpp', 'hh'], lineComment: '//', supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'rust', displayName: 'Rust', extensions: ['rs'], lineComment: '//', supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'go', displayName: 'Go', extensions: ['go'], lineComment: '//', supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'php', displayName: 'PHP', extensions: ['php'], lineComment: '//', supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'sql', displayName: 'SQL', extensions: ['sql'], lineComment: '--', supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'json', displayName: 'JSON', extensions: ['json'], lineComment: null, supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'xml', displayName: 'XML', extensions: ['xml', 'svg'], lineComment: null, supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'yaml', displayName: 'YAML', extensions: ['yml', 'yaml'], lineComment: '#', supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'markdown', displayName: 'Markdown', extensions: ['md', 'markdown'], lineComment: null, supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'gradle', displayName: 'Gradle', extensions: ['gradle'], lineComment: '//', supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'bash', displayName: 'Bash', extensions: ['sh', 'bash', 'zsh'], lineComment: '#', supportsHighlighting: true, supportsLocalCompile: false },
  { id: 'text', displayName: 'Text', extensions: ['txt', 'pro', 'properties', 'gitignore'], lineComment: null, supportsHighlighting: false, supportsLocalCompile: false },
];

export function getLanguageSpec(id: CodeLanguageId): CodeLanguageSpec {
  return SUPPORTED_LANGUAGES.find((l) => l.id === id) ?? SUPPORTED_LANGUAGES[SUPPORTED_LANGUAGES.length - 1];
}

export function detectLanguageFromPath(filePath: string): CodeLanguageId {
  const fileName = filePath.split('/').pop()?.toLowerCase().trim() ?? '';
  if (fileName === 'gradlew' || fileName === 'dockerfile' || fileName === 'makefile') return 'bash';
  if (fileName.endsWith('.gradle.kts')) return 'kotlin';
  const dot = fileName.lastIndexOf('.');
  if (dot <= 0 && fileName.startsWith('.')) return 'text';
  if (dot < 0) return 'text';
  const ext = fileName.slice(dot + 1);
  const found = SUPPORTED_LANGUAGES.find((lang) => lang.extensions.includes(ext));
  return found ? found.id : 'text';
}

const KEYWORDS: Partial<Record<CodeLanguageId, Set<string>>> = {
  kotlin: new Set(['package', 'import', 'class', 'interface', 'object', 'fun', 'val', 'var', 'if', 'else', 'when', 'for', 'while', 'return', 'data', 'sealed', 'enum', 'override', 'private', 'public', 'protected', 'internal', 'suspend', 'inline', 'companion', 'true', 'false', 'null', 'try', 'catch', 'finally', 'throw', 'in', 'is', 'as', 'by', 'lateinit', 'abstract']),
  java: new Set(['package', 'import', 'class', 'interface', 'enum', 'public', 'private', 'protected', 'static', 'final', 'void', 'return', 'if', 'else', 'switch', 'case', 'for', 'while', 'new', 'try', 'catch', 'finally', 'throw', 'extends', 'implements', 'true', 'false', 'null']),
  python: new Set(['def', 'class', 'import', 'from', 'as', 'if', 'elif', 'else', 'for', 'while', 'return', 'try', 'except', 'finally', 'with', 'yield', 'lambda', 'pass', 'True', 'False', 'None', 'and', 'or', 'not', 'in', 'is', 'async', 'await']),
  javascript: new Set(['const', 'let', 'var', 'function', 'return', 'if', 'else', 'for', 'while', 'switch', 'case', 'break', 'class', 'extends', 'import', 'export', 'from', 'default', 'async', 'await', 'try', 'catch', 'new', 'true', 'false', 'null', 'undefined']),
  typescript: new Set(['const', 'let', 'var', 'function', 'return', 'if', 'else', 'for', 'while', 'interface', 'type', 'enum', 'class', 'extends', 'implements', 'import', 'export', 'from', 'default', 'async', 'await', 'try', 'catch', 'new', 'true', 'false', 'null', 'readonly']),
  rust: new Set(['fn', 'let', 'mut', 'struct', 'enum', 'impl', 'trait', 'pub', 'use', 'mod', 'match', 'if', 'else', 'for', 'while', 'loop', 'return', 'async', 'await', 'true', 'false']),
  go: new Set(['package', 'import', 'func', 'type', 'struct', 'interface', 'var', 'const', 'if', 'else', 'for', 'range', 'switch', 'case', 'return', 'defer', 'go', 'chan', 'true', 'false', 'nil']),
  c: new Set(['int', 'char', 'float', 'double', 'void', 'struct', 'typedef', 'const', 'static', 'if', 'else', 'for', 'while', 'return', 'sizeof', 'NULL', 'include']),
  cpp: new Set(['int', 'char', 'float', 'double', 'bool', 'void', 'auto', 'class', 'struct', 'namespace', 'using', 'template', 'const', 'constexpr', 'static', 'virtual', 'override', 'if', 'else', 'for', 'while', 'return', 'nullptr', 'true', 'false']),
  php: new Set(['php', 'function', 'class', 'public', 'private', 'protected', 'return', 'if', 'else', 'foreach', 'for', 'while', 'use', 'namespace', 'echo', 'true', 'false', 'null']),
  sql: new Set(['SELECT', 'FROM', 'WHERE', 'INSERT', 'INTO', 'VALUES', 'UPDATE', 'SET', 'DELETE', 'CREATE', 'TABLE', 'PRIMARY', 'KEY', 'JOIN', 'LEFT', 'ON', 'ORDER', 'BY', 'GROUP', 'LIMIT', 'AS', 'AND', 'OR', 'NOT', 'NULL', 'select', 'from', 'where']),
  bash: new Set(['if', 'then', 'elif', 'else', 'fi', 'for', 'in', 'do', 'done', 'while', 'case', 'esac', 'export', 'local', 'echo', 'exit', 'return', 'set', 'cd', 'mkdir', 'chmod', 'test', 'run', 'exec']),
  gradle: new Set(['plugins', 'android', 'defaultConfig', 'buildTypes', 'dependencies', 'implementation', 'testImplementation', 'repositories', 'google', 'mavenCentral', 'alias', 'id', 'version']),
  json: new Set(['true', 'false', 'null']),
};

export function tokenizeLine(line: string, language: CodeLanguageId): SyntaxToken[] {
  if (!line) return [{ text: '', kind: 'plain' }];
  const spec = getLanguageSpec(language);
  if (!spec.supportsHighlighting) return [{ text: line, kind: 'plain' }];

  if (language === 'markdown') {
    if (/^\s*#{1,6}\s/.test(line)) return [{ text: line, kind: 'keyword' }];
    if (/^\s*[-*]\s/.test(line)) return [{ text: line, kind: 'string' }];
  }

  const tokens: SyntaxToken[] = [];
  const kwSet = KEYWORDS[language];
  let i = 0;

  // Simple YAML key: value check
  if (language === 'yaml') {
    const trimmed = line.trimStart();
    if (trimmed.startsWith('#')) return [{ text: line, kind: 'comment' }];
    const keyMatch = line.match(/^(\s*-?\s*)([A-Za-z0-9_.-]+)(\s*:)(.*)$/);
    if (keyMatch) {
      if (keyMatch[1]) tokens.push({ text: keyMatch[1], kind: 'plain' });
      tokens.push({ text: keyMatch[2], kind: 'attr' });
      tokens.push({ text: keyMatch[3], kind: 'punct' });
      if (keyMatch[4]) {
        const rest = keyMatch[4];
        const hashIdx = rest.indexOf('#');
        if (hashIdx >= 0) {
          tokens.push({ text: rest.slice(0, hashIdx), kind: 'string' });
          tokens.push({ text: rest.slice(hashIdx), kind: 'comment' });
        } else {
          tokens.push({ text: rest, kind: 'string' });
        }
      }
      return tokens;
    }
  }

  while (i < line.length) {
    // Line comments
    if (spec.lineComment && line.startsWith(spec.lineComment, i)) {
      tokens.push({ text: line.slice(i), kind: 'comment' });
      break;
    }
    // HTML / XML comment
    if ((language === 'html' || language === 'xml') && line.startsWith('<!--', i)) {
      const end = line.indexOf('-->', i + 4);
      const stop = end >= 0 ? end + 3 : line.length;
      tokens.push({ text: line.slice(i, stop), kind: 'comment' });
      i = stop;
      continue;
    }
    // Strings
    const ch = line[i];
    if (ch === '"' || ch === "'" || ch === '`') {
      let j = i + 1;
      while (j < line.length) {
        if (line[j] === '\\') { j += 2; continue; }
        if (line[j] === ch) { j++; break; }
        j++;
      }
      tokens.push({ text: line.slice(i, j), kind: 'string' });
      i = j;
      continue;
    }
    // Annotations
    if (ch === '@' && /[A-Za-z_]/.test(line[i + 1] ?? '')) {
      let j = i + 1;
      while (j < line.length && /[A-Za-z0-9_]/.test(line[j])) j++;
      tokens.push({ text: line.slice(i, j), kind: 'annotation' });
      i = j;
      continue;
    }
    // HTML / XML tags
    if ((language === 'html' || language === 'xml') && ch === '<') {
      const tagMatch = line.slice(i).match(/^<\/?[A-Za-z][A-Za-z0-9:_-]*/);
      if (tagMatch) {
        tokens.push({ text: tagMatch[0], kind: 'tag' });
        i += tagMatch[0].length;
        continue;
      }
    }
    // Numbers
    if (/[0-9]/.test(ch) && (i === 0 || !/[A-Za-z_]/.test(line[i - 1]))) {
      let j = i + 1;
      while (j < line.length && /[0-9._xXa-fA-FLf]/.test(line[j])) j++;
      tokens.push({ text: line.slice(i, j), kind: 'number' });
      i = j;
      continue;
    }
    // Identifiers / keywords / types
    if (/[A-Za-z_]/.test(ch)) {
      let j = i + 1;
      while (j < line.length && /[A-Za-z0-9_]/.test(line[j])) j++;
      const word = line.slice(i, j);
      if (kwSet?.has(word)) {
        tokens.push({ text: word, kind: 'keyword' });
      } else if (/^[A-Z][A-Za-z0-9_]+$/.test(word)) {
        tokens.push({ text: word, kind: 'type' });
      } else {
        tokens.push({ text: word, kind: 'plain' });
      }
      i = j;
      continue;
    }
    // Punctuation
    if (/[{}()[\];:,.=<>!+\-*/&|?]/.test(ch)) {
      tokens.push({ text: ch, kind: 'punct' });
      i++;
      continue;
    }
    // Plain chunk
    let j = i + 1;
    while (j < line.length && !/[A-Za-z0-9_"'`@<{}()[\];:,.=<>!+\-*/&|?#]/.test(line[j])) j++;
    tokens.push({ text: line.slice(i, j), kind: 'plain' });
    i = j;
  }

  return tokens;
}
