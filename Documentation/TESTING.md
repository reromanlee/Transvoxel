### Testing

The package ships EditMode and PlayMode tests alongside its code to catch silent geometric, shading, and resource-estimation regressions.

### What is covered

EditMode tests live in `UnityPackage/Tests/Editor/`. Their primary invariant is watertightness: for a closed density field, the union of generated chunk meshes must form a closed, consistently wound 2-manifold where every directed edge appears once alongside its reverse. This catches wrong lookup tables, broken vertex reuse, mismatched cross-chunk interpolation, invalid transition-cell layout, bad winding, and incorrect secondary-position shifts.

1. Seams: watertightness of single chunks, same-LOD borders, every LOD transition face, and chunks after transition-mask updates.
2. Voxel materials: watertightness of meshes split along material boundaries, blend attribute encoding, and identical material id resolution across chunk borders, LOD seams, and both meshers.
3. Shaders: bundled shader compilation, LOD-tint and opt-in marker properties, and guaranteed UV2 fade vertex channels on generated chunk meshes.
4. Robustness: palette texture-array baking fallback for formats unsupported by direct `Texture2DArray` copies, and cached transition-face sample reuse.
5. Resource stats: exact validation of RAM and VRAM estimators against known structure sizes.

PlayMode tests live in `UnityPackage/Tests/Runtime/` and assert directly on rendered pixels to catch visual regressions invisible to unit logic:

1. LOD colorization alters rendered output when a material palette is assigned.
2. `chunkFadeInSeconds = 0` renders the same solid surface as fading enabled.
3. Triplanar projection eliminates vertical streaking on vertical faces.
4. Parallax occlusion produces measurable surface depth variation.

Each PlayMode render test was verified to fail against the defect it guards and skips cleanly via `Assert.Ignore` when running headless without a graphics device.

The Interactive Demo sample also ships mouse-only UI panel input tests in `UnityPackage/Samples~/InteractiveDemo/Tests/` that execute once the sample is imported.

### Running the tests locally

Add `com.reromanlee.transvoxel` to `testables` in your project's `Packages/manifest.json`:

```json
{
  "testables": [
    "com.reromanlee.transvoxel"
  ]
}
```

Open `Window > General > Test Runner` and run the EditMode and PlayMode suites. Both test assemblies compile only when listed under `testables` (`UNITY_INCLUDE_TESTS`), so consumer projects pay zero compile overhead when opting out. The required `com.unity.test-framework` package is already resolved through URP dependencies.

Detailed about continuous integration - see [CI.md](CI.md).
