### About Transvoxel

Seamless level-of-detail voxel terrain for Unity URP on an octree, built for large editable landscapes with real-time terraforming, blended materials, and CPU, GPU, or hybrid meshing.

![Transvoxel landscape](Documentation/Assets/transvoxel-cover.png)

![Transvoxel LOD transitions and terraforming](Documentation/Assets/transvoxel-collage.gif)

An octree decides which chunks exist around the viewer, and Eric Lengyel's Transvoxel transition cells stitch every seam between neighbouring levels of detail so the surface stays watertight at any distance. Chunks mesh on CPU worker threads, on the GPU with compute shaders, or on both at once, and every LOD swap or terraform stroke dithers in without popping.

Players dig and build into a sparse edit layer over the procedural landscape, painting voxels with up to 64 blended materials that render as one material with full SRP batching. Density, meshing, octree, and orchestration sit behind small interfaces so each layer can be read or replaced independently.

### Features

1. Seamless, crack-free LOD transitions.
2. Real-time digging and building.
3. Octree streaming for huge landscapes.
4. CPU, GPU compute, or hybrid meshing.
5. Flat frame rate at any flight speed.
6. Pop-free dithered cross-fades.
7. Up to 64 blended voxel materials.
8. Triplanar and parallax occlusion.
9. Every setting applies live in Play mode.
10. Smooth or flat low-poly shading.
11. Swappable density, meshing, and octree.
12. Live CPU, GPU, RAM, and VRAM stats.

Detailed about features - see [FEATURES.md](Documentation/FEATURES.md). How the package is tested - see [TESTING.md](Documentation/TESTING.md). Detailed about continuous integration - see [CI.md](Documentation/CI.md).

### Performance

Every per-frame cost is bounded. Sampling, meshing, octree selection, and collider baking run on worker threads or the GPU. The main thread only diffs the chunk set and uploads finished meshes within a time budget (3 ms by default), so flying, sprinting, or teleporting never freezes a frame and unbuilt terrain fills in nearest-first.

Distance costs little. Coarse levels of detail sample only their own lattice points, chunk objects and meshes are pooled rather than reallocated, and fades animate in the shader from baked vertex data at zero CPU cost. `Window > Transvoxel > Terrain Stats` shows the terrain's live CPU, GPU, RAM, and VRAM footprint on your hardware.

Detailed about performance - see [PERFORMANCE.md](Documentation/PERFORMANCE.md).

### Requirements

1. Unity 6.3 LTS (`6000.3`) or newer.
2. URP, installed automatically as a dependency.
3. Compute shaders for GPU and Hybrid meshing.
4. Input System, for the demo sample only.

### Limitations

1. Fades and voxel materials are URP-only.
2. Levels of detail follow a single viewer.
3. One terrain per scene, as palettes are global.
4. Custom density sources mesh on the CPU only.
5. Saving edits is left to your code.
6. Parallax does not alter silhouettes or shadows.

### How to install

1. Git URL. In Unity, open `Window > Package Manager > + > Install package from git URL` and enter `https://github.com/reromanlee/Transvoxel.git?path=/UnityPackage` to track `main`. Releases up to `2.0.0` keep the package at the repository root, so pin `2.0.0` without `?path=`: `https://github.com/reromanlee/Transvoxel.git#2.0.0`.
2. Manifest. Add the package URL to `Packages/manifest.json`:

   ```json
   {
     "dependencies": {
       "com.reromanlee.transvoxel": "https://github.com/reromanlee/Transvoxel.git?path=/UnityPackage"
     }
   }
   ```

3. Tarball. Download `com.reromanlee.transvoxel-2.0.0.tgz` from the [latest release](https://github.com/reromanlee/Transvoxel/releases/latest), place it in `Packages/`, and choose `+ > Install package from tarball` in Package Manager.

Import the `Interactive Demo` sample from the package's `Samples` tab in Package Manager.

Detailed about installation - see [INSTALLATION.md](Documentation/INSTALLATION.md).

### How to use

Choose `Add Component > Transvoxel > Transvoxel Terrain` on any GameObject. Levels of detail center on the main camera or on an assigned `Viewer` transform, running on defaults until you assign a `Terrain Settings` asset from `Assets > Create > Transvoxel`. Every setting applies live in Play mode and keeps player edits:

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
```

Build with materials by creating a `Material Palette` from `Assets > Create > Transvoxel`, adding layers with albedo, normal, occlusion, and height maps, and assigning it to settings. Each layer index is its material id, stamped onto solid voxels by build strokes:

```csharp
terrain.Terraform(hit, radiusMeters: 5f, strength: 0.9f, build: true, materialId: 2);
```

Custom materials need shader opt-in for fades and palettes. Leave the settings material empty to use the bundled `Transvoxel/Lit Dithered` shader, which supports all features. Custom URP shaders and Shader Graphs opt in through two reusable HLSL modules, and without them still render with instant chunk switches.

Detailed about usage - see [USAGE.md](Documentation/USAGE.md). Custom shaders - see [SHADERS.md](Documentation/SHADERS.md).

### License

Made by Roman Likhadievski (reromanlee.com).

Licensed under MIT - see [LICENSE.md](LICENSE.md). Transvoxel data tables (c) 2009 Eric Lengyel, from [transvoxel.org](https://transvoxel.org/).
