-- Bubble Safari: ferne Welten bleiben sichtbar, nehmen aber grobe Modelle (FPS). Nur lokal, nur feste Deko ohne Kollision.
-- ReplicatedStorage.FernMeshes: F0 = Original (fuer die MeshId), F1 = mittel, F2 = grob, gleiche Namen. Quelle: Blender/_Skripte/voxel_sparen.py, eingebaut durch Bauen/Sparsam.lua
-- WICHTIG: ganze Streifen per Parent tauschen. MeshPart:ApplyMesh im laufenden Spiel ruckelt stark (gemessen: bis 900 ms).
-- Dazu: nimmt die spaeter geladenen Welten entgegen (WeltLaden.server.lua) und setzt sie in die Karte ein.
local RS, RunService, CS = game:GetService("ReplicatedStorage"), game:GetService("RunService"), game:GetService("CollectionService")
local map = workspace:WaitForChild("Map")
local cam = workspace.CurrentCamera
local MITTEL, FERN, SPIEL = 900, 2200, 120 -- Abstand in Studs; SPIEL verhindert Hin- und Herschalten an der Grenze
local STREIFEN, JE_BILD, EINSETZEN = 200, 40, 80
local UEBERLAPP = 0.15 -- so lange stehen alt und neu zusammen, damit nie eine Luecke zu sehen ist

local vorlagen = RS:WaitForChild("FernMeshes", 60)
local F0, F1, F2
if vorlagen then F0, F1, F2 = vorlagen:WaitForChild("F0", 30), vorlagen:WaitForChild("F1", 30), vorlagen:WaitForChild("F2", 30) end
local namen = {} -- MeshId -> Name; leer = alles bleibt in voller Aufloesung
if F0 and F1 and F2 then
	for _, o in F0:GetChildren() do if F1:FindFirstChild(o.Name) and F2:FindFirstChild(o.Name) then namen[o.MeshId] = o.Name end end
	task.spawn(function() pcall(function() game:GetService("ContentProvider"):PreloadAsync({ F1, F2 }) end) end)
end

local function istBewegt(p)
	while p and p ~= map do
		if CS:HasTag(p, "NeueWeltBewegt") or CS:HasTag(p, "WeltDreh") then return true end
		p = p.Parent
	end
	return false
end

local wurzel = Instance.new("Folder")
wurzel.Name, wurzel.Parent = "Fernsicht", map
local streifen, liste = {}, {}

local function abstand(b, ort) return math.max(math.abs(b.z - ort.Z) - STREIFEN / 2, math.abs(ort.X) - 400) end
local function sollStufe(b, d)
	local soll = if d < MITTEL then 0 elseif d < FERN then 1 else 2
	if soll > b.stufe and d < (if soll == 1 then MITTEL else FERN) + SPIEL then soll -= 1 end
	return soll
end
local function ordnerNeu(b, stufe)
	local o = Instance.new("Folder")
	o.Name = "Streifen" .. b.nr .. "_" .. stufe
	b.ordner[stufe] = o
	return o
end
local function grob(p, stufe, ordner) -- Stellvertreter in groberer Stufe
	local c = (if stufe == 1 then F1 else F2)[namen[p.MeshId]]:Clone()
	c.TextureID, c.Color, c.Material, c.Transparency, c.Reflectance = p.TextureID, p.Color, p.Material, p.Transparency, p.Reflectance
	c.Size, c.CFrame = p.Size, p.CFrame
	c.Parent = ordner
end
-- Teil in seinen Streifen legen (neue Streifen starten gleich in der passenden Stufe). Gibt true zurueck, wenn es dorthin gehoert.
local function aufnehmen(p)
	if not (p:IsA("MeshPart") and namen[p.MeshId] and p.Anchored and not p.CanCollide) or istBewegt(p) then return false end
	local nr = p.Position.Z // STREIFEN
	local b = streifen[nr]
	if not b then
		b = { nr = nr, z = (nr + 0.5) * STREIFEN, stufe = 0, ordner = {} }
		b.stufe = sollStufe(b, abstand(b, cam.CFrame.Position))
		ordnerNeu(b, 0)
		if b.stufe > 0 then ordnerNeu(b, b.stufe) end
		b.ordner[b.stufe].Parent = wurzel
		streifen[nr] = b
		table.insert(liste, b)
	end
	for stufe = 1, 2 do if b.ordner[stufe] then grob(p, stufe, b.ordner[stufe]) end end
	p.Parent = b.ordner[0]
	return true
end
local function bauen(b, stufe)
	local teile = b.ordner[0]:GetChildren()
	local ordner = ordnerNeu(b, stufe) -- gleich eintragen: Teile, die waehrenddessen ankommen, legt aufnehmen() selbst hinein
	for i, p in teile do
		grob(p, stufe, ordner)
		if i % JE_BILD == 0 then task.wait() end
	end
end

-- ===== Spaeter geladene Welten =====
task.spawn(function()
	local gui = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
	local meldung = RS:WaitForChild("WeltPaket")
	local fertig = {}
	local function einsetzen(paket)
		if paket.Name ~= "WeltPaket" then return end
		local nr, anzahl = paket:GetAttribute("Nr"), paket:GetAttribute("Anzahl")
		while #paket:GetDescendants() < anzahl do
			if not paket.Parent then return end
			task.wait()
		end
		if not fertig[nr] then
			fertig[nr] = true
			local n = 0
			for _, gruppe in paket:Clone():GetChildren() do -- eigene Kopie: das Paket loescht der Server, und ein Neustart der Figur leert den PlayerGui mittendrin
				local ziel = map
				for _, name in string.split(gruppe:GetAttribute("Pfad"), "/") do
					local o = ziel:FindFirstChild(name)
					if not o then
						o = Instance.new("Folder")
						o.Name, o.Parent = name, ziel
					end
					ziel = o
				end
				for _, o in gruppe:GetChildren() do
					local teile = o:GetDescendants()
					if not aufnehmen(o) then
						for _, p in teile do aufnehmen(p) end
						o.Parent = ziel
					end
					n += 1 + #teile
					if n >= EINSETZEN then n = 0 task.wait() end
				end
			end
		end
		meldung:FireServer(nr)
	end
	gui.ChildAdded:Connect(einsetzen)
	for _, o in gui:GetChildren() do task.spawn(einsetzen, o) end
	meldung:FireServer("bereit")
end)

local n = 0
for _, o in { "Tal", "Gelaende", "WeltPlus", "NeueWelten" } do
	for _, p in map:WaitForChild(o):GetDescendants() do
		if aufnehmen(p) then
			n += 1
			if n % JE_BILD == 0 then task.wait() end
		end
	end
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
