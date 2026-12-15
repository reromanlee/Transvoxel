### What's new

1. Breaking: moved the Unity package into `UnityPackage/` so the repository root holds only standard root manifests, dotfiles, and `Documentation/`. Git URL installs now require `?path=/UnityPackage` (`https://github.com/reromanlee/Transvoxel.git?path=/UnityPackage` with `#tag` after the path), and local `file:` paths must point to `UnityPackage/`. Pins to `#2.0.0` and earlier remain valid and tarball installs are unaffected.
2. Reordered root packaging and hardened repository guardrails: moved reference papers and original C++ tables from `Sources/` into `Documentation/Sources/` preserving Git LFS tracking, migrated README artwork from `.github/` into `Documentation/Assets/` (`1280x720` cover and `1280x632` animated collage strip), added a `1280x640` `.github/social-preview.png` card, added `UnityPackage/.npmignore`, populated lowercase `package.json` keywords, removed the redundant `UNITY_EDITOR` define constraint from the Editor assembly, persisted `.editorconfig`, `.gitattributes`, and `.gitignore`, and normalized LF line endings across tracked text files.
3. Restructured documentation and changelogs: condensed `README.md` into a concise overview backed by detail pages in `Documentation/` (`FEATURES.md`, `PERFORMANCE.md`, `USAGE.md`, `SHADERS.md`, `INSTALLATION.md`, `TESTING.md`) and modular per-version changelogs in `Documentation/Changelogs/`.
4. Moved EditMode tests into a dedicated `Tests/Editor/` assembly gated by `UNITY_INCLUDE_TESTS` so consumer projects no longer compile test code or NUnit references unless the package is listed in `testables`.

### Bugfixes

1. Updated `package.json` minimum Unity version from `6000.0` to `6000.3` LTS so the Package Manager rejects older editors upfront, matching the runtime and palette window usage of `EntityId` and `GetEntityId()`.
