### Performance

How Transvoxel keeps per-frame cost bounded, how to measure it on your hardware, and which settings trade detail for speed.

### Per-frame budget

Every per-frame cost is bounded so the frame rate stays flat at any movement speed. Flying, sprinting, or teleporting leaves unbuilt terrain filling in nearest-first rather than stalling a frame.

1. Distance-prioritized builds: scheduled chunks sit in a priority queue keyed by distance to the viewer, and CPU workers or the GPU always pull the nearest chunk. Re-sorting on movement builds ground under the player first and horizon chunks last; terraform rebuilds jump the queue.
2. Async octree selection: walking thousands of octree nodes runs on a worker task; only the lightweight diff against live chunks touches the main thread.
3. Time-budgeted uploads: finished meshes upload within `meshApplyBudgetMs` per frame (3 ms default) plus a hard count cap, spreading burst completions across frames.
4. Pooled chunk views: chunk GameObjects and meshes recycle rather than reallocating, avoiding instantiation and GC spikes during high chunk churn.
5. Lattice-strided coarse LODs: coarse chunks sample only their own lattice points and never read finer intermediate density samples.
6. Hole-free swaps: old chunks stay visible until replacements finish and the selection settles. Transition-mask updates wait on neighbour readiness bounded by `lodSwapLinger` to prevent seam flashes, and chunks touched by one terraform stroke swap in the same frame.
7. Bounded retirement: obsolete chunks retire under a per-frame cap so far teleports never stall cleanup.
8. Zero-CPU fades: fade parameters bake into mesh UV1 data and animate in the shader from global time without per-renderer properties, property blocks, or per-chunk materials.
9. Off-thread colliders: collider meshes bake on worker threads via `Physics.BakeMesh` and attach once ready.

### Measuring

The terrain measures only its own package footprint, excluding rendering, materials, textures, and PhysX cooking:

```csharp
TransvoxelResourceStats stats = terrain.CollectStats();

Debug.Log($"CPU main {stats.MainThreadMsPerFrame:0.00} ms/frame, workers {stats.WorkerCpuMsPerSecond:0.0} ms/s, "
        + $"GPU {stats.GpuComputeMsPerSecond:0.0} ms/s, RAM {stats.RamTotalBytes >> 20} MB, VRAM {stats.GpuTotalBytes >> 20} MB");
```

1. CPU time: smoothed and peak main-thread `Update` cost, plus worker milliseconds per second across background threads (sampling, meshing, welding, blend encoding, octree selection, collider bakes), builds per second, and mean build time.
2. GPU time: compute-kernel milliseconds per second estimated via lightweight readbacks around job dispatches (quantized per sample to frame boundaries, converging over multiple jobs; zero on `CpuThreads`).
3. RAM: exact byte sum of package-owned structures (cached density grids, edit and material bricks, pooled and in-flight meshing buffers, and CPU copies of chunk meshes).
4. GPU memory: chunk vertex and index buffers plus compute buffers (per-job volumes, resident brick pool, and lookup tables).

`Window > Transvoxel > Terrain Stats` shows live metrics in Editor Play mode and binds to the active scene terrain automatically. The Interactive Demo overlay displays a compact CPU, GPU, RAM, and VRAM readout in standalone builds.

### Tuning

| Setting | Lower | Higher |
| --- | --- | --- |
| `viewDistance` | Fewer chunks, less memory | More landscape visible |
| `lodSplitFactor` | Coarser detail sooner, fewer chunks | More detail further away |
| `maxLodLevels` | Finer far terrain, more chunks | Coarser far terrain, fewer chunks |
| `meshApplyBudgetMs` | Smoother frames, slower fill-in | Faster fill-in, longer burst frames |
| `gpuJobsInFlight` | Less VRAM in flight | Higher GPU throughput |
| `maxConcurrentBuilds` | More CPU left for the game | Faster CPU builds (`0` uses processor count - 2) |
| `colliderMaxLod` | Fewer collider bakes (`-1` disables) | Colliders further out |
| `densityCacheChunks` | Less RAM | Faster re-meshing after edits and LOD changes |

On the GPU side, palettes without normal, occlusion, or height maps select the cheaper albedo-only shader variant. Triplanar adds roughly 3x texture fetches, and parallax occlusion ray-marches only within `Parallax Distance` so distant chunks pay zero extra cost.
