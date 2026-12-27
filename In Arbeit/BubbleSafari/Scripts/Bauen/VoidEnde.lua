-- Bubble Safari: Ende der Void-Welt. Statt der flachen Platte laufen die drei Stufen der Seiten um das Tal-Ende herum, in der Mitte Treppe + grosses Portal aus echten Bloecken.
-- Edit-Modus, NACH NeueWelten.lua, darf mehrfach laufen. Aufruf mit "an" (Vorgabe) oder "aus"; die alte Platte liegt in ServerStorage.VoidEndeAlt (nicht loeschen).
local WAS = ... or "an"
local V, CF, rgb = Vector3.new, CFrame.new, Color3.fromRGB
local SS, CS = game:GetService("ServerStorage"), game:GetService("CollectionService")
local nw = workspace.Map.NeueWelten
local gel, vor = nw.Gelaende, SS.BS_Welten.void
local lager = SS:FindFirstChild("VoidEndeAlt") or Instance.new("Folder")
lager.Name, lager.Parent = "VoidEndeAlt", SS
if nw:FindFirstChild("VoidEnde") then nw.VoidEnde:Destroy() end
if WAS == "aus" then
	for _, p in lager:GetChildren() do p.Parent = gel end
	return "altes Ende wieder da"
end
for _, p in gel:GetChildren() do
	if p.Name == "Schluchtende" or (p.Name == "Hochebene" and p.Position.X == 0) then p.Parent = lager end
end
local E = lager.Schluchtende.Position.Z + 0.5 -- hier endet der Boden (11420)
local W = E + 40 -- hier enden die Seitenwaende
local ganz = Instance.new("Folder")
ganz.Name = "VoidEnde"
local rng = Random.new(12)
local FARBE = { rgb(45, 34, 68), rgb(35, 26, 54), rgb(56, 42, 84), rgb(26, 19, 41) }
local GLUT = rgb(176, 70, 255)

local function teil(name, size, cf, farbe, mat)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanTouch, p.TopSurface, p.BottomSurface = name, true, false, Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Size, p.CFrame, p.Color, p.Material = size, cf, farbe, mat or Enum.Material.SmoothPlastic
	p.Parent = ganz
	return p
end
local function vorlage(name, x) -- letztes Seitenstueck der Schlucht (rechts), davon kommen Bilder und Farben
	for _, p in gel:GetChildren() do
		if p.Name == name and math.abs(p.Position.X - x) < 0.6 and math.abs(p.Position.Z - (W - 100)) < 0.6 then return p end
	end
	error("fehlt: " .. name .. x)
end
local function bilder(von, p, nur) -- Wandbilder uebernehmen
	for _, t in von:GetChildren() do
		if t:IsA("Texture") then
			local c = t:Clone()
			if nur then c.Face = nur end
			c.Parent = p
		end
	end
end
local bodenBild
for _, p in gel:GetChildren() do if p.Name == "Boden" and math.abs(p.Position.Z - (E - 100)) < 0.6 then bodenBild = p:FindFirstChildWhichIsA("Decal").Texture end end
local function bodenAuf(p)
	local t = Instance.new("Texture")
	t.Face, t.Texture, t.StudsPerTileU, t.StudsPerTileV = Enum.NormalId.Top, bodenBild, 100, 200
	t.OffsetStudsU, t.OffsetStudsV = p.Position.X - p.Size.X / 2 + 50, 20
	t.Parent = p
end
local function setze(name, cf, s)
	local m = Instance.new("Model")
	m.Name = name
	for _, p in vor[name]:GetChildren() do
		local c = p:Clone()
		c.Size, c.CFrame = p.Size * s, cf * CF(p.Position * s) * p.CFrame.Rotation
		c.Parent = m
	end
	m.Parent = ganz
	return m
end

-- 1) Seiten laufen hinter dem Portal weiter, damit an den Ecken keine Luecke bleibt
for k = 0, 2 do
	for _, s in { -1, 1 } do
		for name, x in { Wand = s * (58 + 16 * k), Decke = s * (57 + 16 * k) } do
			local c = vorlage(name, x):Clone()
			c.Size = V(110, c.Size.Y, c.Size.Z)
			c.Position = V(x, c.Position.Y, W + 55)
			c.Parent = ganz
		end
	end
