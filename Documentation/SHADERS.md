### Shaders

The bundled `Transvoxel/Lit Dithered` shader supports fading, voxel materials, triplanar projection, and parallax occlusion. Use this guide to add the same capabilities to custom URP shaders and Shader Graphs through two reusable HLSL modules in `UnityPackage/Runtime/Resources/`:

1. `TransvoxelDither.hlsl` for dithered fading.
2. `TransvoxelPalette.hlsl` for voxel materials, triplanar projection, and parallax occlusion.

Both modules are URP-only.

### Rules for every shader

1. Global uniforms driven by terrain: never redeclare Transvoxel inputs as material `Properties` or Blackboard properties, or the SRP Batcher locks a per-material copy at its Inspector value.
2. Opt-in marker properties: the terrain inspects its material at startup for `_TransvoxelFadeAware` and `_TransvoxelPaletteAware`. Without a marker, that feature disables cleanly with a console warning while the material keeps rendering.
3. UV1 fade channel: the terrain bakes `(fadeStartTime, +/-fadeDuration)` into `TEXCOORD1` (`Mesh.uv2`), where a negative duration marks a cross-fade ghost. Meshes lacking that channel read `(0, 0)` and render solid, making fade-aware materials safe on arbitrary meshes.
4. Startup neutrality: `TransvoxelShaderGlobals` initializes the master fade to neutral at editor and player startup so fade-aware materials stay visible before any terrain enables.

### Fading in Shader Graph

One Custom Function node makes any Shader Graph fade-aware. Save it as a Sub Graph to reuse across materials.

1. Add a `Custom Function` node: Type `File`, Source `TransvoxelDither.hlsl`, Name `TransvoxelDitherFade`.
2. Add inputs `FadeData` (Vector2 wired to `UV` node on `UV1`), `PositionWS` (Vector3 wired to `Position` node in `World` space), and `ScreenPos` (Vector4 wired to `Screen Position` node in `Raw` mode), plus output `Alpha` (Float).
3. Wire `Alpha` to the Master Stack `Alpha` port, enable `Alpha Clipping` in Graph Settings, and leave the threshold at `0.5`. The node outputs binary `0` or `1` because ghost cutout logic runs inside the function.
4. Add an exposed `Float` Blackboard property with reference name `_TransvoxelFadeAware` and default `1`.

Alpha clipping applies the same cutout across shadow and depth passes so shadows dissolve cleanly with the terrain surface.

### Fading in hand-written shaders

```hlsl
Properties
{
    // Marker only: declaring it tags the material as fade-aware.
    [HideInInspector] _TransvoxelFadeAware("Fade Aware", Float) = 1
}

// Include after URP's Core.hlsl.
#include "Packages/com.reromanlee.transvoxel/Runtime/Resources/TransvoxelDither.hlsl"

// Vertex: read the fade channel and pass it down.
//   Attributes: float2 fadeData : TEXCOORD1;
output.fade = TransvoxelVertexFade(input.fadeData);

// Fragment: first statement, before any shading work.
TransvoxelDitherClip(input.positionCS, input.positionWS, input.fade);
```

Add both calls to every pass that draws the mesh, including `ShadowCaster` and `DepthOnly`, so shadows and depth match the faded silhouette (see `TransvoxelLitDithered.shader`). Fragment stages lacking `SV_POSITION` can call `TransvoxelDitherClipScreenPos(screenPos, positionWS, fade)` with a `ComputeScreenPos`-style raw screen position.

### Voxel materials in Shader Graph

A graph needs the opt-in marker, corner weights interpolated across each triangle, and one sampling node. It composes directly with the fading node above.

1. Marker: add an exposed `Float` Blackboard property with reference name `_TransvoxelPaletteAware` and default `1`.
2. Vertex stage: add a `Custom Interpolator` block (`Vector2`) named `CornerWeights` to the Vertex context driven by a `Custom Function` node (Type `File`, Source `TransvoxelPalette.hlsl`, Name `TransvoxelBlendCorner`, input `VertexColor` `Vector4` from `Vertex Color`, output `CornerWeights` `Vector2`) so one-hot corner weights rasterize into barycentric weights.
3. Fragment stage: add a `Custom Function` node from `TransvoxelPalette.hlsl` matching your palette features:

| Function | Inputs | Outputs |
| --- | --- | --- |
| `TransvoxelPaletteAlbedo` for albedo and tint only | `UV` (`UV0`), `VertexColor` (`Vertex Color`), `CornerWeights` (`Custom Interpolator`) | `Albedo` -> Base Color, `Smoothness` -> Smoothness |
| `TransvoxelPaletteMaps` adding normal, occlusion, and height maps | Same as above plus `PositionWS` (`Position`, World) and `NormalWS` (`Normal Vector`, World) | Same as above plus `Occlusion` -> Ambient Occlusion and `Normal` -> Normal |
| `TransvoxelPaletteProjected` adding triplanar and parallax | Same as `TransvoxelPaletteMaps` | Same as `TransvoxelPaletteMaps` |

For `TransvoxelPaletteMaps` and `TransvoxelPaletteProjected`, set `Graph Settings > Fragment Normal Space` to `World` because terrain meshes carry no tangents and the module outputs world-space normals. Shader Graph has no automatic keyword variant stripping, so `TransvoxelPaletteMaps` always runs the 12-sample path; `TransvoxelPaletteProjected` branches at runtime on the palette's triplanar and parallax globals so one node tracks live palette switches.

### Voxel materials in hand-written shaders

Declare `_TransvoxelPaletteAware` identically to the fade marker and include `TransvoxelPalette.hlsl` after URP `Core.hlsl`. While a palette is active, the terrain binds every map array (filling unused map kinds with tiny neutral textures) so custom shaders can sample unconditionally.

Only the bundled shader defines `TRANSVOXEL_PALETTE` and `TRANSVOXEL_PALETTE_MAPS` keywords to keep map-free palettes on the cheaper albedo-only path. Custom shaders wanting the same optimization should declare both in a single `multi_compile` set (see `TransvoxelLitDithered.shader` for full vertex and fragment wiring).
