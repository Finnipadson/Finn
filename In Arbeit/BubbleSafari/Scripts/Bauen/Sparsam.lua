-- Bubble Safari: FPS-Umbau in Edit. 1) Baeume/Deko durch genau gleiche, verschmolzene Meshes ersetzen 2) Fern-Vorlagen fuer Fernsicht.client.lua 3) Schatten bei Kleinkram aus
-- Assets aus Blender/_Skripte/voxel_sparen.py. Rueckweg: Place-Version 253.
local SS, RS, IS = game:GetService("ServerStorage"), game:GetService("ReplicatedStorage"), game:GetService("InsertService")
local GENAU, FERN1, FERN2 = 130882969074658, 88143565804596, 109184048245343
local out = {}
local function laden(id)
	local m, t = IS:LoadAsset(id), {}
	for _, p in m:GetDescendants() do if p:IsA("MeshPart") then t[p.Name] = p end end
	return t
end
local genau, f1, f2 = laden(GENAU), laden(FERN1), laden(FERN2)
local DEKO = { Baum_Breit = "VoxelBaum_wiese_breit_grob", Baum_Rund = "VoxelBaum_wiese_rund_grob", Baum_Hoch = "VoxelBaum_wiese_hoch_grob", Blumen = "Deko_Blumen", Blumenbusch = "Deko_Blumenbusch",
	Pilz_Rot = "Deko_Pilz_Rot", Pilz_Braun = "Deko_Pilz_Braun", Sonnenblume = "Deko_Sonnenblume", Stein = "Deko_Stein", Insel = "Deko_Insel" }
local BODEN = { "Farn", "Moosstamm", "Moosstein", "Pilz_Leucht", "Pilz_Lila", "Toter_Baum" }
-- Original-MeshIds suchen
local ids = {} -- MeshId -> Name der neuen Modelle
local alle = {}
for _, w in { workspace, SS } do for _, p in w:GetDescendants() do if p:IsA("MeshPart") then table.insert(alle, p) end end end
local erst = {}
for _, p in alle do
	local n = DEKO[p.Name] or (table.find(BODEN, p.Name) and p.Name)
	if n and not ids[p.MeshId] then
		local g = genau[n]
		if g and (g.MeshSize - p.MeshSize).Magnitude < 0.05 then ids[p.MeshId] = n erst[n] = p else table.insert(out, "anders: " .. p.Name .. " " .. tostring(p.MeshSize) .. " / " .. tostring(g and g.MeshSize)) ids[p.MeshId] = false end
	end
end
local anzahl = 0
for _, p in alle do
	local n = ids[p.MeshId]
	if n and string.find(n, "^VoxelBaum") or n and string.find(n, "^Deko") then
		local tex = p.TextureID
		p:ApplyMesh(genau[n]) -- nimmt auch die (leere) Textur der Vorlage mit
		p.TextureID = tex
		assert(p.TextureID == tex, "Textur weg: " .. p:GetFullName())
		anzahl += 1
	end
end
table.insert(out, "genau getauscht: " .. anzahl)
-- Fern-Vorlagen
local alt = RS:FindFirstChild("FernMeshes")
if alt then alt:Destroy() end
local ord = Instance.new("Folder")
ord.Name = "FernMeshes"
local F = {}
for i = 0, 2 do F[i] = Instance.new("Folder") F[i].Name = "F" .. i F[i].Parent = ord end
local function vorlage(name, original)
	local a, b = f1[name], f2[name]
	if not a or not b then table.insert(out, "fehlt: " .. name) return end
	for i, q in { [0] = original, [1] = a, [2] = b } do
		local c = q:Clone()
		c:ClearAllChildren()
		c.Name, c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow, c.TextureID, c.Parent = name, true, false, false, false, false, "", F[i]
	end
end
for _, w in SS.BS_Welten:GetChildren() do
	for _, m in w:GetChildren() do
		for _, p in m:GetChildren() do if p:IsA("MeshPart") then vorlage(w.Name .. "_" .. m.Name .. (if p.Name == "Glut" then "_G" else ""), p) end end
	end
end
for n, p in erst do vorlage(n, p) end
ord.Parent = RS
table.insert(out, "Fern-Vorlagen: " .. #F[0]:GetChildren())
-- Schatten: Kleinkram (< 7 Studs) ueberall aus, in der Landschaft auch Baeume und Pflanzen (< 25 Studs); Laeden, Figuren und grosse Wahrzeichen behalten sie
local M, s = workspace.Map, 0
for o, grenze in { [M.Gelaende] = 25, [M.Tal] = 25, [M.WeltPlus] = 25, [M.NeueWelten] = 25, [M.Wege] = 7, [M.Grundstuecke] = 7, [M.Hub.EventPlatz] = 7, [workspace.Probe] = 7 } do
	for _, p in o:GetDescendants() do
		local g = if p:IsA("BasePart") then math.max(p.Size.X, p.Size.Y, p.Size.Z) else math.huge
		if g < (if p:IsA("MeshPart") then grenze else 7) and p.CastShadow then p.CastShadow = false s += 1 end
	end
end
table.insert(out, "Schatten aus: " .. s)
return table.concat(out, "\n")
