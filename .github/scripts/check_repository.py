#!/usr/bin/env python3
"""Self-contained CI hygiene and Unity Package Manager validator for Transvoxel."""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys


REPO_ROOT = Path(__file__).resolve().parents[2]
UNITY_PACKAGE_DIR = REPO_ROOT / "UnityPackage"
UNITY_PROJECT_DIR = REPO_ROOT / "UnityProject"

ALLOWED_PACKAGE_ROOT_ENTRIES = frozenset(
    {
        "Runtime",
        "Editor",
        "Tests",
        "Samples~",
        "Documentation~",
        "package.json",
        "LICENSE.md",
        ".npmignore",
        "CHANGELOG.md",
        "README.md",
    }
)

BLOAT_MANIFEST_PREFIXES = (
    "com.unity.collab-proxy",
    "com.unity.feature.",
    "com.unity.ide.",
    "com.unity.timeline",
    "com.unity.visualscripting",
)

BINARY_SUFFIXES = frozenset(
    {
        ".a",
        ".aar",
        ".dll",
        ".dylib",
        ".exr",
        ".gif",
        ".ico",
        ".jar",
        ".jpeg",
        ".jpg",
        ".otf",
        ".pdb",
        ".pdf",
        ".png",
        ".so",
        ".tga",
        ".tgz",
        ".ttf",
        ".unitypackage",
        ".wasm",
        ".webp",
        ".woff",
        ".woff2",
        ".zip",
    }
)

SKIP_DIRS = frozenset(
    {
        ".git",
        "Library",
        "Temp",
        "Logs",
        "Obj",
        "obj",
        "bin",
        "Build",
        "Builds",
        "UserSettings",
        "__pycache__",
        "node_modules",
    }
)

GUID_RE = re.compile(r"(?m)^guid:\s*([0-9a-f]{32})\s*$")
FORMAT_RE = re.compile(r"(?m)^fileFormatVersion:\s*2\s*$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")
PACKAGE_NAME_RE = re.compile(r"^com\.[a-z0-9-]+\.[a-z0-9.-]+$")
UNITY_VER_RE = re.compile(r"^(\d+)\.(\d+)$")
FILE_SCOPED_NS_RE = re.compile(r"(?m)^\s*namespace\s+[A-Za-z_][A-Za-z0-9_.]*\s*;")
GLOBAL_USING_RE = re.compile(r"(?m)^\s*global\s+using\s+")
CHANGELOG_ROW_RE = re.compile(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*\[([^\]]+)\]\(([^)]+)\)\s*\|$")
BAD_HEADING_RE = re.compile(r"^(#{1,2}|#{4,6})\s+")
HTML_TABLE_OR_IMG_RE = re.compile(r"<(?:table|tr|td|th|img|sup)\b", re.IGNORECASE)
NON_ASCII_RE = re.compile(r"[^\t\n\r\x20-\x7e]")


def check_package_layout(errors: list[str]) -> None:
    if not UNITY_PACKAGE_DIR.is_dir():
        errors.append("UnityPackage/: directory missing")
        return

    for entry in sorted(UNITY_PACKAGE_DIR.iterdir()):
        if entry.name.endswith(".meta"):
            continue
        if entry.name not in ALLOWED_PACKAGE_ROOT_ENTRIES:
            errors.append(f"UnityPackage/{entry.name}: non-canonical UPM root entry")

    npmignore = UNITY_PACKAGE_DIR / ".npmignore"
    if not npmignore.is_file():
        errors.append("UnityPackage/.npmignore: missing")
    else:
        lines = {line.strip() for line in npmignore.read_text(encoding="utf-8").splitlines()}
        for required in (".claude/", ".agents/"):
            if required not in lines:
                errors.append(f"UnityPackage/.npmignore: missing '{required}' rule")

    root_license = REPO_ROOT / "LICENSE.md"
    pkg_license = UNITY_PACKAGE_DIR / "LICENSE.md"
    if not root_license.is_file() or not pkg_license.is_file():
        errors.append("LICENSE.md: missing at root or UnityPackage/")
    elif root_license.read_bytes() != pkg_license.read_bytes():
        errors.append("UnityPackage/LICENSE.md: bytes differ from root LICENSE.md")


