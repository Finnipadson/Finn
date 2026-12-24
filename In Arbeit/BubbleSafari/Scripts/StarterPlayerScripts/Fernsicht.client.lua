-- Bubble Safari: ferne Welten bleiben sichtbar, nehmen aber grobe Modelle (FPS). Nur lokal, nur feste Deko ohne Kollision.
-- ReplicatedStorage.FernMeshes: F0 = Original (fuer die MeshId), F1 = mittel, F2 = grob, gleiche Namen. Quelle: Blender/_Skripte/voxel_sparen.py, eingebaut durch Bauen/Sparsam.lua
-- WICHTIG: ganze Streifen per Parent tauschen. MeshPart:ApplyMesh im laufenden Spiel ruckelt stark (gemessen: bis 900 ms).
local RS, RunService, CS = game:GetService("ReplicatedStorage"), game:GetService("RunService"), game:GetService("CollectionService")
local vorlagen = RS:WaitForChild("FernMeshes", 60)
if not vorlagen then return end
local map = workspace:WaitForChild("Map")
local cam = workspace.CurrentCamera
local MITTEL, FERN, SPIEL = 900, 2200, 120 -- Abstand in Studs; SPIEL verhindert Hin- und Herschalten an der Grenze
local STREIFEN, JE_BILD = 200, 40
local UEBERLAPP = 0.15 -- so lange stehen alt und neu zusammen, damit nie eine Luecke zu sehen ist

local F0, F1, F2 = vorlagen:WaitForChild("F0", 30), vorlagen:WaitForChild("F1", 30), vorlagen:WaitForChild("F2", 30)
if not (F0 and F1 and F2) then return end
local namen = {} -- MeshId -> Name
for _, o in F0:GetChildren() do if F1:FindFirstChild(o.Name) and F2:FindFirstChild(o.Name) then namen[o.MeshId] = o.Name end end
pcall(function() game:GetService("ContentProvider"):PreloadAsync({ F1, F2 }) end)

local bewegt = {}
for _, t in { "NeueWeltBewegt", "WeltDreh" } do for _, m in CS:GetTagged(t) do bewegt[m] = true end end
local function istBewegt(p)
	while p and p ~= map do
		if bewegt[p] then return true end
		p = p.Parent
	end
	return false
end

local wurzel = Instance.new("Folder")
wurzel.Name, wurzel.Parent = "Fernsicht", map
local streifen, liste = {}, {}
local n = 0
for _, o in { "Tal", "Gelaende", "WeltPlus", "NeueWelten" } do
	for _, p in map:WaitForChild(o):GetDescendants() do
		if p:IsA("MeshPart") and namen[p.MeshId] and p.Anchored and not p.CanCollide and not istBewegt(p) then
			local nr = p.Position.Z // STREIFEN
			local b = streifen[nr]
			if not b then
				b = { z = (nr + 0.5) * STREIFEN, stufe = 0, ordner = { [0] = Instance.new("Folder") } }
				b.ordner[0].Name, b.ordner[0].Parent = "Streifen" .. nr, wurzel
				streifen[nr] = b
				table.insert(liste, b)
			end
			p.Parent = b.ordner[0]
			n += 1
			if n % JE_BILD == 0 then task.wait() end
		end
	end
end

local function bauen(b, stufe)
	local ordner = Instance.new("Folder")
	ordner.Name = b.ordner[0].Name .. "_" .. stufe
	local quelle = if stufe == 1 then F1 else F2
	for i, p in b.ordner[0]:GetChildren() do
		local c = quelle[namen[p.MeshId]]:Clone()
		c.TextureID, c.Color, c.Material, c.Transparency, c.Reflectance = p.TextureID, p.Color, p.Material, p.Transparency, p.Reflectance
		c.Size, c.CFrame = p.Size, p.CFrame
		c.Parent = ordner
		if i % JE_BILD == 0 then task.wait() end
	end
	b.ordner[stufe] = ordner
end

local function abstand(b, ort) return math.max(math.abs(b.z - ort.Z) - STREIFEN / 2, math.abs(ort.X) - 400) end
local function sollStufe(b, d)
	local soll = if d < MITTEL then 0 elseif d < FERN then 1 else 2
	if soll > b.stufe and d < (if soll == 1 then MITTEL else FERN) + SPIEL then soll -= 1 end
	return soll
end

while true do -- immer nur ein Streifen gleichzeitig, der naechste zuerst
	local ort = cam.CFrame.Position
	local wahl, wahlD, wahlS
	for _, b in liste do
		local d = abstand(b, ort)
		local s = sollStufe(b, d)
		if s ~= b.stufe and (not wahl or d < wahlD) then wahl, wahlD, wahlS = b, d, s end
	end
	if wahl then
		if not wahl.ordner[wahlS] then bauen(wahl, wahlS) end
		local alt, neu = wahl.ordner[wahl.stufe], wahl.ordner[wahlS]
		wahl.stufe = wahlS
		neu.Parent = wurzel
		task.delay(UEBERLAPP, function() if wahl.ordner[wahl.stufe] ~= alt then alt.Parent = nil end end)
		RunService.Heartbeat:Wait()
	else
		task.wait(0.2)
	end
end
