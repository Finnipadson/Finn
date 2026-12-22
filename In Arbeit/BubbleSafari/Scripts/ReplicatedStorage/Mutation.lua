-- Bubble Safari: Mutationen (ModuleScript in ReplicatedStorage). Aussehen eines mutierten Tiers: umgefaerbte Palette + Teilchen + Licht.
-- Werte (Geld, Chance, Namen) stehen in Daten.lua (D.Materialien); Paletten in MutationsBilder (erzeugt von Bauen/MutationFarben.lua).
local M = {}
local rgb = Color3.fromRGB
local STERN, GLANZ, BLITZ, GOLDSTERN = "rbxassetid://94927191036734", "rbxassetid://90123153454515", "rbxassetid://99054134565777", "rbxassetid://115757032027887"
local WEISS = rgb(255, 255, 255)
local function NS(...) local t = {} for _, p in { ... } do table.insert(t, NumberSequenceKeypoint.new(p[1], p[2])) end return NumberSequence.new(t) end
local AUFAB = NS({ 0, 1 }, { 0.2, 0 }, { 0.7, 0.1 }, { 1, 1 })
local FUNKEL = NS({ 0, 0 }, { 0.3, 1 }, { 0.6, 0.35 }, { 0.8, 0.9 }, { 1, 0 })
local TEILE = 3 -- auf so viele der groessten Koerperteile werden die Teilchen verteilt
local function bunt(start)
	local t = {}
	for i = 0, 4 do table.insert(t, ColorSequenceKeypoint.new(i / 4, Color3.fromHSV((start + i / 8) % 1, 0.75, 1))) end
	return ColorSequence.new(t)
end

-- Groessen/Tempo als Anteil der Tierhoehe
local TEILCHEN = {
	Gold = { { bild = GOLDSTERN, farbe = rgb(255, 225, 110), g = 0.2, rate = 9, zeit = 0.9, tempo = 0.02 } },
	Frost = {
		{ bild = GLANZ, farbe = WEISS, g = 0.09, rate = 18, zeit = 1.8, tempo = 0.06, fall = -0.18 },
		{ bild = STERN, farbe = rgb(170, 230, 255), g = 0.18, rate = 6, zeit = 0.9, tempo = 0.02 },
	},
	Blitz = {
		{ bild = BLITZ, blaetter = true, farbe = rgb(255, 240, 90), g = 0.5, rate = 4, zeit = 0.25, tempo = 0, hell = 3 },
		{ bild = GLANZ, farbe = rgb(255, 235, 60), g = 0.07, rate = 6, zeit = 0.5, tempo = 0.5 },
	},
	Lava = {
		{ bild = GLANZ, farbe = rgb(255, 120, 20), farbe2 = rgb(255, 40, 0), g = 0.1, rate = 20, zeit = 1.3, tempo = 0.15, fall = 0.35, hell = 2.5 },
		{ bild = GLANZ, farbe = rgb(60, 45, 45), g = 0.3, rate = 3, zeit = 1.6, tempo = 0.1, fall = 0.25, matt = true },
	},
	Galaxie = {
		{ bild = STERN, farbe = rgb(190, 150, 255), farbe2 = rgb(90, 210, 255), g = 0.2, rate = 13, zeit = 1.6, tempo = 0.05, hell = 2 },
		{ bild = GLANZ, farbe = rgb(130, 60, 230), g = 0.45, rate = 3, zeit = 1.8, tempo = 0.04, matt = true, blass = 0.72 },
	},
	Regenbogen = {
		{ bild = STERN, bunt = true, g = 0.2, rate = 12, zeit = 1.5, tempo = 0.1, fall = 0.12, hell = 2 },
		{ bild = GLANZ, bunt = true, g = 0.1, rate = 10, zeit = 1.6, tempo = 0.2 },
	},
}
local LICHT = { Lava = rgb(255, 100, 30), Galaxie = rgb(150, 90, 255), Regenbogen = rgb(255, 220, 255) }