def check_package_json(errors: list[str]) -> None:
    manifest_path = UNITY_PACKAGE_DIR / "package.json"
    if not manifest_path.is_file():
        errors.append("UnityPackage/package.json: missing")
        return

    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"UnityPackage/package.json: invalid JSON ({exc})")
        return

    name = data.get("name", "")
    if not isinstance(name, str) or not PACKAGE_NAME_RE.match(name) or len(name) > 214:
        errors.append(f"UnityPackage/package.json: invalid name '{name}'")

    version = data.get("version", "")
    if not isinstance(version, str) or not SEMVER_RE.match(version):
        errors.append(f"UnityPackage/package.json: invalid SemVer version '{version}'")

    unity = data.get("unity", "")
    match = UNITY_VER_RE.match(unity) if isinstance(unity, str) else None
    if not match or (int(match.group(1)), int(match.group(2))) < (2022, 3):
        errors.append(f"UnityPackage/package.json: unity must be >= 2022.3 (got '{unity}')")

    for field in ("displayName", "description", "license", "licensesUrl", "documentationUrl", "changelogUrl"):
        val = data.get(field)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"UnityPackage/package.json: missing or empty '{field}'")
        elif NON_ASCII_RE.search(val):
            errors.append(f"UnityPackage/package.json: non-ASCII characters in '{field}'")

    author = data.get("author")
    if not isinstance(author, dict) or not str(author.get("name", "")).strip():
        errors.append("UnityPackage/package.json: missing author.name")

    keywords = data.get("keywords")
    if not isinstance(keywords, list) or not keywords:
        errors.append("UnityPackage/package.json: keywords must be a non-empty lowercase list")
    else:
        for kw in keywords:
            if not isinstance(kw, str) or kw != kw.lower() or not kw.strip():
                errors.append(f"UnityPackage/package.json: invalid keyword '{kw}'")

    samples = data.get("samples", [])
    if not isinstance(samples, list) or not samples:
        errors.append("UnityPackage/package.json: must register at least one sample")
    else:
        for sample in samples:
            rel_path = sample.get("path", "") if isinstance(sample, dict) else ""
            target = UNITY_PACKAGE_DIR / rel_path
            if not rel_path or not target.is_dir():
                errors.append(f"UnityPackage/package.json: sample path '{rel_path}' does not exist")


def check_meta_and_guids(errors: list[str]) -> None:
    seen_guids: dict[str, str] = {}

    def scan_tree(root: Path, skip_hidden_root: bool) -> None:
        if not root.is_dir():
            return
        for path in sorted(root.rglob("*")):
            rel = path.relative_to(REPO_ROOT).as_posix()
            parts = path.relative_to(root).parts
            if any(part in SKIP_DIRS for part in parts):
                continue
            if path.name.startswith("."):
                continue
            if path.name.endswith("~"):
                continue
            if path.name.endswith(".meta"):
                asset = path.with_name(path.name[:-5])
                if not asset.exists():
                    errors.append(f"{rel}: orphaned .meta file")
                    continue
                content = path.read_text(encoding="utf-8", errors="replace")
                if not FORMAT_RE.search(content):
                    errors.append(f"{rel}: missing 'fileFormatVersion: 2'")
                guid_match = GUID_RE.search(content)
                if not guid_match:
                    errors.append(f"{rel}: missing valid 32-hex lowercase guid")
                else:
                    guid = guid_match.group(1)
                    if guid in seen_guids:
                        errors.append(f"{rel}: duplicate guid {guid} (already in {seen_guids[guid]})")
                    else:
                        seen_guids[guid] = rel
            else:
                if skip_hidden_root and len(parts) == 1 and path.name in ("Samples~", "Documentation~"):
                    continue
                # Children directly under Samples~/ are sample roots that Unity imports as folders without needing Samples~.meta.
                if len(parts) == 2 and parts[0] == "Samples~":
                    continue
                meta_path = path.with_name(path.name + ".meta")
                if not meta_path.is_file():
                    errors.append(f"{rel}: missing paired .meta file")

    scan_tree(UNITY_PACKAGE_DIR, skip_hidden_root=True)
    scan_tree(UNITY_PROJECT_DIR / "Assets", skip_hidden_root=False)


