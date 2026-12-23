export type CodeLanguageId =
  | 'kotlin'
  | 'java'
  | 'python'
  | 'javascript'
  | 'typescript'
  | 'html'
  | 'css'
  | 'c'
  | 'cpp'
  | 'rust'
  | 'go'
  | 'php'
  | 'sql'
  | 'json'
  | 'xml'
  | 'yaml'
  | 'markdown'
  | 'gradle'
  | 'bash'
  | 'text';

export interface CodeLanguageSpec {
  id: CodeLanguageId;
  displayName: string;
  extensions: string[];
  lineComment: string | null;
  supportsHighlighting: boolean;
  supportsLocalCompile: boolean;
}

export type ProjectTemplateId =
  | 'empty'
  | 'python'
  | 'web'
  | 'kotlin'
  | 'java'
  | 'node'
  | 'android'
  | 'cpp'
  | 'json';

export interface ProjectTemplateSpec {
  id: ProjectTemplateId;
  title: string;
  language: string;
  description: string;
  previewable: boolean;
}

export interface StudioFile {
  path: string;
  content: string;
  size: number;
  updatedAt: number;
}

export interface StudioProject {
  id: string;
  name: string;
  language: string;
  location: string;
  modifiedAt: number;
  isFavorite: boolean;
  templateId: ProjectTemplateId;
  readonlyBundle?: boolean;
  files: StudioFile[];
}

export interface FileTreeNode {
  path: string;
  name: string;
  isDirectory: boolean;
  size: number;
  children: FileTreeNode[];
}

export interface EditorTab {
  projectId: string;
  path: string;
  fileName: string;
  language: CodeLanguageId;
  content: string;
  savedContent: string;
  cursorLine: number;
}

export type DiagnosticSeverity = 'error' | 'warning';

export interface DiagnosticItem {
  id: string;
  path: string;
  fileName: string;
  line: number;
  column: number;
  severity: DiagnosticSeverity;
  message: string;
  source: string;
}

export type AppThemeMode = 'dark' | 'light' | 'amoled';
export type SyntaxSchemeMode = 'graphite' | 'nord' | 'minimal';
export type EditorFontMode = 'jetbrains' | 'system-mono';

export interface StudioSettings {
  themeMode: AppThemeMode;
  fontSize: number;
  fontFamily: EditorFontMode;
  syntaxScheme: SyntaxSchemeMode;
  tabSize: number;
  autoIndent: boolean;
  autoSave: boolean;
  wordWrap: boolean;
  showLineNumbers: boolean;
  highlightCurrentLine: boolean;
  autoClosePairs: boolean;
}

export type SyntaxTokenKind =
  | 'plain'
  | 'keyword'
  | 'type'
  | 'string'
  | 'number'
  | 'comment'
  | 'annotation'
  | 'tag'
  | 'attr'
  | 'punct';

export interface SyntaxToken {
  text: string;
  kind: SyntaxTokenKind;
}

export interface FindReplaceOptions {
  query: string;
  replacement: string;
  caseSensitive: boolean;
  wholeWord: boolean;
  useRegex: boolean;
}
