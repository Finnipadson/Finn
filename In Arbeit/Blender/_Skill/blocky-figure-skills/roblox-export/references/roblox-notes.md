# Roblox notes

## Scale
- The kit writes 1 BU = 1 stud (FBX `FBX_SCALE_UNITS`, axis -Z forward / Y up) - the same settings that
  worked in earlier projects of this workspace (VoxelBaum, Kristalldrache). Verify after import: a default
  R15 character is ~5-6 studs tall; compare.
- If the importer shows a different size, fix it in the importer's scale setting, not by re-modelling.

## Limits (check current docs if in doubt)
- ~20,000 triangles per MeshPart (kit flags `over_limit`).
- Textures are downscaled to max 1024 px (and further by graphics quality); stud tiles are 256 px.
- No emission in Roblox meshes → use `Material.Neon` (+ Bloom in Lighting) for glow parts.

## Post-import Luau (run in Studio command bar / MCP execute_luau)
```lua
-- set Neon + colour for glow parts from the manifest, anchor everything
local model = workspace:FindFirstChild("LanternOwl")          -- imported model name
local glow = { ["LanternOwl_Glow"] = Color3.fromHex("#38E6FF") } -- from manifest: parts with neon = true
for _, p in model:GetDescendants() do
    if p:IsA("MeshPart") then
        p.Anchored = true
        local c = glow[p.Name]
        if c then
            p.Material = Enum.Material.Neon
            p.Color = c
            p.TextureID = ""   -- Neon reads the part colour
        end
    end
end
```

## Verified import (Kristallskorpion, 2026-11-30)
- Open Cloud upload (rbx-import-asset skill) of the kit FBX: approved within ~10 s, 9 MeshParts, every part got its
  stud texture as `TextureID` automatically (no extra Image uploads needed), height exactly as exported (12.0 studs).
- Inserted as a **package**, rotated by an arbitrary yaw (-45°) and placed near the camera focus.
- After zeroing the yaw the model's FRONT faces **-Z**; rotate 180° about Y so it faces +Z (e.g. toward a spawn at the origin).
- Parts arrive unanchored → anchor all. Glow parts: `Material = Neon` + colour from the manifest; the texture can stay.
- Stud tiles are 256 px (`_stud_tile`): smaller textures get downscaled by graphics quality and colours smear.
- After `screen_capture` with a camera position: `workspace.CurrentCamera:Destroy()` so the user can move the Studio camera again.
- Pedestal export: `export_roblox(..., with_pedestal=True)`; `height_studs` is then the total height.

## Idle animation in Roblox
- The export merges parts BY COLOUR, so body parts can't move separately in Roblox. Quick idle = whole figure:
  client LocalScript moving the figure's MeshParts relative to a pivot at its feet (lift + lean + slow yaw) and
  lerping the Neon colour for a glow pulse. Example: `Kristallskorpion/roblox/KristallskorpionIdle.client.lua`.
- StreamingEnabled games: set the model to `ModelStreamingMode = Persistent` and wait for the parts in the script,
  otherwise the script finds the model without parts and silently does nothing.
- Per-limb idle (head, claws, tail moving separately) needs an export split by body part (or a rig) - not built yet.

## Untested points (be honest when reporting)
- UV tiling > 1 on MeshPart textures: verified - studs repeat correctly in Studio.
- Embedded FBX textures: if the importer ignores them, upload the PNGs from `textures/` and set `TextureID` per part.
