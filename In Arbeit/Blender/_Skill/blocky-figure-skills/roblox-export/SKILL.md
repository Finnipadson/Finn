---
name: roblox-export
description: Export a stud-style / blocky Blender model into Roblox Studio at the right size with studs and colours painted - applies modifiers, drops the ink outline, splits by colour, scales to a target height in studs, bakes one tileable stud texture per colour, writes FBX + manifest and applies Neon/colours in Studio. Use when the user wants a blocky Blender model, prop or creature in Roblox.
---

# roblox-export

## Inputs
- Model in `BK_<name>` (kit-built) or a list of mesh objects.
- Target height in studs (default: prop 4-6, pet 3-5, character 6-8, boss/landmark 12-30).
- Include pedestal? Default no (pedestal is presentation only); for display statues pass `with_pedestal=True`.
- Animate limbs in Roblox (idle)? Then pass `groups={...}` (split by body part + joint markers) - see roblox-notes.md.

## Workflow
1. Decide height in studs (ask only if the role in the game is unknown and size matters for gameplay).
2. `fbx, manifest = bk.export_roblox(NAME, out_dir, height_studs=H)`. It:
   - evaluates every mesh with modifiers (bevel kept, outline Solidify disabled → outline is NOT exported),
   - merges by material → one mesh per colour (`<name>_<Role>`), bottom at y=0, centred, 1 BU = 1 stud,
   - bakes a 256 px tileable stud tile per colour (`textures/`), UVs tile 1 stud cell per repeat,
   - exports FBX (`FBX_SCALE_UNITS`, forward -Z, up Y, textures embedded) + `<name>_manifest.json`
     (mesh, hex colour, neon flag, triangle count, over_limit flag).
3. Check the manifest: every part `over_limit == false` (Roblox mesh limit ≈ 20k triangles); otherwise raise
   `cell` in block_cloud or split the part and re-export.
4. Verify by re-importing the FBX in a clean Blender: bounds height == H, base at 0, part count == manifest.
5. Import in Roblox Studio (3D Importer, or Open Cloud upload via the Roblox MCP `rbx-import-asset` skill).
   Then run the Luau snippet from `references/roblox-notes.md` to set `Material = Neon` + colour for glow parts and anchor/group the model.
6. Screenshot in Studio and compare with the Blender hero render (colours, size next to a default character).

## Rules
- MUST: outline and bloom are presentation-only; glow becomes `Enum.Material.Neon` in Roblox.
- MUST: per-mesh triangle count under the limit; report counts.
- MUST: never overwrite existing game assets without asking; export into `<Model>/roblox/`.
- SHOULD: keep the colour count low (each colour = one MeshPart = one draw call).

## Files
- `references/roblox-notes.md` - scale facts, import options, Luau post-import script, known limits.
