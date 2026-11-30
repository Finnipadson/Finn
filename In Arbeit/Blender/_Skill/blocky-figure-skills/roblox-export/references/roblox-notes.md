# Roblox notes

## Scale
- The kit writes 1 BU = 1 stud (FBX `FBX_SCALE_UNITS`, axis -Z forward / Y up) - the same settings that
  worked in earlier projects of this workspace (VoxelBaum, Kristalldrache). Verify after import: a default
  R15 character is ~5-6 studs tall; compare.
- If the importer shows a different size, fix it in the importer's scale setting, not by re-modelling.

## Limits (check current docs if in doubt)
- ~20,000 triangles per MeshPart (kit flags `over_limit`).
- Textures are downscaled to max 1024 px; the 32 px stud tiles are far below.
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

## Untested points (be honest when reporting)
- UV tiling > 1 on MeshPart textures relies on Roblox texture wrap = repeat (assumed, not verified in Studio).
- Embedded FBX textures: if the importer ignores them, upload the PNGs from `textures/` and set `TextureID` per part.
