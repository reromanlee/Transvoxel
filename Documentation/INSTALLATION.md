### Installation

Every way to add Transvoxel to a Unity project and how each option handles updates. The package lives in `UnityPackage/`.

### Git URL

Open `Window > Package Manager > + > Install package from git URL` and enter:

```text
https://github.com/reromanlee/Transvoxel.git?path=/UnityPackage
```

Or add it directly to `Packages/manifest.json`:

```json
{
  "dependencies": {
    "com.reromanlee.transvoxel": "https://github.com/reromanlee/Transvoxel.git?path=/UnityPackage"
  }
}
```

1. Required `?path=` suffix: without `?path=/UnityPackage`, Package Manager finds no `package.json` at the repository root and rejects the URL.
2. Tracking vs pinning: the bare URL tracks `main`. For production projects, pin a release tag from the [releases page](https://github.com/reromanlee/Transvoxel/releases) with no `v` prefix and `#tag` placed last: `https://github.com/reromanlee/Transvoxel.git?path=/UnityPackage#<version>`.
3. Legacy releases (`<= 2.0.0`): releases up to `2.0.0` kept the package at the repository root, so pin them without `?path=`: `https://github.com/reromanlee/Transvoxel.git#2.0.0`.
4. Git requirement: Unity requires Git `2.14.0` or newer on `PATH`.
5. Manual updates: unpinned URLs show an `Update` button in Package Manager; pinned tags stay frozen until changed.
6. Read-only installs: Git installs are read-only; use a local clone to modify package files.

### Release tarball

Each [release](https://github.com/reromanlee/Transvoxel/releases) attaches `com.reromanlee.transvoxel-<version>.tgz` (about 0.8 MB). Tarballs require no Git installation and keep versions frozen.

1. Download the `.tgz` file from the release.
2. Place it inside your project (for example in `Packages/` next to `manifest.json`) so the relative path stays valid for all collaborators.
3. Open `Window > Package Manager > + > Install package from tarball` and select the archive.

Unity records a relative `file:` dependency inside `Packages/manifest.json`:

```json
{
  "dependencies": {
    "com.reromanlee.transvoxel": "file:com.reromanlee.transvoxel-2.0.0.tgz"
  }
}
```

Keep the `.tgz` file at that location. Unity reads it whenever packages resolve, so moving or deleting it breaks resolution, and absolute paths outside the project work only on one machine.

### Local clone

When developing or contributing to the package, point a `file:` path at the clone's `UnityPackage/` folder so edits apply live with no reinstall:

```json
{
  "dependencies": {
    "com.reromanlee.transvoxel": "file:../../Transvoxel/UnityPackage"
  }
}
```

The path is relative to the project's `Packages/` folder and must target `UnityPackage/` where `package.json` resides, not the repository root. Unity writes `.meta` files directly into the clone.

### After installing

1. Demo sample: import `Interactive Demo` from `Window > Package Manager > Transvoxel > Samples`; see [USAGE.md](USAGE.md#interactive-demo).
2. Opt-in tests: add `com.reromanlee.transvoxel` to `testables` to run EditMode and PlayMode suites; see [TESTING.md](TESTING.md).
