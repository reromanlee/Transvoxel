### Features

A detailed look at what Transvoxel does and how it works. For setup and code, see [USAGE.md](USAGE.md); for your own shaders, see [SHADERS.md](SHADERS.md).

### Architecture

The pipeline is four independent layers. Each layer knows the layer below it only through a small interface, so any layer can be replaced on its own. Folders are relative to the package root, `UnityPackage/`.

| Layer | Folder | Responsibility | Key types |
| --- | --- | --- | --- |
| Density: where is there ground? | `Runtime/Density/` | Answers `SampleVoxel(x, y, z) -> 0..1`. Player edits stack over the procedural landscape, and a parallel sparse layer answers `SampleMaterial(x, y, z) -> palette id`. | `IDensitySource`, `LayeredDensitySource`, `VoxelMaterialLayer` |
| Meshing (CPU): how is a chunk triangulated? | `Runtime/Meshing/` | Turns a sampled chunk into vertices, normals, and UVs with the Transvoxel tables, using regular and transition cells. | `TransvoxelMesher`, `TransvoxelTransitionMesher` |
| Meshing (GPU): the same, in compute shaders | `Runtime/Gpu/`, `Runtime/Resources/TransvoxelCompute.compute` | Density and full triangulation run in three compute kernels, streaming triangles back through async readback. | `GpuChunkBuilder`, `TransvoxelGpuTables` |
| Octree: what should exist right now? | `Runtime/Octree/` | Pure function of the viewer position returning the active chunk set and which faces need transition cells. | `TerrainOctree`, `ChunkDrawCommand` |
| Orchestrator: wires it together | `Runtime/TransvoxelTerrain.cs` | Diffs the octree selection against the live scene, feeds a distance-prioritized build queue, and uploads finished meshes under a per-frame time budget. | `TransvoxelTerrain` |

The lookup tables, translated to C# from Lengyel's original C++, live in `Runtime/TransvoxelDataTables.cs`.

### Seamless levels of detail

Adjacent chunks may differ by one level of detail, and the octree enforces this 2:1 balance. Where a coarse chunk meets finer neighbours, a naive mesh leaves cracks. The Transvoxel fix is owned entirely by the coarser chunk:

