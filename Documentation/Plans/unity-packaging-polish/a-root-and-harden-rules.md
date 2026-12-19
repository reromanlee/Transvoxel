### A. Root Reorder, HardenRules, and Package Metadata (Independent | Est: 45m)

### Context and Approach

Establishes the canonical `UnityPackage` repository root (`Documentation/`, `UnityPackage/`, `.github/`, root dotfiles and manifests) without modifying any package core C#, HLSL, shader, or scene logic. Preserves Git LFS tracking for Eric Lengyel's reference PDFs during `git mv Sources Documentation/Sources`, preserves `UnityPackage/Runtime/Concept.txt` untouched, and locks repo-wide UTF-8 + LF hygiene via `.editorconfig`, `.gitattributes`, and `.gitignore`.

- [x] A1. Reorder root folders and fix UPM packaging metadata (Independent | Tier: Low | Effort: Low | Est: 15m)
  - Context: Removes the non-canonical root `Sources/` folder while keeping Git LFS pointers intact, resolves `unity_package.py` `[npmignore]` and `[asmdef-platform]` findings, and populates lowercase `package.json` `keywords` without changing package core code or version (`2.0.0`, `"unity": "6000.3"`).
  - Scope & Entry: `Scope: repository root and UnityPackage/ manifests`, `Entry: Documentation/Sources/`, `UnityPackage/.npmignore`, `UnityPackage/Editor/reromanlee.Transvoxel.Editor.asmdef`, `UnityPackage/package.json`
  - Action: Run `git mv Sources Documentation/Sources` and verify `git lfs ls-files` still tracks both PDFs cleanly; run `unity_package.py fix . --write` to create `UnityPackage/.npmignore` (`.claude/`, `.agents/`); remove redundant `"UNITY_EDITOR"` from `defineConstraints` in `UnityPackage/Editor/reromanlee.Transvoxel.Editor.asmdef`; add lowercase domain keywords (`voxel`, `terrain`, `transvoxel`, `octree`, `urp`, `lod`, `procedural`, `compute`) to `UnityPackage/package.json`.
  - Verify: `unity_package.py check . --require-package` reports `0` `[npmignore]`, `0` `[asmdef-platform]`, `0` `[package-json]`, and `0` `.meta`/GUID errors, and `git lfs ls-files` lists both PDFs under `Documentation/Sources/`.

- [x] A2. Persist HardenRules Layer 1 dotfiles (Depends on: A1 | Tier: Middle | Effort: Medium | Est: 15m)
  - Context: Locks UTF-8 encoding, LF line endings, C# brace rules, Unity YAML merge/LF rules, LFS PDF handling, and ignore patterns across IDEs and git checkouts without overwriting `*.pdf filter=lfs diff=lfs merge=lfs -text`.
  - Scope & Entry: `Scope: repository root dotfiles`, `Entry: .editorconfig`, `.gitattributes`, `.gitignore`
  - Action: Author `.editorconfig` (`root = true`, `[*]`: UTF-8, `encodetext_legacy`, LF, final newline, trim trailing whitespace; `[*.cs]` 4 spaces + `csharp_prefer_braces = true:warning`; `[*.{json,yml,yaml,md,markdown,svg}]` 2 spaces; `[*.{ps1,psm1,psd1}]` UTF-8-BOM; `[*.{bat,cmd}]` CRLF; `[*.pdf]` `encodetext = skip` so `encode_text.py` skips ASCII-header PDFs); update `.gitattributes` preserving `*.pdf filter=lfs diff=lfs merge=lfs -text` while adding `* text=auto eol=lf`, Unity `.meta`/`.asmdef`/`.asmref`/shader/UI/YAML `merge=unityyamlmerge eol=lf`, batch CRLF, and binary rules; update `.gitignore` with `.env`, `.env.*`, `.agents/`, `node_modules/`, `dist/`, and `/UnityProject/` generated paths.
  - Verify: `unity_package.py check . --require-package` exits `0`, `encode_text.py check .` exits `0`, and `git check-attr -a -- "Documentation/Sources/Eric Lengyel - Transvoxel Cells.pdf"` reports `filter: lfs` and `text: unset`.

- [x] A3. Normalize LF line endings and final newlines repo-wide (Depends on: A2 | Tier: Low | Effort: Low | Est: 15m)
  - Context: All 151 tracked text files currently store CRLF (some without trailing newline), causing `line_endings.py` and `harden_rules.py` to fail. Byte-level LF normalization touches line breaks only with `0` C#/HLSL/shader logic or comment edits and preserves exact `LICENSE.md` <-> `UnityPackage/LICENSE.md` byte parity.
  - Scope & Entry: `Scope: all tracked text files across repository`, `Entry: LICENSE.md`, `UnityPackage/LICENSE.md`, `.gitattributes`, `.gitignore`
  - Action: Run `line_endings.py fix . --write` to normalize all tracked text files to LF with trailing newlines; verify `LICENSE.md` and `UnityPackage/LICENSE.md` remain byte-identical and `git diff -w -- UnityPackage/Runtime UnityPackage/Editor UnityPackage/Tests UnityPackage/Samples~` shows only the planned Editor `.asmdef` change (`0` C#/HLSL/shader content edits).
  - Verify: `line_endings.py check .` exits `0`, `encode_text.py check .` exits `0`, `unity_package.py check . --require-package` exits `0`, and `git diff -w -- UnityPackage/Runtime UnityPackage/Tests UnityPackage/Samples~` is empty.
