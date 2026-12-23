"""Generates real TextMate grammars, language configs, and themes for Sora Editor 0.23.6."""
import json


def _c_like_config(line_comment="//", block_start="/*", block_end="*/"):
    return json.dumps(
        {
            "comments": {
                "lineComment": line_comment,
                "blockComment": [block_start, block_end],
            },
            "brackets": [["{", "}"], ["[", "]"], ["(", ")"]],
            "autoClosingPairs": [
                {"open": "{", "close": "}"},
                {"open": "[", "close": "]"},
                {"open": "(", "close": ")"},
                {"open": "\"", "close": "\"", "notIn": ["string"]},
                {"open": "'", "close": "'", "notIn": ["string"]},
            ],
            "surroundingPairs": [
                ["{", "}"],
                ["[", "]"],
                ["(", ")"],
                ["\"", "\""],
                ["'", "'"],
            ],
        },
        indent=2,
        ensure_ascii=False,
    )


def _python_config():
    return json.dumps(
        {
            "comments": {"lineComment": "#"},
            "brackets": [["{", "}"], ["[", "]"], ["(", ")"]],
            "autoClosingPairs": [
                {"open": "{", "close": "}"},
                {"open": "[", "close": "]"},
                {"open": "(", "close": ")"},
                {"open": "\"", "close": "\"", "notIn": ["string"]},
                {"open": "'", "close": "'", "notIn": ["string"]},
            ],
            "surroundingPairs": [
                ["{", "}"],
                ["[", "]"],
                ["(", ")"],
                ["\"", "\""],
                ["'", "'"],
            ],
            "indentationRules": {
                "increaseIndentPattern": "^\\s*(def|class|if|elif|else|for|while|with|try|except|finally|match|case)\\b.*:\\s*(#.*)?$",
                "decreaseIndentPattern": "^\\s*(return|break|continue|pass|raise)\\b",
            },
        },
        indent=2,
        ensure_ascii=False,
    )


def _markup_config():
    return json.dumps(
        {
            "comments": {"blockComment": ["<!--", "-->"]},
            "brackets": [["<!--", "-->"], ["<", ">"], ["{", "}"], ["[", "]"], ["(", ")"]],
            "autoClosingPairs": [
                {"open": "<", "close": ">"},
                {"open": "\"", "close": "\""},
                {"open": "'", "close": "'"},
                {"open": "{", "close": "}"},
                {"open": "[", "close": "]"},
                {"open": "(", "close": ")"},
            ],
            "surroundingPairs": [
                ["<", ">"],
                ["\"", "\""],
                ["'", "'"],
            ],
        },
        indent=2,
        ensure_ascii=False,
    )


def _grammar(scope_name, name, patterns):
    return json.dumps(
        {
            "name": name,
            "scopeName": scope_name,
            "patterns": patterns,
        },
        indent=2,
        ensure_ascii=False,
    )


def _std_code_patterns(
    keywords_regex,
    types_regex=None,
    line_comment="//",
    block_comment=True,
    hash_comment=False,
    triple_quotes=False,
    annotations=True,
    decorator_scope="entity.name.tag",
    extra=None,
):
    patterns = []
    if hash_comment:
        patterns.append({"name": "comment.line.number-sign", "match": "#.*$"})
    if line_comment == "//":
        patterns.append({"name": "comment.line.double-slash", "match": "//.*$"})
    if line_comment == "--":
        patterns.append({"name": "comment.line.double-dash", "match": "--.*$"})
    if block_comment:
        patterns.append({"name": "comment.block", "begin": "/\\*", "end": "\\*/"})
    if triple_quotes:
        patterns.append({"name": "string.quoted.triple", "begin": "\"\"\"", "end": "\"\"\""})
        patterns.append({"name": "string.quoted.triple", "begin": "'''", "end": "'''"})
    patterns.append(
        {
            "name": "string.quoted.double",
            "begin": "\"",
            "end": "\"",
            "patterns": [{"name": "constant.character.escape", "match": "\\\\."}],
        }
    )
    patterns.append(
        {
            "name": "string.quoted.single",
            "begin": "'",
            "end": "'",
            "patterns": [{"name": "constant.character.escape", "match": "\\\\."}],
        }
    )
    if annotations:
        patterns.append({"name": decorator_scope, "match": "@[A-Za-z_][A-Za-z0-9_]*"})
    patterns.append({"name": "keyword.control", "match": keywords_regex})
    if types_regex:
        patterns.append({"name": "support.type", "match": types_regex})
    patterns.append({"name": "entity.name.function", "match": "\\b[A-Za-z_][A-Za-z0-9_]*(?=\\s*\\()"})
    patterns.append({"name": "constant.numeric", "match": "\\b\\d+(?:\\.\\d+)?(?:[eE][+-]?\\d+)?[fFlLuU]?\\b"})
    if extra:
        patterns.extend(extra)
    return patterns


