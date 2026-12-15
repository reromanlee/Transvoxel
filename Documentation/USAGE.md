### Usage

Complete setup, live tuning, terraforming, voxel materials, custom density sources, and debugging workflows beyond the README quick start. The importable `Interactive Demo` sample demonstrates every setting on a live overlay.

### Interactive Demo

1. Open `Window > Package Manager > Transvoxel > Samples` and import `Interactive Demo`.
2. Open `TransvoxelDemo.unity` from the imported folder and press Play.

The scene includes a camera, directional light, terrain, a four-material palette with albedo and height maps, and a live UI Toolkit settings overlay:

1. Fly by holding the right mouse button to look and moving with `WASD` and `Q / E`, or gamepad sticks (`Shift` increases flight speed).
2. Dig with the left mouse button, build with `Shift + left mouse button`, and pick materials with `1-4` or gamepad shoulder buttons.
3. Adjust any setting live from the overlay: brush, materials and blend, view distance, LOD levels and split factor, voxel size, shading, LOD tint, fades, triplanar, parallax, meshing backend, and collider LOD.

The sample requires the `Input System` package (`com.unity.inputsystem`) with `Project Settings > Player > Active Input Handling` set to `Input System Package` or `Both`. The core package has no Input System dependency.

Importing copies sample assets into `Assets/Samples/Transvoxel/<version>/`, and future package updates do not overwrite that copy automatically. After upgrading the package, close the demo scene and click `Import` again to pull updated sample files (confirming before overwriting any local edits).

### Adding a terrain

1. Choose `Add Component > Transvoxel > Transvoxel Terrain` on any GameObject.
2. Assign a `Viewer` transform for LOD centering, or leave empty to track `Camera.main`.
3. Assign a `Settings` asset from `Assets > Create > Transvoxel > Terrain Settings`, or leave empty to use defaults.

Leave the settings `Material` empty to use the bundled `Transvoxel/Lit Dithered` shader with full fading, voxel material, triplanar, and parallax support. Custom materials render normally and gain those features when their shaders opt in; see [SHADERS.md](SHADERS.md).

### Settings

Every field on `TransvoxelSettings` applies live during Play mode: Inspector edits rebuild only affected regions on the next frame while keeping player edits, and shading-only parameters (blend sharpness, fade curves, LOD tint) refresh in place without rebuilding meshes. Call `settings.NotifyChanged()` after modifying fields from code.

