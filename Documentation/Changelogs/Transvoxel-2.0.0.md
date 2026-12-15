### What's new

1. Breaking: made URP (`com.unity.render-pipelines.universal`) a package dependency and unified the bundled `Transvoxel/Lit Dithered` shader into a single URP SubShader, removing the duplicated Built-in surface shader and non-SRP dither branch. The mesher stays pipeline-agnostic and falls back to the active pipeline's default lit material with a one-time warning when URP is absent.
2. Breaking: moved the demo out of `Runtime/Demo` into the importable `Interactive Demo` Package Manager sample (`Samples~/InteractiveDemo`) with camera, sun, terrain, a four-material palette with albedo and height maps, Input System controls, UI Toolkit overlay, and sample mouse-only UI tests. Scripts referencing `TransvoxelDemo` or `FlyCamera` should use `TransvoxelDemoController` and `TransvoxelFlyCamera`.
3. Breaking: removed the `colorizeLod` argument from `TerrainChunk.Apply` and replaced `TerrainChunk.SetLodTintVisible` with `SetMaterial`.
4. Added optional triplanar projection on `TransvoxelMaterialPalette` (off by default) with world-space whiteout normal blending to eliminate texture smearing on cliffs, overhangs, and cave walls.
5. Added optional parallax occlusion mapping on `TransvoxelMaterialPalette` (off by default) with per-layer height scale, view-angle-adaptive step counts, distance fade, `TransvoxelPaletteProjected` Shader Graph entry point, `_TransvoxelTriplanarEnabled` / `_TransvoxelParallaxEnabled` shader globals, and `HasHeightMaps` / `ParallaxActive` properties.
6. Added PlayMode render tests in `Tests/Runtime/` verifying pixel output for LOD colorization with palettes, fading disabled vs enabled parity, triplanar vertical-streaking removal, and parallax surface depth, plus EditMode tests covering shader compilation, marker properties, fade vertex channels, palette texture-array format fallback, and face-sheet reuse.
7. Reduced published tarball size from 72 MB to 0.8 MB by excluding `Sources/` and `.github/` artwork, migrated the material palette inspector to UI Toolkit, added full installation instructions (Git URL, release tarball, and local clone), and documented height-map dual usage for material blending and parallax ray marching.

### Bugfixes

1. Fixed LOD colorization having no visible effect when a material palette was assigned by routing the tint through `_TransvoxelLodTint` on per-LOD shared materials instead of a `MaterialPropertyBlock`, preserving SRP Batcher and GPU Resident Drawer compatibility.
2. Fixed `chunkFadeInSeconds = 0` rendering holes across terrain by always writing the UV2 fade vertex channel so chunks render solid when fading is disabled.
3. Fixed a `NullReferenceException` on enable when palette textures used formats unsupported by direct `Texture2DArray` copies (such as uncompressed RGB24 PNGs) by checking format support and falling back to the resize path.
4. Fixed Inspector toggles of `colorizeLods` and `chunkFadeInSeconds` tearing down and re-meshing the entire world during Play mode; both now refresh in place.
5. Fixed disabling one terrain stripping global voxel material keywords from other active terrains by refcounting global palette bindings and warning when multiple terrains assign different palettes.
6. Fixed transition-face sample sheets re-sampling on every rebuild instead of publishing results back into the sample cache.
7. Fixed sphere brush terraforming storing redundant sparse edits for already-clamped air/solid voxels and zero-influence rim voxels.
8. Fixed the Interactive Demo UI Toolkit panel intercepting WASD/Space navigation events while flying the camera by swallowing root navigation events and marking panel controls non-focusable.
9. Fixed misleading comments on `TerrainOctree` scratch-state threading and `BuildQueue` LOD priority bias.
