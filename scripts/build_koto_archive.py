#!/usr/bin/env python3
"""Generates koto-studio-android/, packages public/Koto-Studio-0.2.zip, and exports src/data/androidProjectFiles.json."""

import json
import os
import shutil
import stat
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from gen_android_companion_preview import get_companion_and_preview_files
from gen_android_files_trash import get_files_and_trash_modules
from gen_android_infra import get_infra_files
from gen_android_kotlin_core import get_kotlin_core_files
from gen_android_kotlin_ui import get_kotlin_ui_and_test_files
from gen_android_koto_glass import get_koto_glass_files
from gen_android_polyglot_runtime import get_polyglot_runtime_files
from gen_android_ui_editor_nav import get_ui_editor_and_nav_files
from gen_android_ui_myfiles import get_ui_myfiles_files
from gen_android_ui_screens import get_ui_screen_files
from gen_android_ui_studio_tools import get_ui_studio_tools_files
from gen_android_ui_theme_components import get_ui_theme_and_component_files
from gen_android_v2_modules import get_v2_kotlin_files
from gen_android_v2_tests import get_v2_tests_files
from gen_python_assets import get_python_runtime_assets
from gen_textmate_assets import get_textmate_assets


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    out_dir = root / "koto-studio-android"
    public_dir = root / "public"
    data_dir = root / "src" / "data"
    zip_path = public_dir / "Koto-Studio-0.2.zip"
    manifest_path = data_dir / "androidProjectFiles.json"

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    public_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)

    all_files = {}
    all_files.update(get_infra_files())
    all_files.update(get_kotlin_core_files())
    all_files.update(get_kotlin_ui_and_test_files())
    all_files.update(get_v2_kotlin_files())
    all_files.update(get_files_and_trash_modules())
    all_files.update(get_koto_glass_files())
    all_files.update(get_polyglot_runtime_files())
    all_files.update(get_companion_and_preview_files())
    all_files.update(get_ui_theme_and_component_files())
    all_files.update(get_ui_screen_files())
    all_files.update(get_ui_studio_tools_files())
    all_files.update(get_ui_myfiles_files())
    all_files.update(get_ui_editor_and_nav_files())
    all_files.update(get_v2_tests_files())
    all_files.update(get_python_runtime_assets())
    all_files.update(get_textmate_assets())

    for rel_path, content in sorted(all_files.items()):
        target = out_dir / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")
        if rel_path == "gradlew":
            target.chmod(target.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    # Create ZIP archive with Unix permissions preserved (flat root so .github/workflows/build.yml works immediately)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel_path in sorted(all_files.keys()):
            src = out_dir / rel_path
            zi = zipfile.ZipInfo(rel_path)
            zi.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o755 if rel_path == "gradlew" else 0o644
            zi.external_attr = (stat.S_IFREG | mode) << 16
            zf.writestr(zi, src.read_bytes())

    # Export manifest JSON for the interactive web IDE explorer
    entries = []
    for rel_path in sorted(all_files.keys()):
        entries.append({
            "path": rel_path,
            "content": all_files[rel_path],
            "size": len(all_files[rel_path].encode("utf-8")),
        })
    manifest_path.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Generated {len(all_files)} Android project files in {out_dir}")
    print(f"Packaged archive: {zip_path} ({zip_path.stat().st_size} bytes)")
    print(f"Exported manifest: {manifest_path}")


if __name__ == "__main__":
    main()
