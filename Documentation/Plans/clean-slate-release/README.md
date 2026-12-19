### Clean Slate 1.0.0 Release Plan

- Status: In Progress (4/8 tasks complete | Next: D1)
- Total Estimate: 2h 10m (Remaining: 1h 15m)
- Execution Mode: Sequential
- Delivery: 6 PRs (`create: repository base` -> `A`; `feature: transvoxel core` -> `B`; `feature: interactive demo` -> `C`; `feature: package tests` -> `D`; `create: docs and visuals` -> `E`; `feature: unity matrix ci` -> `F`)
- Goal: Populate the empty `reromanlee/Transvoxel` repository with a clean, verified signed git history starting from an empty SSH-signed root commit on `main`, landing the complete current `TransvoxelOld` codebase across 6 sequential squash-merged `repository-workflow` PRs as `1.0.0`, passing cross-OS CI, and publishing lightweight tag `1.0.0` plus GitHub Release `v1.0.0` with a freshly packed `com.reromanlee.transvoxel-1.0.0.tgz` tarball.

### Stack

- Runtime and Language: Unity `6000.3` LTS+ (`URP 17.0.0`), C# `9.0`, HLSL / Compute Shaders, Python `3.9+` stdlib, GitHub Actions YAML, Git `2.56+` with SSH signing (`ED25519`) and Git LFS `3.8+`, `npm 11+`, `gh` CLI
- Libraries: `com.unity.render-pipelines.universal` `17.0.0`, `com.unity.test-framework` `1.4.6`, `com.unity.inputsystem` `1.20.2` (sample builds only)
- Verification: `.github/scripts/check_repository.py`, `repository_workflow.py check`, `solve_together.py check`, `unity_package.py check`, `harden_rules.py check --strict`, `product_brand.py check --strict`, `clean_markdown.py check`, `clean_text.py check`, `encode_text.py check`, `line_endings.py check`, `npm pack --dry-run --json`, `gh pr checks --watch`
- Active Skills: `solve-together`, `repository-workflow`, `sanity-check`, `unity-package`, `harden-rules`, `clean-markdown`, `clean-text`, `encode-text`, `line-endings`, `dense-text`, `agent-automation`

### Locked Decisions and Invariants