def check_asmdefs(errors: list[str]) -> None:
    graph: dict[str, list[str]] = {}
    asmdef_paths: dict[str, str] = {}

    for path in sorted(UNITY_PACKAGE_DIR.rglob("*.asmdef")):
        rel = path.relative_to(REPO_ROOT).as_posix()
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{rel}: invalid JSON ({exc})")
            continue

        asm_name = data.get("name", "")
        if not asm_name:
            errors.append(f"{rel}: missing assembly name")
            continue
        if asm_name in asmdef_paths:
            errors.append(f"{rel}: duplicate assembly name '{asm_name}' (already in {asmdef_paths[asm_name]})")
        asmdef_paths[asm_name] = rel

        refs = [r for r in data.get("references", []) if isinstance(r, str) and not r.startswith("GUID:")]
        graph[asm_name] = refs

        include_platforms = data.get("includePlatforms", [])
        define_constraints = data.get("defineConstraints", [])
        if "Editor" in include_platforms and "UNITY_EDITOR" in define_constraints:
            errors.append(f"{rel}: redundant 'UNITY_EDITOR' in defineConstraints with Editor includePlatforms")

        is_test_asm = "/Tests/" in f"/{rel}"
        if is_test_asm:
            if data.get("overrideReferences") is not True:
                errors.append(f"{rel}: test assembly must set overrideReferences=true")
            if "nunit.framework.dll" not in data.get("precompiledReferences", []):
                errors.append(f"{rel}: test assembly must include nunit.framework.dll in precompiledReferences")
            if data.get("autoReferenced") is not False:
                errors.append(f"{rel}: test assembly must set autoReferenced=false")
            if "UNITY_INCLUDE_TESTS" not in define_constraints:
                errors.append(f"{rel}: test assembly must include UNITY_INCLUDE_TESTS in defineConstraints")

    visiting: set[str] = set()
    visited: set[str] = set()

    def dfs(node: str) -> None:
        visiting.add(node)
        for dep in graph.get(node, ()):
            if dep not in graph:
                continue
            if dep in visiting:
                errors.append(f"asmdef cycle detected involving '{node}' -> '{dep}'")
            elif dep not in visited:
                dfs(dep)
        visiting.remove(node)
        visited.add(node)

    for asm_name in sorted(graph):
        if asm_name not in visited:
            dfs(asm_name)


def check_csharp_version(errors: list[str]) -> None:
    for root in (UNITY_PACKAGE_DIR, UNITY_PROJECT_DIR / "Assets"):
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*.cs")):
            rel = path.relative_to(REPO_ROOT).as_posix()
            text = path.read_text(encoding="utf-8")
            if FILE_SCOPED_NS_RE.search(text):
                errors.append(f"{rel}: C# 10 file-scoped namespace not allowed in Unity C# 9.0 sources")
            if GLOBAL_USING_RE.search(text):
                errors.append(f"{rel}: C# 10 global using directive not allowed in Unity C# 9.0 sources")


def check_unity_project_manifest(errors: list[str]) -> None:
    manifest_path = UNITY_PROJECT_DIR / "Packages" / "manifest.json"
    if not manifest_path.is_file():
        errors.append("UnityProject/Packages/manifest.json: missing")
        return

    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"UnityProject/Packages/manifest.json: invalid JSON ({exc})")
        return

    deps = data.get("dependencies", {})
    if deps.get("com.reromanlee.transvoxel") != "file:../../UnityPackage":
        errors.append("UnityProject/Packages/manifest.json: com.reromanlee.transvoxel must point to file:../../UnityPackage")

    testables = data.get("testables", [])
    if "com.reromanlee.transvoxel" not in testables:
        errors.append("UnityProject/Packages/manifest.json: com.reromanlee.transvoxel missing from testables")

    for dep in sorted(deps):
        if any(dep.startswith(prefix) for prefix in BLOAT_MANIFEST_PREFIXES):
            errors.append(f"UnityProject/Packages/manifest.json: template bloat package '{dep}'")


