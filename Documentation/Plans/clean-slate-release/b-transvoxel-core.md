### B. Transvoxel Core Package (Depends on: A2 | Est: 20m)

### Context and Approach

Land the core Unity Package Manager (`UnityPackage/`) runtime, GPU compute shaders, URP dithered and palette shaders, editor inspectors/windows, and clean `1.0.0` package metadata (deferring `samples` registration until Scope C adds `Samples~/InteractiveDemo/`) with zero edits to any C#, HLSL, shader, or `.meta` file from `TransvoxelOld`.

- [x] B1. Copy core UnityPackage Runtime, Editor, and 1.0.0 manifests (Depends on: A2 | Tier: Middle | Effort: Medium | Est: 20m)
  - Context: Preserves byte-for-byte parity with the tested Unity `6000.3`/`6000.5` implementation while resetting `UnityPackage/package.json` to `"version": "1.0.0"` and keeping `"samples"` omitted until `Samples~/` exists in PR 3.
  - Scope & Entry: `Scope: UnityPackage/`, `Entry: UnityPackage/package.json`, `UnityPackage/LICENSE.md`, `UnityPackage/.npmignore`, `UnityPackage/Runtime/`
  - Action: Branch `feature/transvoxel-core` from `main`; copy `UnityPackage/LICENSE.md`, `UnityPackage/LICENSE.md.meta`, `UnityPackage/.npmignore`, `UnityPackage/package.json.meta`, `UnityPackage/Runtime.meta`, `UnityPackage/Runtime/`, `UnityPackage/Editor.meta`, and `UnityPackage/Editor/` byte-for-byte from `E:\github-reromanlee\TransvoxelOld`; write `UnityPackage/package.json` with `"version": "1.0.0"` and without the `"samples"` array; verify GUID pairing, `.asmdef` DAG, and C# 9.0 syntax before committing with SSH signing.
  - Verify: Python verification confirms `0` orphaned or missing `.meta` files, `0` duplicate 32-hex GUIDs, `LICENSE.md` equals `UnityPackage/LICENSE.md` byte-for-byte, every copied file under `Runtime/` and `Editor/` matches `TransvoxelOld` SHA256, and `repository_workflow.py check-branch` exits `0`.
