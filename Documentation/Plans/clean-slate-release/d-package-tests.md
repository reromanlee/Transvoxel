### D. Package EditMode and PlayMode Tests (Depends on: C1 | Est: 15m)

### Context and Approach

Land the `UNITY_INCLUDE_TESTS`-gated EditMode and PlayMode render test assemblies byte-for-byte from `TransvoxelOld` as a dedicated PR (`feature: package tests`).

- [ ] D1. Copy EditMode and PlayMode test suites into UnityPackage/Tests (Depends on: C1 | Tier: Low | Effort: Low | Est: 15m)
  - Context: Isolates automated test assemblies and render rigs from runtime/editor delivery while keeping `overrideReferences`, `nunit.framework.dll`, `autoReferenced: false`, and `UNITY_INCLUDE_TESTS` constraints intact.
  - Scope & Entry: `Scope: UnityPackage/Tests/`, `Entry: UnityPackage/Tests/Editor/`, `UnityPackage/Tests/Runtime/`
  - Action: Branch `feature/package-tests` from `main`; copy `UnityPackage/Tests.meta` and `UnityPackage/Tests/` (`Editor/` and `Runtime/`) byte-for-byte from `E:\github-reromanlee\TransvoxelOld`; commit locally with SSH signing.
  - Verify: Every file under `UnityPackage/Tests/` matches `TransvoxelOld` SHA256, `unity_package.py check . --require-package` exits `0`, and `repository_workflow.py check-branch` exits `0`.