def check_text_encoding_and_eol(errors: list[str]) -> None:
    for path in sorted(REPO_ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(REPO_ROOT).parts
        if any(part in SKIP_DIRS for part in rel_parts):
            continue
        if path.suffix.lower() in BINARY_SUFFIXES:
            continue

        raw = path.read_bytes()
        if b"\x00" in raw[:8192]:
            continue

        rel = path.relative_to(REPO_ROOT).as_posix()
        try:
            raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"{rel}: invalid UTF-8 ({exc})")
            continue

        expect_crlf = path.suffix.lower() in {".bat", ".cmd"}
        has_crlf = b"\r\n" in raw
        has_lone_cr = b"\r" in raw.replace(b"\r\n", b"")
        if has_lone_cr:
            errors.append(f"{rel}: contains lone CR line breaks")
        elif expect_crlf and b"\n" in raw.replace(b"\r\n", b""):
            errors.append(f"{rel}: batch file must use CRLF line endings")
        elif not expect_crlf and has_crlf:
            errors.append(f"{rel}: must use LF line endings (found CRLF)")

        if raw and not raw.endswith(b"\n"):
            errors.append(f"{rel}: missing final newline")


def check_docs_and_changelogs(errors: list[str]) -> None:
    changelog_index = REPO_ROOT / "CHANGELOG.md"
    changelogs_dir = REPO_ROOT / "Documentation" / "Changelogs"
    if not changelog_index.is_file() or not changelogs_dir.is_dir():
        errors.append("CHANGELOG.md / Documentation/Changelogs/: missing modular changelog structure")
    else:
        linked: set[str] = set()
        for line in changelog_index.read_text(encoding="utf-8").splitlines():
            match = CHANGELOG_ROW_RE.match(line.strip())
            if match:
                target = (REPO_ROOT / match.group(4)).resolve()
                if not target.is_file():
                    errors.append(f"CHANGELOG.md: broken changelog link '{match.group(4)}'")
                else:
                    linked.add(target.name)
        existing = {p.name for p in changelogs_dir.glob("*.md")}
        for orphan in sorted(existing - linked):
            errors.append(f"Documentation/Changelogs/{orphan}: not indexed in CHANGELOG.md")

    markdown_files = [
        REPO_ROOT / "README.md",
        REPO_ROOT / "CHANGELOG.md",
        *sorted((REPO_ROOT / "Documentation").glob("*.md")),
        *sorted(changelogs_dir.glob("*.md")),
    ]
    for path in markdown_files:
        if not path.is_file():
            continue
        rel = path.relative_to(REPO_ROOT).as_posix()
        in_fence = False
        for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            stripped = line.lstrip()
            if stripped.startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            if BAD_HEADING_RE.match(line):
                errors.append(f"{rel}:{line_no}: use '###' H3 headings only")
            if HTML_TABLE_OR_IMG_RE.search(line):
                errors.append(f"{rel}:{line_no}: raw HTML tag not allowed in CleanMarkdown")
            if NON_ASCII_RE.search(line):
                errors.append(f"{rel}:{line_no}: non-ASCII character outside CleanText policy")


def main() -> int:
    errors: list[str] = []
    check_package_layout(errors)
    check_package_json(errors)
    check_meta_and_guids(errors)
    check_asmdefs(errors)
    check_csharp_version(errors)
    check_unity_project_manifest(errors)
    check_text_encoding_and_eol(errors)
    check_docs_and_changelogs(errors)

    if errors:
        for item in errors:
            sys.stderr.write(f"ERROR: {item}\n")
        sys.stderr.write(f"check_repository.py: {len(errors)} error(s) found.\n")
        return 1

    print("check_repository.py: all repository and UPM packaging checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
