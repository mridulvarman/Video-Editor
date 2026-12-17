# Installed skills — provenance

Installed 2026-10-28 into `~/.agents/skills` (global, loaded by OpenCode).

## 3D — three.js pack (13 skills)

Source: https://github.com/cloudai-x/threejs-skills
Commit: `0e181866f0` (2026-10-19) · License: MIT (`.licenses/threejs-skills-LICENSE.txt`)

Targets three.js r186 (`three@0.186`), React Three Fiber 9.8, drei 10.7, gltf-transform 4.5.

- `threejs-fundamentals` — scene, cameras, renderer, animation loop, transforms, cleanup
- `threejs-geometry` — built-in shapes, BufferGeometry, merging, instancing, batching
- `threejs-materials` — material types, PBR, blending, node materials
- `threejs-lighting` — light units, shadows, HDR environments, light probes
- `threejs-textures` — color spaces, UVs, texture types, render targets
- `threejs-animation` — keyframes, mixer, skeletal/morph animation, blending
- `threejs-interaction` — raycasting, camera controls, gizmos, selection
- `threejs-loaders` — glTF/Draco/meshopt/KTX2, HDR, progress, disposal
- `threejs-shaders` — GLSL, uniforms, shader chunks, TSL porting
- `threejs-postprocessing` — composer passes, bloom, DOF, AO, WebGPU pipeline
- `threejs-performance` — draw calls, instancing, LOD, fill rate, GPU timing
- `threejs-asset-pipeline` — gltf-transform optimization, compression, gltfjsx
- `threejs-react-three-fiber` — R3F + drei patterns, hooks, pointer events

## Design

### frontend-design

Source: https://github.com/anthropics/skills
Commit: `dbd4588f9e` (2026-10-09) · License: Apache-2.0 (`.licenses/frontend-design-LICENSE.txt`)

Aesthetic direction, typography, layout, motion and copy guidance for distinctive UI
that does not read as templated defaults.

### ui-ux-pro-max (v2.15.0)

Source: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill
Commit: `28b3b8dee8` (2026-10-26) · License: MIT (`.licenses/ui-ux-pro-max-LICENSE.txt`)

Searchable design database: styles, palettes, font pairings, UX rules, charts, icons,
GSAP presets, and 22 stack guides (including `threejs`).

Local patch: `SKILL.md` command paths were changed from
`${CLAUDE_PLUGIN_ROOT}/.claude/skills/ui-ux-pro-max/...` to
`$HOME/.agents/skills/ui-ux-pro-max/...` so the search script resolves in this install.

Quick check:

```powershell
python "$HOME/.agents/skills/ui-ux-pro-max/scripts/search.py" "portfolio developer" --design-system -p "Portfolio"
```