1. Signed history and merge model: create one empty initial commit (`create: empty repository`) on `main` signed locally with the configured ED25519 SSH key (`git@reromanlee.com`); land all repository content exclusively through 6 sequential `repository-workflow` pull requests whose branch commits are locally SSH-signed and merged via `gh pr merge --squash --delete-branch` (`<title> (#N)` signed by GitHub's Verified GPG key, `0` history rewrites). Rejected fast-forward manual merges to preserve native `repository-workflow` squash PR auditability.
2. Clean-slate `1.0.0` reset: instead of replaying `TransvoxelOld` `1.0.0..2.1.0` legacy root-layout commits and `~60 MB` of superseded GIF blobs, split the current latest `TransvoxelOld` HEAD (`7858e0f`) cleanly across 6 logical subsystem PRs (`A` -> `F`), resetting package SemVer to `1.0.0`, replacing `CHANGELOG.md` and `Documentation/Changelogs/` with a clean `Transvoxel-1.0.0.md`, and stripping legacy `<= 2.0.0` root-install references from `README.md` and `Documentation/INSTALLATION.md`.
3. Byte-for-byte code and asset fidelity: copy all C#, HLSL, compute/surface shaders, scenes, UI Toolkit files, ScriptableObject assets, textures, `.meta` files, `.asmdef` files, `UnityProject/` harness, `.github/scripts/check_repository.py`, `.github/workflows/*.yml`, `Documentation/Sources/` (keeping both Eric Lengyel PDFs on Git LFS from PR 1), `Documentation/Assets/`, `.github/social-preview.png`, and archived `Documentation/Plans/unity-packaging-polish/` byte-for-byte untouched from `E:\github-reromanlee\TransvoxelOld`. Commit this migration plan in `Documentation/Plans/clean-slate-release/` starting in PR 1 and updating status to `Complete` in PR 6.
4. Release `1.0.0` contract: publish lightweight tag `1.0.0` and GitHub Release titled `v1.0.0` (`--latest`) using `Documentation/Changelogs/Transvoxel-1.0.0.md` plus a `### Tarball package` (`Name`, `Size`, `SHA256`) footer and attaching freshly packed `com.reromanlee.transvoxel-1.0.0.tgz` (`<= 2.5 MB`).
5. Out of Scope: modifying package C#, HLSL, shader, scene, test, or sample logic; refactoring `Documentation/Plans/unity-packaging-polish/`; editing the GitHub repository description; migrating open issues from `TransvoxelOld`; uploading `.github/social-preview.png` via GitHub web settings; or setting Unity CI secrets (`UNITY_LICENSE`, `UNITY_EMAIL`, `UNITY_PASSWORD` remain manual in GitHub Settings, so `continuous-integration.yml` skips `unity.yml` cleanly with a notice until configured).

### Scoped File Map

- Primary Scope: repository root, `.github/`, `Documentation/`, `UnityPackage/`, `UnityProject/`
- Entry Points: `.gitattributes`, `LICENSE.md`, `UnityPackage/package.json`, `README.md`, `CHANGELOG.md`, `Documentation/Changelogs/Transvoxel-1.0.0.md`, `Documentation/INSTALLATION.md`, `.github/workflows/hygiene.yml`

### Automation Tools

- Tools Used: `solve_together.py`, `repository_workflow.py`, `unity_package.py`, `harden_rules.py`, `product_brand.py`, `clean_markdown.py`, `clean_text.py`, `encode_text.py`, `line_endings.py`, `.github/scripts/check_repository.py`, `git`, `git-lfs`, `gh`, `npm`, and a scratch Python file-copy and SHA256-parity helper
- Promotion Candidates: None (one-off clean-slate repository migration helper stays in scratch)
- Bottlenecks and Permission Gaps: Invoke Python via `& "C:/Program Files/Python315/python.exe"` to avoid WindowsApps stubs, pass `-c core.fsmonitor=false` on git status/diff, and watch Git LFS upload latency on the `59.4 MB` terrain reference PDF during PR 1 push.

### Priority Scopes

| Scope | File | Dependency | Status | Est | Notes |
| --- | --- | --- | --- | --- | --- |
| `A` | [a-repository-base.md](a-repository-base.md) | `Independent` | `Complete (2/2)` | `20m` | Empty signed root commit + PR 1 (`create: repository base`). |
| `B` | [b-transvoxel-core.md](b-transvoxel-core.md) | `Depends on: A2` | `Complete (1/1)` | `20m` | PR 2 (`feature: transvoxel core`): Runtime, Editor, `1.0.0` manifests. |
| `C` | [c-interactive-demo.md](c-interactive-demo.md) | `Depends on: B1` | `Complete (1/1)` | `15m` | PR 3 (`feature: interactive demo`): `Samples~/InteractiveDemo` + manifest registration. |
| `D` | [d-package-tests.md](d-package-tests.md) | `Depends on: C1` | `Pending (0/1)` | `15m` | PR 4 (`feature: package tests`): `Tests/Editor` and `Tests/Runtime`. |
| `E` | [e-docs-and-visuals.md](e-docs-and-visuals.md) | `Depends on: D1` | `Pending (0/1)` | `25m` | PR 5 (`create: docs and visuals`): `1.0.0` README, CHANGELOG, docs, brand artwork. |
| `F` | [f-unity-matrix-ci.md](f-unity-matrix-ci.md) | `Depends on: E1` | `Pending (0/2)` | `35m` | PR 6 (`feature: unity matrix ci`) + `1.0.0` tag, release `v1.0.0`, and `.tgz` tarball. |

### Notes

1. `TransvoxelOld` (`E:\github-reromanlee\TransvoxelOld`) stays strictly read-only throughout execution (`0` mutations to the old repository).
2. `git lfs install --local` runs in `A1` before staging `Documentation/Sources/*.pdf` in `A2` so `.gitattributes` filters both PDFs into LFS pointers from the first commit.
3. If `UNITY_LICENSE`, `UNITY_EMAIL`, and `UNITY_PASSWORD` are added to `reromanlee/Transvoxel` before PR 6 opens, `unity.yml` will run full Unity `6000.3.28f1` and `6000.5.11f1` tests and 6-platform sample builds automatically; otherwise `continuous-integration.yml` skips Unity cleanly with a notice while `hygiene.yml` enforces all 3 desktop OS checks and `npm pack --dry-run`.