def _theme(name, is_dark, bg, fg, line_hl, line_num, cursor, sel, comment, keyword, string, number, func, typ, tag, attr, punct):
    return json.dumps(
        {
            "name": name,
            "type": "dark" if is_dark else "light",
            "colors": {
                "editor.background": bg,
                "editor.foreground": fg,
                "editorLineNumber.foreground": line_num,
                "editor.lineHighlightBackground": line_hl,
                "editorCursor.foreground": cursor,
                "editor.selectionBackground": sel,
                "editorIndentGuide.background": "#2A313C" if is_dark else "#DCE2EA",
            },
            "tokenColors": [
                {"scope": ["comment", "comment.line", "comment.line.number-sign", "comment.line.double-slash", "comment.line.double-dash", "comment.block"], "settings": {"foreground": comment, "fontStyle": "italic"}},
                {"scope": ["keyword", "keyword.control", "storage", "storage.type", "storage.modifier"], "settings": {"foreground": keyword}},
                {"scope": ["keyword.operator"], "settings": {"foreground": punct}},
                {"scope": ["string", "string.quoted", "string.quoted.double", "string.quoted.single", "string.quoted.triple", "string.interpolated", "string.template"], "settings": {"foreground": string}},
                {"scope": ["constant.numeric", "constant.language", "constant.character.escape"], "settings": {"foreground": number}},
                {"scope": ["entity.name.function", "support.function", "meta.function-call.generic"], "settings": {"foreground": func}},
                {"scope": ["support.type", "entity.name.type", "entity.name.class"], "settings": {"foreground": typ}},
                {"scope": ["entity.name.tag"], "settings": {"foreground": tag}},
                {"scope": ["entity.other.attribute-name", "variable.parameter"], "settings": {"foreground": attr}},
                {"scope": ["punctuation"], "settings": {"foreground": punct}},
                {"scope": ["invalid", "invalid.illegal"], "settings": {"foreground": "#F85149" if is_dark else "#CF222E"}},
            ],
        },
        indent=2,
        ensure_ascii=False,
    )


