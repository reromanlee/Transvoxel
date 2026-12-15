### Unity Packaging Polish Plan

- Status: In Progress (10/12 tasks complete | Next: E1)
- Total Estimate: 3h 40m (Remaining: 55m)
- Execution Mode: Sequential
- Delivery: 2 PRs (`refactor: unity packaging` -> `A, B, C`; `feature: unity matrix ci` -> `D, E`)
- Goal: Reorder repository root folders, harden dotfiles and line endings, migrate README artwork and modular changelogs, and add a minimal `UnityProject/` harness with hardened GitHub Actions matrix CI while leaving package core C#, HLSL, shader, and scene logic untouched.

### Stack

- Runtime and Language: Unity `6000.3` LTS+ (`URP 17.0.0`), C# `9.0`, Python `3.9+` stdlib (CI hygiene script), GitHub Actions YAML
- Libraries: `com.unity.render-pipelines.universal` (package dependency), `com.unity.test-framework` (CI harness), `com.unity.inputsystem` (sample builds only)
- Verification: `unity_package.py check . --require-package`, `harden_rules.py check . --strict`, `repository_workflow.py check .`, `product_brand.py check --strict`, `clean_markdown.py check .`, `encode_text.py check .`, `line_endings.py check .`, `.github/scripts/check_repository.py`
- Active Skills: `solve-together`, `unity-package`, `harden-rules`, `repository-workflow`, `product-brand`, `clean-markdown`, `clean-text`, `encode-text`, `line-endings`, `dense-text`, `agent-automation`

### Locked Decisions and Invariants

1. Canonical root layout: move `Sources/` to `Documentation/Sources/` via `git mv` preserving Git LFS pointers; keep `UnityPackage/Runtime/Concept.txt` untouched in `Runtime/`; keep `README.md`, `LICENSE.md`, and `CHANGELOG.md` at repository root (superseding open Issue 24, which stays untouched unless explicitly closed).
2. Packaging metadata and core boundary: add `UnityPackage/.npmignore`, remove redundant `"UNITY_EDITOR"` from `UnityPackage/Editor/reromanlee.Transvoxel.Editor.asmdef`, populate lowercase `keywords` in `UnityPackage/package.json` while keeping `"version": "2.0.0"` and `"unity": "6000.3"`; normalize `CRLF -> LF` and final newlines repo-wide (preserving byte-identical `LICENSE.md` <-> `UnityPackage/LICENSE.md` parity), while keeping `CleanMarkdown` and `CleanText` edits strictly outside package core C#/HLSL/shader files.
3. Visual identity and social card: replace `.github/transvoxel-cover.jpg`, `.github/transvoxel-lods.gif`, and `.github/transvoxel-terraforming.gif` with `Documentation/Assets/transvoxel-cover.png` (`1280x720`), `Documentation/Assets/transvoxel-collage.gif` (`1280x632`, `2x 1:1`, `16px` gutter), and `.github/social-preview.png` (or `.jpg` if PNG exceeds `1,000,000 B`, `1280x640`) for manual GitHub upload.
4. HardenRules dotfiles: preserve `*.pdf filter=lfs diff=lfs merge=lfs -text` in `.gitattributes` and set `[*.pdf]` `encodetext = skip` in `.editorconfig`; skip opt-in `.githooks/pre-commit`.
5. Hardened public CI (`UNITY_EMAIL`, `UNITY_LICENSE`, `UNITY_PASSWORD` configured on GitHub): ship cross-OS `hygiene.yml` (`ubuntu-latest`/`windows-latest`/`macos-latest`, self-contained `.github/scripts/check_repository.py` + `npm pack --dry-run`), tree-SHA-gated `continuous-integration.yml` -> reusable `unity.yml` (`6000.3.*` LTS + `6000.5.*` Edit/PlayMode zero-warning tests + 6-platform sample builds with fork-safe `UNITY_LICENSE` guard), nightly `cleanup.yml`, minimal `UnityProject/` harness, and `Documentation/CI.md`.
6. Out of Scope: modifying package core C#, HLSL, compute/surface shaders, tests, `UnityPackage/Runtime/Concept.txt`, `Samples~/InteractiveDemo/` logic, extracting a `DotNet/` core library, bumping package version to `3.0.0`, adding `.githooks/pre-commit`, or closing Issue 24 without explicit approval.

### Scoped File Map

- Primary Scope: repository root, `.github/`, `Documentation/`, `UnityPackage/` (manifests/dotfiles/LF only), `UnityProject/`
- Entry Points: `.editorconfig`, `.gitattributes`, `.gitignore`, `README.md`, `CHANGELOG.md`, `UnityPackage/package.json`, `UnityProject/Packages/manifest.json`, `.github/workflows/continuous-integration.yml`

### Automation Tools

- Tools Used: `unity_package.py`, `harden_rules.py`, `repository_workflow.py`, `product_brand.py`, `clean_markdown.py`, `clean_text.py`, `encode_text.py`, `line_endings.py`, `solve_together.py`, `ffmpeg`
- Promotion Candidates: `.github/scripts/check_repository.py` (self-contained stdlib repository/UPM CI validator for GitHub Actions)
- Bottlenecks and Permission Gaps: Windows sandbox requires `BypassSandbox: true` for git ref/lock mutations, `gh` calls, and Docker Hub tag queries; Python invoked via `& "C:/Program Files/Python315/python.exe"` to bypass WindowsApps stubs.

### Priority Scopes

| Scope | File | Dependency | Status | Est | Notes |
| --- | --- | --- | --- | --- | --- |
| `A` | [a-root-and-harden-rules.md](a-root-and-harden-rules.md) | `Independent` | `Complete (3/3)` | `45m` | Slice 1: root reorder, HardenRules dotfiles, UPM metadata, repo-wide LF. |
| `B` | [b-artwork-and-social-brand.md](b-artwork-and-social-brand.md) | `Depends on: A1` | `Complete (2/2)` | `35m` | Slice 1: `1280x720` cover, `1280x632` collage GIF, `1280x640` social card, `.github/` cleanup. |
| `C` | [c-changelogs-and-documentation.md](c-changelogs-and-documentation.md) | `Depends on: A3, B2` | `Complete (3/3)` | `50m` | Slice 1: modular `CHANGELOG.md`, `README.md` + `Documentation/*.md` polish, Slice 1 verification. |
| `D` | [d-unity-project-harness.md](d-unity-project-harness.md) | `Depends on: C3` | `Complete (2/2)` | `35m` | Slice 2: Docker Hub `unityci/editor` probe and minimal `UnityProject/` test/build harness. |
| `E` | [e-github-workflows-and-ci-docs.md](e-github-workflows-and-ci-docs.md) | `Depends on: D2` | `Pending (0/2)` | `55m` | Slice 2: self-contained CI checker, `hygiene`/`CI`/`unity`/`cleanup` workflows, `Documentation/CI.md`. |

### Notes

1. GitHub Actions secrets `UNITY_EMAIL`, `UNITY_LICENSE`, and `UNITY_PASSWORD` were verified present via `gh secret list` on 2026-12-15.
2. Locked live Docker Hub `unityci/editor` versions (all 7 modules `base`, `android`, `ios`, `linux-il2cpp`, `mac-mono`, `webgl`, `windows-mono` verified on `-3` and `-4` tags): `6000.3.28f1` (Unity 6.3 LTS) and `6000.5.11f1` (Unity 6.5); UPM packages verified on `packages.unity.com`: `com.unity.test-framework` `1.4.6`, `com.unity.inputsystem` `1.20.2`.