1. Full-resolution transition face: sits exactly on the boundary and reproduces the finer neighbour's triangulation bit for bit.
2. Half-resolution face vertices: pushed inward (the paper's secondary position shift) to land exactly on the coarse chunk's own shrunk boundary.

Together the three surfaces (fine mesh, transition sheet, coarse mesh) close every seam without sharing any data between neighbours. A headless watertightness test proves it: every LOD boundary produces zero unmatched edges.

Density is sampled on an integer voxel lattice rather than at free world positions, so every chunk, transition cell, and terraform stroke reads bit-identical values at shared positions. Coarser levels sample only every `2^lod`-th lattice point and never read anything in between.

### Meshing backends

Every backend produces the same landscape: the GPU noise uses the same permutation table as the CPU's `FractalNoise`, so the same seed gives the same terrain. All backends share the octree, the build queue, colliders, and terraforming, and you can switch between them live without losing edits.

1. `CpuThreads`: chunks are sampled and meshed on a pool of worker tasks, one per core. Runs everywhere.
2. `GpuCompute`: three kernels in `TransvoxelCompute.compute` do the work (`CSVolume` builds the chunk density grid with procedural noise overridden by player edits, `CSRegular` runs one thread per cell over Lengyel's tables, and `CSTransition` stitches LOD seams with one thread per face cell). Triangles return through `AsyncGPUReadback` in two stages (count, then exactly that many triangles), so the CPU never waits on the GPU.
3. `Hybrid`: CPU workers and the GPU pipeline pull from the same nearest-first queue, and whichever is free builds the next chunk. This gives the highest throughput for teleports and large view distances.

GPU chunks render identically to CPU chunks. GPU cells cannot share the paper's serial vertex reuse, so they emit unindexed triangles, which a light worker task welds back into an indexed mesh. Coincident vertices are bit-identical, so welding is an exact hash with no epsilon and yields roughly 3x fewer vertices than the raw output.

Player edits never round-trip. Edits live in `16^3` voxel bricks kept in one resident GPU buffer pool: uploaded once, then only the bricks a terraform stroke touched are re-uploaded, and each chunk build sends only the pool slots it overlaps. Editing half the map costs GPU builds nothing extra, while the saveable copy stays on the CPU in `VoxelEditLayer`.

`GpuCompute` and `Hybrid` fall back to `CpuThreads` with a console warning when the platform lacks compute shaders or async readback, or when a custom `DensityOverride` is active, since arbitrary C# cannot run on the GPU.

### Dithered fading

Nothing about the landscape pops. Every visual change runs through one screen-space Bayer dither clip, the same technique as Unity's LOD Group cross-fading:

1. Fade-in: a freshly built chunk dithers from invisible to solid over `chunkFadeInSeconds`.
2. Fade-out: a retired chunk (a LOD swap or out of range) dithers away over the same duration, and only after its replacements have fully faded in underneath it.
3. Mesh-swap cross-fade: when a live chunk re-meshes after terraforming or a transition-mask change, its old surface moves onto a short-lived ghost that dithers out with the complementary pattern while the new mesh dithers in. Every pixel is drawn by exactly one of the two, preventing holes and double brightness. Rapid re-edits keep at most one ghost per chunk.
4. Draw-distance dissolve: terrain fades out toward `viewDistance` per pixel over the last `edgeFadeFraction` of it, so even a kilometer-wide coarse chunk dissolves smoothly like fog. Chunks leaving range are fully transparent before removal, and new frontier chunks spawn inside the faded band.

`edgeFadeCurve` reshapes the dissolve. The terrain bakes the curve into a small lookup texture, and the shader remaps dither opacity through it per pixel: X is the raw fade (0 at draw distance, 1 at the viewer) and Y is the kept opacity. Lift the middle of the curve to keep near and mid LODs solid while the far edge still dissolves. The default straight line is a linear ramp.

Fades are batching-proof. Each chunk mesh carries its fade start time and duration in the UV1 vertex channel, and the shader animates them from global time. There are no per-renderer properties, no property blocks, and no per-chunk materials, so fading survives the SRP Batcher and URP's GPU Resident Drawer at zero CPU cost per frame.

Fading needs shader support, which the bundled `Transvoxel/Lit Dithered` shader provides. Custom materials without it still render, but switch chunks instantly; see [SHADERS.md](SHADERS.md) to add it.

### Voxel materials

Every voxel can be made of a different material. A `Material Palette` asset holds up to 64 layers, each with an albedo texture and tint, smoothness, normal, ambient-occlusion, and height maps with independent strengths, and a UV scale.

1. Layer index is the material id: layer 0 fills the world by default. Build strokes stamp the selected id onto every solid voxel they touch, so a placed blob reads as one substance; digging never changes ids.
2. Sparse storage: ids live in `16^3` byte bricks (`VoxelMaterialLayer`, 4 KB per painted brick) next to the 16 KB density bricks a stroke creates anyway. An unpainted world costs 0 bytes, and the GPU backend folds both into its resident brick pool, packing four ids per `uint`.
3. One material for any palette size: each map kind (albedo, normal, occlusion, height) is baked into a single `Texture2DArray` sampled per pixel. Layers sharing size, format, and mip count copy on the GPU; mixed inputs resize and store uncompressed. The landscape renders with one material and full SRP batching regardless of palette size.
4. Per-pixel material transitions: each vertex takes the id of the solid voxel it hugs, and each triangle carries up to three ids plus one-hot corner weights in vertex color (`MaterialBlendEncoder`, 4 bytes per vertex; vertices split only along material boundaries). The shader sharpens interpolated weights with `pow(w, materialBlendSharpness)`: 1 blends across the full boundary cell, 16 is a near-hard cut, and changes apply live with no rebuild.
5. Seamless borders: material ids resolve identically across chunk borders, LOD seams, and both meshers, verified by the watertightness and seam-consistency tests.
6. Pay-for-what-you-use detail maps: a palette without normal, occlusion, or height maps renders on the cheaper albedo-only shader variant. Normal maps need no mesh tangents because the shader rebuilds the tangent frame per pixel from screen-space derivatives. Occlusion attenuates ambient and indirect light only.
7. Height-steered blending: the higher material (rock, cobbles) cuts through the lower one (sand) at boundaries; the palette's `Height Blend` scales this from a plain crossfade to a hard cut. The same height maps feed parallax occlusion.

Everything composes cleanly. Painting re-meshes through the same path as terraforming, so material changes cross-fade like any edit, and CPU, GPU, and Hybrid backends produce identical ids. Editing palette textures, tints, or sharpness re-binds live without rebuilding chunks; assigning a different palette asset re-meshes the world once.

One palette per scene applies because palette bindings are global shader state so batched render paths stay intact. Two terrains share whichever palette bound last, and the terrain warns once if it detects two terrains with different palettes.

### Triplanar projection

Terrain UVs use a world-space XZ planar map. That suits rolling ground but smears vertically on cliffs, overhangs, and cave walls.

Enable `Triplanar` on the palette to sample every layer on all three world planes and blend by surface normal for undistorted mapping at every orientation. Normals use a world-space whiteout blend suited to tangent-free meshes. `Triplanar Sharpness` narrows the blend band from broad at 1 toward a hard diagonal switch.

Triplanar costs roughly 3x the texture fetches. UVs stay a pure function of world position without normal-sign mirroring, keeping them continuous across chunk borders and LOD seams.

### Parallax occlusion

Height maps steer material boundaries, and `Parallax Occlusion` marches the view ray through the blended heightfield per pixel so brick, cobbles, and rock strata show volume with self-occlusion without tessellating geometry.

1. `Height Scale` (per layer): apparent depth in UV units so rock can be deeper than sand. Keep it well below one feature width in the texture to prevent stepping over gaps and smearing.
2. `Parallax Min / Max Steps`: ray-march length chosen by viewing angle (fewer steps head-on, more at grazing angles).
3. `Parallax Distance`: fades the effect out by range so distant and coarse-LOD chunks pay zero cost.

Parallax activates only when at least one layer has a height map, marching only the dominant triplanar plane. Use it with triplanar enabled so cliff UVs are not stretched before displacement. Both triplanar and parallax default to off and are keyword-gated so unused palettes pay zero extra cost.

### Reference

Lengyel, Eric. "Voxel-Based Terrain for Real-Time Virtual Simulations." PhD diss., University of California at Davis, 2010. Data tables (c) 2009 Eric Lengyel, from [transvoxel.org](https://transvoxel.org/). The paper and original C++ tables are in [Sources/](Sources/).
