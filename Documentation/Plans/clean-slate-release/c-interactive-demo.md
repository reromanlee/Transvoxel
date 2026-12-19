### C. Interactive Demo Sample (Depends on: B1 | Est: 15m)

### Context and Approach

Add the importable `Samples~/InteractiveDemo` package sample and register its `"samples"` metadata in `UnityPackage/package.json` as a self-contained PR so sample assets and UI Toolkit controls stay cleanly isolated in history.

- [ ] C1. Copy InteractiveDemo sample and register package.json sample entry (Depends on: B1 | Tier: Low | Effort: Low | Est: 15m)
  - Context: Brings in the full ready-to-play URP scene, fly camera, terraforming controller, four-material palette textures, UI Toolkit panel, and mouse-only UI tests byte-for-byte while restoring the `"samples"` array in `UnityPackage/package.json`.
  - Scope & Entry: `Scope: UnityPackage/Samples~/InteractiveDemo/ and UnityPackage/package.json`, `Entry: UnityPackage/package.json`, `UnityPackage/Samples~/InteractiveDemo/`
  - Action: Branch `feature/interactive-demo` from `main`; copy `UnityPackage/Samples~/InteractiveDemo/` byte-for-byte from `E:\github-reromanlee\TransvoxelOld`; restore the exact `"samples"` block in `UnityPackage/package.json` keeping `"version": "1.0.0"`; commit locally with SSH signing.
  - Verify: Every file in `UnityPackage/Samples~/InteractiveDemo/` matches `TransvoxelOld` SHA256, `UnityPackage/package.json` parses as valid JSON with existing sample path `Samples~/InteractiveDemo`, `npm pack --dry-run --json` in `UnityPackage/` stays under `2,500,000 B`, and `repository_workflow.py check-branch` exits `0`.