def get_textmate_assets():
    base = "app/src/main/assets/textmate"

    languages_manifest = {
        "languages": [
            {
                "grammar": "textmate/grammars/python.tmLanguage.json",
                "name": "python",
                "scopeName": "source.python",
                "languageConfiguration": "textmate/configs/python.json",
            },
            {
                "grammar": "textmate/grammars/kotlin.tmLanguage.json",
                "name": "kotlin",
                "scopeName": "source.kotlin",
                "languageConfiguration": "textmate/configs/c-like.json",
            },
            {
                "grammar": "textmate/grammars/javascript.tmLanguage.json",
                "name": "javascript",
                "scopeName": "source.js",
                "languageConfiguration": "textmate/configs/c-like.json",
            },
            {
                "grammar": "textmate/grammars/typescript.tmLanguage.json",
                "name": "typescript",
                "scopeName": "source.ts",
                "languageConfiguration": "textmate/configs/c-like.json",
            },
            {
                "grammar": "textmate/grammars/html.tmLanguage.json",
                "name": "html",
                "scopeName": "text.html.basic",
                "languageConfiguration": "textmate/configs/markup.json",
            },
            {
                "grammar": "textmate/grammars/css.tmLanguage.json",
                "name": "css",
                "scopeName": "source.css",
                "languageConfiguration": "textmate/configs/c-like.json",
            },
            {
                "grammar": "textmate/grammars/c.tmLanguage.json",
                "name": "c",
                "scopeName": "source.c",
                "languageConfiguration": "textmate/configs/c-like.json",
            },
            {
                "grammar": "textmate/grammars/cpp.tmLanguage.json",
                "name": "cpp",
                "scopeName": "source.cpp",
                "languageConfiguration": "textmate/configs/c-like.json",
            },
            {
                "grammar": "textmate/grammars/rust.tmLanguage.json",
                "name": "rust",
                "scopeName": "source.rust",
                "languageConfiguration": "textmate/configs/c-like.json",
            },
            {
                "grammar": "textmate/grammars/go.tmLanguage.json",
                "name": "go",
                "scopeName": "source.go",
                "languageConfiguration": "textmate/configs/c-like.json",
            },
            {
                "grammar": "textmate/grammars/php.tmLanguage.json",
                "name": "php",
                "scopeName": "source.php",
                "languageConfiguration": "textmate/configs/c-like.json",
            },
            {
                "grammar": "textmate/grammars/sql.tmLanguage.json",
                "name": "sql",
                "scopeName": "source.sql",
                "languageConfiguration": "textmate/configs/c-like.json",
            },
            {
                "grammar": "textmate/grammars/json.tmLanguage.json",
                "name": "json",
                "scopeName": "source.json",
                "languageConfiguration": "textmate/configs/c-like.json",
            },
            {
                "grammar": "textmate/grammars/xml.tmLanguage.json",
                "name": "xml",
                "scopeName": "text.xml",
                "languageConfiguration": "textmate/configs/markup.json",
            },
            {
                "grammar": "textmate/grammars/yaml.tmLanguage.json",
                "name": "yaml",
                "scopeName": "source.yaml",
                "languageConfiguration": "textmate/configs/python.json",
            },
            {
                "grammar": "textmate/grammars/markdown.tmLanguage.json",
                "name": "markdown",
                "scopeName": "text.html.markdown",
                "languageConfiguration": "textmate/configs/markup.json",
            },
            {
                "grammar": "textmate/grammars/bash.tmLanguage.json",
                "name": "shellscript",
                "scopeName": "source.shell",
                "languageConfiguration": "textmate/configs/python.json",
            },
            {
                "grammar": "textmate/grammars/lua.tmLanguage.json",
                "name": "lua",
                "scopeName": "source.lua",
                "languageConfiguration": "textmate/configs/c-like.json",
            },
            {
                "grammar": "textmate/grammars/dockerfile.tmLanguage.json",
                "name": "dockerfile",
                "scopeName": "source.dockerfile",
                "languageConfiguration": "textmate/configs/python.json",
            },
        ]
    }

    assets = {
        f"{base}/languages.json": json.dumps(languages_manifest, indent=2),
        f"{base}/configs/c-like.json": _c_like_config(),
        f"{base}/configs/python.json": _python_config(),
        f"{base}/configs/markup.json": _markup_config(),
        f"{base}/themes/koto-graphite.json": _theme(
            "koto-graphite", True, "#111318", "#E6EDF3", "#191D24", "#5E6B7D", "#79B8FF", "#263B57",
            "#8B949E", "#79B8FF", "#7EE787", "#FFA657",
            "#A5D6FF", "#79C0FF", "#F28B82", "#E6C07B", "#9AA5B8"
        ),
        f"{base}/themes/koto-amoled.json": _theme(
            "koto-amoled", True, "#000000", "#F1F1F1", "#101114", "#5A616C", "#79B8FF", "#1E314A",
            "#8B949E", "#79B8FF", "#7EE787", "#FFA657",
            "#A5D6FF", "#79C0FF", "#F28B82", "#E6C07B", "#9AA5B8"
        ),
        f"{base}/themes/nord.json": _theme(
            "nord", True, "#2E3440", "#ECEFF4", "#3B4252", "#616E88", "#88C0D0", "#434C5E",
            "#7B88A1", "#B48EAD", "#A3BE8C", "#D08770",
            "#88C0D0", "#8FBCBB", "#BF616A", "#EBCB8B", "#9AA5B8"
        ),
        f"{base}/themes/koto-silver.json": _theme(
            "koto-silver", False, "#F8FAFC", "#1F2328", "#EEF2F7", "#6E7781", "#0969DA", "#CFE1FF",
            "#6E7781", "#0550AE", "#116329", "#C2410C",
            "#0969DA", "#1B7C83", "#B42318", "#953800", "#57606A"
        ),
        f"{base}/grammars/python.tmLanguage.json": _grammar(
            "source.python",
            "Python",
            _std_code_patterns(
                r"\b(def|class|import|from|as|if|elif|else|for|while|return|try|except|finally|with|yield|lambda|pass|break|continue|raise|del|global|nonlocal|assert|async|await|match|case|and|or|not|in|is|True|False|None)\b",
                r"\b(int|str|float|bool|list|dict|set|tuple|bytes|object|type|range|len|print|input|open|sum|min|max|enumerate|zip|map|filter|sorted|reversed|isinstance|hasattr|getattr|setattr|super|Exception|ValueError|TypeError|KeyError|RuntimeError)\b",
                line_comment=None,
                block_comment=False,
                hash_comment=True,
                triple_quotes=True,
                decorator_scope="entity.other.attribute-name",
                extra=[
                    {"name": "string.interpolated", "begin": "[fFrRbB]\"", "end": "\"", "patterns": [{"name": "constant.character.escape", "match": "\\\\."}]},
                    {"name": "string.interpolated", "begin": "[fFrRbB]'", "end": "'", "patterns": [{"name": "constant.character.escape", "match": "\\\\."}]},
                    {"name": "keyword.operator", "match": "[+\\-*/%=<>!&|^~]+"},
                    {"name": "entity.name.class", "match": "(?<=class\\s)[A-Za-z_][A-Za-z0-9_]*"},
                ],
            ),
        ),
        f"{base}/grammars/kotlin.tmLanguage.json": _grammar(
            "source.kotlin",
            "Kotlin",
            _std_code_patterns(
                r"\b(package|import|class|interface|object|fun|val|var|if|else|when|for|while|do|return|break|continue|data|sealed|enum|override|private|public|protected|internal|suspend|inline|companion|abstract|open|final|try|catch|finally|throw|in|is|as|by|true|false|null|this|super|constructor|init|typealias)\b",
                r"\b(Int|Long|Short|Byte|Float|Double|Boolean|Char|String|Unit|Any|Nothing|List|MutableList|Map|MutableMap|Set|Flow|StateFlow|Modifier|Composable)\b",
            ),
        ),
        f"{base}/grammars/javascript.tmLanguage.json": _grammar(
            "source.js",
            "JavaScript",
            _std_code_patterns(
                r"\b(const|let|var|function|return|if|else|for|while|do|switch|case|default|break|continue|class|extends|super|import|export|from|async|await|try|catch|finally|throw|new|typeof|instanceof|in|of|true|false|null|undefined|this)\b",
                r"\b(Promise|Array|Object|Map|Set|JSON|Math|Date|RegExp|Error|console|document|window)\b",
                extra=[{"name": "string.template", "begin": "`", "end": "`"}],
            ),
        ),
        f"{base}/grammars/typescript.tmLanguage.json": _grammar(
            "source.ts",
            "TypeScript",
            _std_code_patterns(
                r"\b(const|let|var|function|return|if|else|for|while|do|switch|case|default|break|continue|class|interface|type|enum|extends|implements|readonly|public|private|protected|import|export|from|async|await|try|catch|finally|throw|new|as|keyof|infer|true|false|null|undefined|this)\b",
                r"\b(string|number|boolean|void|any|unknown|never|Record|Partial|Required|Promise|Array|Map|Set)\b",
                extra=[{"name": "string.template", "begin": "`", "end": "`"}],
            ),
        ),
        f"{base}/grammars/html.tmLanguage.json": _grammar(
            "text.html.basic",
            "HTML",
            [
                {"name": "comment.block", "begin": "<!--", "end": "-->"},
                {"name": "entity.name.tag", "match": "</?[A-Za-z][A-Za-z0-9:-]*"},
                {"name": "entity.other.attribute-name", "match": "\\b[A-Za-z_:][A-Za-z0-9:._-]*(?=\\s*=)"},
                {"name": "string.quoted.double", "begin": "\"", "end": "\""},
                {"name": "string.quoted.single", "begin": "'", "end": "'"},
            ],
        ),
        f"{base}/grammars/xml.tmLanguage.json": _grammar(
            "text.xml",
            "XML",
            [
                {"name": "comment.block", "begin": "<!--", "end": "-->"},
                {"name": "entity.name.tag", "match": "</?[A-Za-z][A-Za-z0-9:._-]*"},
                {"name": "entity.other.attribute-name", "match": "\\b[A-Za-z_:][A-Za-z0-9:._-]*(?=\\s*=)"},
                {"name": "string.quoted.double", "begin": "\"", "end": "\""},
            ],
        ),
        f"{base}/grammars/css.tmLanguage.json": _grammar(
            "source.css",
            "CSS",
            [
                {"name": "comment.block", "begin": "/\\*", "end": "\\*/"},
                {"name": "entity.name.tag", "match": "@[A-Za-z-]+"},
                {"name": "entity.other.attribute-name", "match": "\\b[a-z-]+(?=\\s*:)"},
                {"name": "constant.numeric", "match": "#[0-9A-Fa-f]{3,8}|\\b\\d+(?:\\.\\d+)?(?:px|em|rem|%|vh|vw|s|ms)?\\b"},
                {"name": "string.quoted.double", "begin": "\"", "end": "\""},
                {"name": "string.quoted.single", "begin": "'", "end": "'"},
            ],
        ),
        f"{base}/grammars/c.tmLanguage.json": _grammar(
            "source.c",
            "C",
            _std_code_patterns(
                r"\b(if|else|for|while|do|switch|case|default|break|continue|return|struct|union|enum|typedef|const|static|extern|volatile|sizeof|inline|register|NULL)\b",
                r"\b(void|char|short|int|long|float|double|signed|unsigned|size_t|int32_t|int64_t|uint8_t|bool)\b",
                annotations=False,
                extra=[{"name": "keyword.control", "match": "^\\s*#[A-Za-z_]+"}],
            ),
        ),
        f"{base}/grammars/cpp.tmLanguage.json": _grammar(
            "source.cpp",
            "C++",
            _std_code_patterns(
                r"\b(if|else|for|while|do|switch|case|default|break|continue|return|class|struct|union|enum|namespace|using|template|typename|public|private|protected|virtual|override|final|const|constexpr|static|auto|new|delete|try|catch|throw|nullptr|true|false|noexcept)\b",
                r"\b(void|char|short|int|long|float|double|bool|size_t|std|string|vector|map|unordered_map|unique_ptr|shared_ptr)\b",
                annotations=False,
                extra=[{"name": "keyword.control", "match": "^\\s*#[A-Za-z_]+"}],
            ),
        ),
        f"{base}/grammars/rust.tmLanguage.json": _grammar(
            "source.rust",
            "Rust",
            _std_code_patterns(
                r"\b(fn|let|mut|const|static|struct|enum|impl|trait|pub|mod|use|crate|super|self|Self|match|if|else|for|while|loop|in|return|break|continue|async|await|move|where|ref|unsafe|true|false)\b",
                r"\b(i8|i16|i32|i64|i128|u8|u16|u32|u64|u128|f32|f64|bool|char|str|String|Vec|Option|Result|Box|Arc|Mutex)\b",
                annotations=False,
                extra=[{"name": "entity.name.tag", "match": "#!?\\[[^\\]]*\\]"}],
            ),
        ),
        f"{base}/grammars/go.tmLanguage.json": _grammar(
            "source.go",
            "Go",
            _std_code_patterns(
                r"\b(package|import|func|type|struct|interface|var|const|if|else|for|range|switch|case|default|return|break|continue|defer|go|chan|select|fallthrough|map|true|false|nil)\b",
                r"\b(int|int8|int16|int32|int64|uint|uint8|uint16|uint32|uint64|float32|float64|bool|string|byte|rune|error|any)\b",
                annotations=False,
                extra=[{"name": "string.quoted.triple", "begin": "`", "end": "`"}],
            ),
        ),
        f"{base}/grammars/php.tmLanguage.json": _grammar(
            "source.php",
            "PHP",
            _std_code_patterns(
                r"\b(php|function|class|interface|trait|extends|implements|public|private|protected|static|return|if|elseif|else|foreach|for|while|switch|case|break|continue|use|namespace|new|echo|print|try|catch|finally|throw|true|false|null)\b",
                r"\b(int|float|string|bool|array|object|void|mixed|callable)\b",
                hash_comment=True,
                annotations=False,
                extra=[{"name": "entity.other.attribute-name", "match": "\\$[A-Za-z_][A-Za-z0-9_]*"}],
            ),
        ),
        f"{base}/grammars/sql.tmLanguage.json": _grammar(
            "source.sql",
            "SQL",
            _std_code_patterns(
                r"(?i)\b(SELECT|FROM|WHERE|INSERT|INTO|VALUES|UPDATE|SET|DELETE|CREATE|TABLE|ALTER|DROP|PRIMARY|KEY|FOREIGN|REFERENCES|JOIN|LEFT|RIGHT|INNER|OUTER|ON|ORDER|BY|GROUP|HAVING|LIMIT|OFFSET|AS|AND|OR|NOT|NULL|DISTINCT|INDEX|UNIQUE|TRANSACTION|COMMIT|ROLLBACK)\b",
                r"(?i)\b(INTEGER|INT|BIGINT|TEXT|VARCHAR|BOOLEAN|REAL|FLOAT|DOUBLE|BLOB|TIMESTAMP|DATE)\b",
                line_comment="--",
                annotations=False,
            ),
        ),
        f"{base}/grammars/json.tmLanguage.json": _grammar(
            "source.json",
            "JSON",
            [
                {"name": "entity.other.attribute-name", "match": "\"(?:\\\\.|[^\"\\\\])*\"(?=\\s*:)"},
                {"name": "string.quoted.double", "begin": "\"", "end": "\"", "patterns": [{"name": "constant.character.escape", "match": "\\\\."}]},
                {"name": "constant.numeric", "match": "-?\\b\\d+(?:\\.\\d+)?(?:[eE][+-]?\\d+)?\\b"},
                {"name": "constant.language", "match": "\\b(true|false|null)\\b"},
            ],
        ),
        f"{base}/grammars/yaml.tmLanguage.json": _grammar(
            "source.yaml",
            "YAML",
            [
                {"name": "comment.line.number-sign", "match": "#.*$"},
                {"name": "entity.other.attribute-name", "match": "^\\s*[A-Za-z0-9_.-]+(?=\\s*:)"},
                {"name": "string.quoted.double", "begin": "\"", "end": "\""},
                {"name": "string.quoted.single", "begin": "'", "end": "'"},
                {"name": "constant.language", "match": "\\b(true|false|null|yes|no)\\b"},
                {"name": "constant.numeric", "match": "\\b\\d+(?:\\.\\d+)?\\b"},
            ],
        ),
        f"{base}/grammars/markdown.tmLanguage.json": _grammar(
            "text.html.markdown",
            "Markdown",
            [
                {"name": "keyword.control", "match": "^#{1,6}\\s+.*$"},
                {"name": "string.quoted.triple", "begin": "```", "end": "```"},
                {"name": "string.quoted.single", "match": "`[^`]+`"},
                {"name": "entity.name.tag", "match": "\\[[^\\]]+\\]\\([^)]+\\)"},
                {"name": "support.type", "match": "\\*\\*[^*]+\\*\\*"},
            ],
        ),
        f"{base}/grammars/bash.tmLanguage.json": _grammar(
            "source.shell",
            "Shell Script",
            _std_code_patterns(
                r"\b(if|then|elif|else|fi|for|in|do|done|while|until|case|esac|function|export|local|readonly|echo|printf|exit|return|set|unset|cd|mkdir|rm|cp|mv|ls|cat|grep|sed|awk|chmod|curl|python3|pip)\b",
                None,
                line_comment=None,
                block_comment=False,
                hash_comment=True,
                annotations=False,
                extra=[{"name": "entity.other.attribute-name", "match": "\\$\\{?[A-Za-z_][A-Za-z0-9_]*\\}?|\\$[0-9@#?]"}],
            ),
        ),
        f"{base}/grammars/lua.tmLanguage.json": _grammar(
            "source.lua",
            "Lua",
            _std_code_patterns(
                r"\b(and|break|do|else|elseif|end|false|for|function|goto|if|in|local|nil|not|or|repeat|return|then|true|until|while)\b",
                r"\b(print|pairs|ipairs|table|string|math|io|os|coroutine|require|tonumber|tostring|type|error|pcall)\b",
                line_comment="--",
                block_comment=False,
                annotations=False,
                extra=[{"name": "comment.block", "begin": "--\\[\\[", "end": "\\]\\]"}],
            ),
        ),
        f"{base}/grammars/dockerfile.tmLanguage.json": _grammar(
            "source.dockerfile",
            "Dockerfile",
            _std_code_patterns(
                r"(?im)^\s*(FROM|RUN|CMD|LABEL|MAINTAINER|EXPOSE|ENV|ADD|COPY|ENTRYPOINT|VOLUME|USER|WORKDIR|ARG|ONBUILD|STOPSIGNAL|HEALTHCHECK|SHELL)\b",
                r"\b(AS|as)\b",
                line_comment=None,
                block_comment=False,
                hash_comment=True,
                annotations=False,
                extra=[{"name": "entity.other.attribute-name", "match": "\\$\\{?[A-Za-z_][A-Za-z0-9_]*\\}?"}],
            ),
        ),
    }
    return assets
