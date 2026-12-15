### D. Minimal UnityProject CI Harness (Depends on: C3 | Est: 35m)

### Context and Approach

Starts Slice 2 (`feature: unity matrix ci`). Probes live Docker Hub `unityci/editor` tags for Unity `6000.3.*` LTS and `6000.5.*` across all target build modules so CI workflows never reference unverified images, then scaffolds a zero-bloat `UnityProject/` test and sample-player build harness matching `UnityPackage` contracts.

- [ ] D1. Probe live unityci/editor tags for Unity 6000.3 LTS and 6000.5 (Depends on: C3 | Tier: Middle | Effort: Medium | Est: 15m)
  - Context: `UnityPackage/package.json` requires Unity `6000.3` or newer (`EntityId` / `GetEntityId()`). Pinning exact published `unityci/editor` versions across `base`, `linux-il2cpp`, `windows-mono`, `mac-mono`, `webgl`, `android`, and `ios` eliminates broken Docker pulls on the first CI run.
  - Scope & Entry: `Scope: CI version lock in plan hub`, `Entry: Documentation/Plans/unity-packaging-polish/README.md`
  - Action: Query Docker Hub API for `unityci/editor` tags matching `6000.3.*` and `6000.5.*` across required platform modules (`base`, `linux-il2cpp`, `windows-mono`, `mac-mono`, `webgl`, `android`, `ios`) and verify compatible `com.unity.inputsystem` and `com.unity.test-framework` package versions for Unity 6.3+; record the locked version strings in `### Notes` of `Documentation/Plans/unity-packaging-polish/README.md`.
  - Verify: Docker Hub API confirms `200 OK` tags exist for every planned `(unityVersion, module)` pair and locked versions are recorded in `Documentation/Plans/unity-packaging-polish/README.md`.

- [ ] D2. Scaffold minimal UnityProject harness and PlayerBuild script (Depends on: D1 | Tier: Middle | Effort: High | Est: 20m)
  - Context: GameCI `unity-test-runner` and `unity-builder` require a minimal Unity project referencing `file:../../UnityPackage`, declaring `"testables": ["com.reromanlee.transvoxel"]`, and providing a deterministic `PlayerBuild.Build` entry point for `Samples~/InteractiveDemo/Scenes/TransvoxelDemo.unity`.
  - Scope & Entry: `Scope: UnityProject/`, `Entry: UnityProject/.gitignore`, `UnityProject/Packages/manifest.json`, `UnityProject/Assets/Editor/PlayerBuild.cs`, `UnityProject/Assets/Editor/PlayerBuild.cs.meta`
  - Action: Create `UnityProject/.gitignore` ignoring `Library/`, `Logs/`, `Temp/`, `UserSettings/`, `Obj/`, `obj/`, `Build/`, `Builds/`, `MemoryCaptures/`, `ProjectSettings/`, `Packages/packages-lock.json`, `*.csproj`, `*.sln`, `/Assets/Samples/`, and `/Assets/Samples.meta`; author `UnityProject/Packages/manifest.json` with `"com.reromanlee.transvoxel": "file:../../UnityPackage"`, `"com.unity.test-framework"`, minimal `com.unity.modules.*` (`imgui`, `jsonserialize`, `physics`, `ui`, `uielements`), and `"testables": ["com.reromanlee.transvoxel"]` (`0` template bloat); author `UnityProject/Assets/Editor/PlayerBuild.cs` (C# 9.0, explicit braces, `CleanText`) building `Assets/Samples/InteractiveDemo/Scenes/TransvoxelDemo.unity` across Desktop/WebGL/Android (IL2CPP ARM64)/iOS targets; generate tracked `.meta` files for `UnityProject/Assets/Editor/` (`Assets.meta`, `Editor.meta`, `PlayerBuild.cs.meta`) with unique 32-hex GUIDs.
  - Verify: `unity_package.py check . --require-package` exits `0` with `0` `[manifest-bloat]` or `.meta` errors, `harden_rules.py check . --strict` exits `0`, and `line_endings.py check UnityProject/` exits `0`.