end
-- 2) Stufe 1 mit Einschnitt fuer die Treppe, Stufe 2 und 3 quer dahinter
local T1, T2 = E, E + 72
local w1, d1 = vorlage("Wand", 58), vorlage("Decke", 57)
for _, s in { -1, 1 } do
	local b = teil("Stufe", V(30, 27, 72), CF(s * 35, 13.5, T1 + 36), w1.Color)
	bilder(w1, b)
	bilder(w1, b, if s > 0 then Enum.NormalId.Left else Enum.NormalId.Right)
	local o = teil("Stufe", V(31, 3, 73), CF(s * 34.5, 28.5, T1 + 35.5), d1.Color)
	for _, t in d1:GetChildren() do if t:IsA("Texture") and t.Face == Enum.NormalId.Front then t:Clone().Parent = o end end
	bodenAuf(o)
end
bodenAuf(teil("Stufe", V(38, 30, 42), CF(0, 15, T1 + 51), d1.Color))
for k = 1, 2 do
	local wv, dv, breit, z = vorlage("Wand", 58 + 16 * k), vorlage("Decke", 57 + 16 * k), 100 + 32 * k, T2 + 16 * (k - 1)
	bilder(wv, teil("Wand", V(breit, 27 * (k + 1), 16), CF(0, 13.5 * (k + 1), z + 8), wv.Color))
	bilder(dv, teil("Decke", V(breit, 3, 18), CF(0, 27 * (k + 1) + 1.5, z + 8), dv.Color))
end
local oben = lager.Hochebene.Color
teil("Hochebene", V(196, 84, 60), CF(0, 42, T2 + 61), oben)
for _, s in { -1, 1 } do teil("Hochebene", V(210, 84, 122), CF(s * 203, 42, W + 61), oben) end
-- 3) Treppe aus einzelnen Bloecken, Kanten leuchten
for i = 0, 9 do
	local x = -19
	while x < 19 do
		local b = math.min(rng:NextInteger(6, 12), 19 - x)
		if 19 - x - b < 4 then b = 19 - x end
		teil("Treppe", V(b, 3 * i + 3, 3), CF(x + b / 2, 1.5 * i + 1.5, T1 + 1.5 + 3 * i), FARBE[rng:NextInteger(1, 4)])
		x += b
	end
	for _, s in { -1, 1 } do teil("Glut", V(5, 0.5, 0.4), CF(s * 14, 3 * i + 2.75, T1 + 3 * i - 0.1), GLUT, Enum.Material.Neon).CanCollide = false end
end
-- 4) Portal: der Wirbel dreht sich langsam (WeltBewegung, Tag WeltDreh)
local S, mitte = 3.7, CF(0, 30, T1 + 54)
local portal = setze("Portal", mitte, S)
local wirbel = Instance.new("Model")
wirbel.Name = "PortalWirbel"
wirbel:SetAttribute("Tempo", 14)
local g = portal.Glut
g.Parent = wirbel
wirbel.PrimaryPart = g
wirbel.Parent = ganz
CS:AddTag(wirbel, "WeltDreh")
local licht = Instance.new("PointLight")
licht.Color, licht.Range, licht.Brightness, licht.Shadows, licht.Parent = GLUT, 60, 2, false, g
-- 5) Deko wie im Rest der Welt
local function dreh(w) return CFrame.Angles(0, w, 0) end
for _, s in { -1, 1 } do
	setze("Altar", CF(s * 27, 0, T1 - 9) * dreh(-s * 0.35), 1.5)
	setze("Voidkristall", CF(s * 41, 0, T1 - 9) * dreh(s), 2.2)
	setze("Voidkristall", CF(s * 40, 30, T1 + 12) * dreh(s * 2), 2.3)
	setze("Altar", CF(s * 26, 30, T1 + 9) * dreh(-s * 0.3), 1.1)
	setze("Voidkristall", CF(s * 56, 57, T2 + 7) * dreh(s * 0.6), 2.4)
	setze("Voidkristall", CF(s * 72, 84, T2 + 24) * dreh(s * 1.4), 3)
	setze("Voidkristall", CF(s * 66, 84, T2 + 58) * dreh(s * 2.2), 5.5)
	setze("Wuerfel", CF(s * 57, 100 + 9 * s, T1 + 40) * dreh(s * 0.8), 2.6)
	setze("Wuerfel", CF(s * 40, 128 - 6 * s, T1 + 62) * dreh(s * 2), 2)
end
ganz.Parent = nw
local n = 0
for _, p in ganz:GetDescendants() do if p:IsA("BasePart") then n += 1 end end
return "Void-Ende: " .. n .. " Teile"