-- Teilchen + Licht an ein fertig skaliertes Modell haengen. wo = Teil, aus dem die Teilchen kommen (Koerper)
function M.effekte(m, name)
	local wo = m:FindFirstChild("Koerper") or m:FindFirstChildWhichIsA("MeshPart", true)
	if not wo or not TEILCHEN[name] then return end
	local h = m:GetExtentsSize().Y
	local orte = {}
	for _, p in m:GetDescendants() do if p:IsA("MeshPart") then table.insert(orte, p) end end
	table.sort(orte, function(a, b) return a.Size.X * a.Size.Y * a.Size.Z > b.Size.X * b.Size.Y * b.Size.Z end)
	local anzahl = math.max(1, math.min(TEILE, #orte))
	for i, t in TEILCHEN[name] do for k = 1, anzahl do
		local pe = Instance.new("ParticleEmitter")
		pe.Name = "MutTeilchen" .. i
		pe.Texture = t.bild
		pe.Color = if t.bunt then bunt(k / anzahl + i * 0.15) else ColorSequence.new(t.farbe, t.farbe2 or t.farbe)
		local g = t.g * h
		pe.Size = if t.bild == STERN or t.bild == GOLDSTERN then NS({ 0, 0 }, { 0.35, g }, { 1, 0 }) else NS({ 0, g * 0.6 }, { 0.4, g }, { 1, g * 0.5 })
		pe.Transparency = if t.blass then NS({ 0, 1 }, { 0.4, t.blass }, { 1, 1 }) elseif t.matt then NS({ 0, 1 }, { 0.3, 0.6 }, { 1, 1 }) elseif t.blaetter then NS({ 0, 0 }, { 0.7, 0.2 }, { 1, 1 }) else AUFAB
		pe.LightEmission = if t.matt and not t.blass then 0 else 0.8
		pe.LightInfluence = 0
		pe.Brightness = t.hell or 1.5
		pe.Rate = t.rate / anzahl
		pe.Lifetime = NumberRange.new(t.zeit * 0.7, t.zeit * 1.2)
		pe.Speed = NumberRange.new(t.tempo * h * 0.5, t.tempo * h)
		pe.SpreadAngle = Vector2.new(180, 180)
		pe.Acceleration = Vector3.new(0, (t.fall or 0) * h, 0)
		pe.Rotation = if t.bild == STERN or t.bild == GOLDSTERN then NumberRange.new(-10, 10) else NumberRange.new(0, 360)
		pe.ZOffset = 0.5 * h
		if t.blaetter then
			pe.FlipbookLayout, pe.FlipbookMode, pe.FlipbookStartRandom = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.Random, true
			pe.FlipbookFramerate = NumberRange.new(1)
		end
		pe.LockedToPart = t.blaetter == true
		pe.Parent = orte[k] or wo
	end end
	if LICHT[name] then
		local l = Instance.new("PointLight")
		l.Name, l.Color, l.Range, l.Brightness, l.Shadows = "MutLicht", LICHT[name], math.clamp(h * 1.2, 6, 24), 1.1, false
		l.Parent = wo
	end
end

-- Fertig skaliertes Tier (TierModelle.bauen) mutieren: Palette tauschen, Effekte anhaengen
function M.anwenden(m, artId, name)
	local Bilder = script.Parent.MutationsBilder
	local id = require(Bilder)[artId]
	id = id and id[name]
	local vorlage = name == "Regenbogen" and Bilder:FindFirstChild(artId) -- SurfaceAppearance: ihr Bild laesst sich nur in Studio setzen, darum fertige Vorlagen
	for _, p in m:GetDescendants() do
		if p:IsA("MeshPart") then
			if vorlage then
				p.TextureID = ""
				vorlage:Clone().Parent = p
			elseif id and name ~= "Regenbogen" then
				p.TextureID = "rbxassetid://" .. id
				if name == "Gold" and p.Material ~= Enum.Material.Neon then p.Reflectance = 0.12 end
			end
		end
	end
	if vorlage then
		local teile = M.regenbogenTeile(m)
		for _, t in teile do t.p:SetAttribute("MutLage", t.w) end
		M.regenbogen(teile, 0)
		game:GetService("CollectionService"):AddTag(m, "Regenbogen") -- MutationsFarben.client.lua laesst die Farben wandern
	end
	M.effekte(m, name)
	m:SetAttribute("Mutation", name)
end

-- Regenbogen: Farbe jedes Teils nach seiner Lage im Tier; versatz 0..1 laesst die Farben wandern. teile = M.regenbogenTeile(m)
function M.regenbogenTeile(m)
	local pivot, g, teile = m:GetPivot(), m:GetExtentsSize(), {}
	for _, p in m:GetDescendants() do
		local s = p:IsA("MeshPart") and p:FindFirstChildOfClass("SurfaceAppearance")
		if s then
			local q = pivot:PointToObjectSpace(p.Position)
			table.insert(teile, { p = p, s = s, w = p:GetAttribute("MutLage") or q.Y / g.Y * 0.9 + q.Z / g.Z * 0.5 + q.X / g.X * 0.15 })
		end
	end
	return teile
end
function M.regenbogen(teile, versatz)
	for _, t in teile do
		if not t.s.Parent then continue end -- Schattenriss der Enthuellung
		local w = t.w + versatz
		t.s.Color = Color3.fromHSV(w % 1, 0.82, 1)
		t.p.Color = Color3.fromHSV((w + 0.4) % 1, 0.45, 1)
	end
end
return M
