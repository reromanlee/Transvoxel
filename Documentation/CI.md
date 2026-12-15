### Continuous integration in detail

Four workflows in `.github/workflows/` verify repository packaging and hygiene across all three desktop operating systems, run Unity EditMode and PlayMode tests with zero-warning compilation checks, build the Interactive Demo sample across six target platforms, and sweep stale caches and artifacts nightly.

| Workflow | File | Automatic triggers | Manual trigger | Scope | Storage per run |
| --- | --- | --- | --- | --- | --- |
| `Hygiene` | `hygiene.yml` | Every pull request and push to `main` | `workflow_dispatch` | `ubuntu-latest`, `windows-latest`, `macos-latest`: `.github/scripts/check_repository.py` + `UnityPackage/` `npm pack --dry-run` (`<= 2.5 MB` budget) | `0 B` |
| `Continuous integration` | `continuous-integration.yml` | Pull request and push to `main` (ignoring `.md`, `.jpg`, `.png`, `.gif`, `.svg`, `.pdf`) | `workflow_dispatch` | Tree-SHA deduplication gate (`passed-files-<tree>`) and `UNITY_LICENSE` availability check invoking `unity.yml` | `41 B` marker (`7d`) |
| `Unity` | `unity.yml` | Reusable `workflow_call` invoked by `continuous-integration.yml` | Via `continuous-integration.yml` | EditMode and PlayMode tests on `6000.3.28f1` and `6000.5.11f1` + 6-platform sample player builds (`StandaloneLinux64`, `StandaloneWindows64`, `StandaloneOSX`, `WebGL`, `Android`, `iOS`) | Test logs (`7d`) + `UnityProject/Library` caches |
| `Cleanup` | `cleanup.yml` | Nightly at `04:00 UTC` | `workflow_dispatch` (`olderThanHours`) | Deletes caches and artifacts from deleted branches or idle beyond `olderThanHours` (`24` default) while skipping whenever another run is active | Reclaims stale caches and artifacts |

### Hygiene checks

`.github/workflows/hygiene.yml` requires zero repository secrets and runs on every pull request (including external forks) across Linux, Windows, and macOS:

1. Runs `.github/scripts/check_repository.py` (Python 3.9+ standard library only) to validate canonical `UnityPackage/` root layout, `UnityPackage/.npmignore`, `LICENSE.md` byte-for-byte parity, `package.json` schema and sample paths, `.meta` pairing and unique 32-hex GUIDs across `UnityPackage/` and `UnityProject/Assets/`, `.asmdef` platform/test constraints and acyclic dependency graph, C# 9.0 syntax compliance, `UnityProject/Packages/manifest.json` zero-bloat rules, UTF-8 encoding and LF line endings, `CleanMarkdown` and `CleanText` on docs, and bidirectional `CHANGELOG.md` to `Documentation/Changelogs/` parity.
2. Runs `npm pack --dry-run --json` inside `UnityPackage/` to verify that the published tarball stays under `2.5 MB` and excludes `.github/`, `.claude/`, `.agents/`, and `Sources/`.

### Unity test and player build matrix

`.github/workflows/continuous-integration.yml` avoids redundant runs after squash merges to `main` by looking up a 7-day `passed-files-<tree>` artifact matching the exact Git tree SHA verified on the pull request. When `UNITY_LICENSE` is absent (such as external fork pull requests), the gate emits a `::notice::` annotation and skips the Unity workflow cleanly while `Hygiene` still enforces packaging and documentation rules.

When `UNITY_LICENSE`, `UNITY_EMAIL`, and `UNITY_PASSWORD` secrets are available, `.github/workflows/unity.yml` runs two parallel lanes on `ubuntu-latest` with `lfs: false` checkout so reference PDFs are never downloaded into CI containers:

1. `Tests`: executes both EditMode and PlayMode suites via `game-ci/unity-test-runner` on Unity `6000.3.28f1` (Unity 6.3 LTS minimum supported version) and `6000.5.11f1` (latest Unity 6 stream), fails if any `warning CS` line references `UnityPackage` or `com.reromanlee.transvoxel`, and retains `test-results-<version>` logs for 7 days. PlayMode render tests skip cleanly under `-nographics` via `Assert.Ignore` while EditMode watertightness, material, shader, and stats suites run in full.
2. `Build`: swaps `testables` for `com.unity.inputsystem` (`1.20.2`), copies `UnityPackage/Samples~` into `UnityProject/Assets/Samples`, and builds `TransvoxelDemo.unity` through `reromanlee.Transvoxel.ContinuousIntegration.PlayerBuild.Build` across `StandaloneLinux64`, `StandaloneWindows64`, `StandaloneOSX`, `WebGL`, `Android` (IL2CPP ARM64), and `iOS` on both `6000.3.28f1` and `6000.5.11f1`.

### Cache and artifact retention

1. `UnityProject/Library` caches are keyed by Unity version, target platform (for builds), and file hashes of `UnityPackage/**` and `UnityProject/**`.
2. `test-results-*` and `passed-files-*` artifacts expire after 7 days.
3. `.github/workflows/cleanup.yml` checks active workflow runs before deleting anything, exiting untouched if any other workflow is queued or running, and preserving unexpired `test-results-*` and `passed-files-*` artifacts on active branches unless `olderThanHours` is set to `0`.