| Setting | What it does |
| --- | --- |
| `voxelSize` | World size of one LOD0 voxel in meters (`1` gives bit-exact chunk borders). |
| `chunkCells` | Cells per chunk axis (`16` matches Lengyel's paper). |
| `maxLodLevels` | LOD levels above LOD0 (`4` means LOD0 through LOD4, each doubling size at half resolution). |
| `viewDistance` | Maximum chunk generation distance from the viewer, in meters. |
| `lodSplitFactor` | Splits a chunk while viewer distance is below this factor times chunk size. |
| `isoLevel` | Density threshold representing the terrain surface. |
| `smoothShading` | Shared-vertex smooth normals or flat low-poly triangles. |
| `material` | Terrain material; empty selects the bundled `Transvoxel/Lit Dithered` shader. |
| `uvScale` | Texture repeats per meter in world-space UVs. |
| `colorizeLods` | Tints chunks by LOD level to visualize octree rings. |
| `chunkFadeInSeconds` | Duration of dither cross-fades (`0` switches chunks immediately). |
| `edgeFadeFraction` | Fraction of `viewDistance` over which far terrain dissolves. |
| `edgeFadeCurve` | Lookup curve reshaping far-edge dissolve; see [FEATURES.md](FEATURES.md#dithered-fading). |
| `materialPalette` | Voxel material palette asset; empty renders a single material. |
| `materialBlendSharpness` | Boundary transition sharpness between voxel materials (`1` broad blend, `16` near-hard cut). |
| `noise` | Procedural terrain parameters: seed, ground level, height amplitude, frequency, octaves, lacunarity, persistence, surface blend, and cave carving. |
| `meshingBackend` | `CpuThreads`, `GpuCompute`, or `Hybrid`; see [FEATURES.md](FEATURES.md#meshing-backends). |
| `gpuComputeOverride` | Optional replacement compute shader. |
| `gpuJobsInFlight` | Concurrent GPU chunk builds trading throughput against VRAM. |
| `meshApplyBudgetMs` | Per-frame main-thread time budget for mesh uploads. |
| `meshApplyBudgetPerFrame` | Hard per-frame cap on mesh uploads alongside the time budget. |
| `maxConcurrentBuilds` | Parallel CPU worker builds (`0` uses processor count - 2). |
| `colliderMaxLod` | Maximum LOD receiving off-thread `MeshCollider` bakes (`-1` disables colliders). |
| `viewerMoveThreshold` | Viewer movement fraction of a LOD0 chunk required to recompute octree selection. |
| `lodSwapLinger` | Maximum seconds a replaced chunk lingers after its replacement is ready (`0` minimizes latency and overdraw). |
| `densityCacheChunks` | Cached density grids kept in RAM for fast re-meshing after edits and LOD changes. |

### Terraforming

```csharp
using reromanlee.Transvoxel;

[SerializeField] private TransvoxelTerrain terrain;

void Dig(Ray ray)
{
    if (terrain.RaycastDensity(ray, 400f, out Vector3 hit))
    {
        terrain.Terraform(hit, radiusMeters: 5f, strength: 0.9f, build: false);
    }
}

void Build(Vector3 point, byte materialId)
{
    terrain.Terraform(point, radiusMeters: 5f, strength: 0.9f, build: true, materialId);
}
```

1. `RaycastDensity`: marches a ray directly through the density field and returns the first surface hit with no colliders required.
2. `Terraform`: applies a soft spherical brush to the sparse player-edit layer, re-meshing affected chunks at top priority and swapping the entire affected set in one frame.
3. Build strokes stamp `materialId` onto every solid voxel touched; digging preserves existing material ids.

### Voxel materials

1. Create a palette via `Assets > Create > Transvoxel > Material Palette`.
2. Add layers with albedo texture and tint, smoothness, optional normal/occlusion/height maps with strengths, and UV scale. Double-click the asset or open `Window > Transvoxel > Material Palette` for the reorderable layer editor and rotatable preview sphere.
3. Assign the palette to `TransvoxelSettings.materialPalette`.

Layer index defines the material id (layer 0 fills the world by default). `Height Blend`, `Triplanar`, and `Parallax Occlusion` controls live on the palette asset and apply live; see [FEATURES.md](FEATURES.md#voxel-materials).

Paint material ids directly from code and invalidate the modified voxel region:

```csharp
using reromanlee.Transvoxel.Density;

terrain.Materials.WriteBatch(set =>
{
    for (int x = min.x; x < max.x; x++)
    {
        for (int y = min.y; y < max.y; y++)
        {
            for (int z = min.z; z < max.z; z++)
            {
                set(x, y, z, 3);
            }
        }
    }
});

terrain.InvalidateRegion(new BoundsInt(min, max - min));
```

Coordinates are LOD0 voxel indices (world position divided by `voxelSize` in terrain local space).

### Custom density

Implement thread-safe `IDensitySource`, returning `0..1` per integer voxel coordinate (values above `isoLevel` are solid ground):

```csharp
using reromanlee.Transvoxel.Density;

sealed class FloatingIsland : IDensitySource
{
    public float SampleVoxel(int x, int y, int z)
    {
        float distance = new Vector3(x, y * 2f, z).magnitude;
        return Mathf.Clamp01(0.5f + (120f - distance) * 0.05f);
    }
}
```

Assign `DensityOverride` before the terrain enables (for example with the component disabled in the scene):

```csharp
void Awake()
{
    terrain.DensityOverride = new LayeredDensitySource(new FloatingIsland(), new VoxelEditLayer());
    terrain.enabled = true;
}
```

Wrap custom sources in `LayeredDensitySource` to retain terraforming support (a bare `IDensitySource` renders but cannot store player edits). Custom density sources always mesh on `CpuThreads` because arbitrary C# cannot run in compute shaders; `GpuCompute` and `Hybrid` fall back automatically with a warning.

### Saving edits

Both sparse brick layers expose their data directly: `terrain.Layers.Edits` holds density edits and `terrain.Materials` holds painted material ids. Enumerate modified bricks with `CollectAllBricks`, restore voxels via `WriteBatch`, and trigger rebuilds with `terrain.InvalidateRegion`.

### Debugging

1. `colorizeLods` tints each chunk by LOD level to inspect octree rings.
2. `Window > Transvoxel > Terrain Stats` reports live CPU, GPU, RAM, and VRAM usage; see [PERFORMANCE.md](PERFORMANCE.md#measuring).
3. `ActiveBackend`, `LiveChunkCount`, `PendingBuildCount`, and `TotalVertices` expose runtime terrain metrics from code.
