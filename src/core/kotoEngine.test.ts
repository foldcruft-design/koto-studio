import test from 'node:test';
import assert from 'node:assert/strict';
import { detectLanguageFromPath, tokenizeLine } from './languages';
import { analyzeDocument } from './diagnostics';
import { createProjectFromTemplate, PROJECT_TEMPLATES } from './templates';
import {
  buildFileTree,
  detectFoldRegions,
  findMatches,
  isSafeRelativePath,
  replaceAllMatches,
  toggleCommentForLines,
} from './editorLogic';

test('detects all 19 required programming languages', () => {
  assert.equal(detectLanguageFromPath('app/Main.kt'), 'kotlin');
  assert.equal(detectLanguageFromPath('build.gradle.kts'), 'kotlin');
  assert.equal(detectLanguageFromPath('Main.java'), 'java');
  assert.equal(detectLanguageFromPath('main.py'), 'python');
  assert.equal(detectLanguageFromPath('index.js'), 'javascript');
  assert.equal(detectLanguageFromPath('app.tsx'), 'typescript');
  assert.equal(detectLanguageFromPath('index.html'), 'html');
  assert.equal(detectLanguageFromPath('styles.css'), 'css');
  assert.equal(detectLanguageFromPath('util.c'), 'c');
  assert.equal(detectLanguageFromPath('main.cpp'), 'cpp');
  assert.equal(detectLanguageFromPath('lib.rs'), 'rust');
  assert.equal(detectLanguageFromPath('main.go'), 'go');
  assert.equal(detectLanguageFromPath('index.php'), 'php');
  assert.equal(detectLanguageFromPath('schema.sql'), 'sql');
  assert.equal(detectLanguageFromPath('data.json'), 'json');
  assert.equal(detectLanguageFromPath('AndroidManifest.xml'), 'xml');
  assert.equal(detectLanguageFromPath('.github/workflows/build.yml'), 'yaml');
  assert.equal(detectLanguageFromPath('README.md'), 'markdown');
  assert.equal(detectLanguageFromPath('build.gradle'), 'gradle');
  assert.equal(detectLanguageFromPath('gradlew'), 'bash');
});

test('tokenizes keywords, strings, and comments accurately', () => {
  const tokens = tokenizeLine('val name = "Koto" // comment', 'kotlin');
  assert.ok(tokens.some((t) => t.kind === 'keyword' && t.text === 'val'));
  assert.ok(tokens.some((t) => t.kind === 'string' && t.text === '"Koto"'));
  assert.ok(tokens.some((t) => t.kind === 'comment' && t.text.includes('comment')));
});

test('diagnostics catch real JSON, YAML, HTML, and bracket errors', () => {
  assert.equal(analyzeDocument('ok.json', 'json', '{"ok": true}').length, 0);
  assert.ok(analyzeDocument('bad.json', 'json', '{ broken ').length > 0);
  assert.ok(analyzeDocument('ci.yml', 'yaml', '\tkey: value').length > 0);
  assert.ok(analyzeDocument('Main.kt', 'kotlin', 'fun main() {').length > 0);
  assert.equal(analyzeDocument('Main.kt', 'kotlin', 'fun main() { println("hi") }').length, 0);
  assert.ok(analyzeDocument('index.html', 'html', '<div><p>text</div>').length > 0);
});

test('all 9 project templates generate valid files with README', () => {
  assert.equal(PROJECT_TEMPLATES.length, 9);
  for (const tpl of PROJECT_TEMPLATES) {
    const project = createProjectFromTemplate('DemoApp', tpl.id, 1000);
    assert.ok(project.files.length > 0, `Template ${tpl.id} must have files`);
    assert.ok(
      project.files.some((f) => f.path === 'README.md'),
      `Template ${tpl.id} must include README.md`,
    );
  }
});

test('safe path validation blocks traversal and absolute paths', () => {
  assert.equal(isSafeRelativePath('app/src/main/Main.kt'), true);
  assert.equal(isSafeRelativePath('../../etc/passwd'), false);
  assert.equal(isSafeRelativePath('/etc/passwd'), false);
  assert.equal(isSafeRelativePath(''), false);
});

test('find and replace supports whole word matching', () => {
  const src = 'val foo = 1\nval foobar = 2\nprintln(foo)';
  const matches = findMatches(src, { query: 'foo', replacement: '', caseSensitive: true, wholeWord: true, useRegex: false });
  assert.equal(matches.length, 2);

  const replaced = replaceAllMatches(src, { query: 'foo', replacement: 'bar', caseSensitive: true, wholeWord: true, useRegex: false });
  assert.equal(replaced.count, 2);
  assert.equal(replaced.text, 'val bar = 1\nval foobar = 2\nprintln(bar)');
});

test('comment toggle and code folding work correctly', () => {
  const commented = toggleCommentForLines('val a = 1\nval b = 2', 1, 2, 'kotlin');
  assert.equal(commented, '// val a = 1\n// val b = 2');
  const uncommented = toggleCommentForLines(commented, 1, 2, 'kotlin');
  assert.equal(uncommented, 'val a = 1\nval b = 2');

  const folds = detectFoldRegions('fun demo() {\n  val x = 1\n  return x\n}');
  assert.equal(folds.get(1), 4);
});

test('file tree groups nested directories before files', () => {
  const tree = buildFileTree([
    { path: 'README.md', content: '', size: 10, updatedAt: 0 },
    { path: 'app/build.gradle.kts', content: '', size: 20, updatedAt: 0 },
  ]);
  assert.equal(tree[0].isDirectory, true);
  assert.equal(tree[0].name, 'app');
  assert.equal(tree[1].name, 'README.md');
});
