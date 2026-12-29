-- Bubble Safari: PetRevealSound (ModuleScript). Alle Toene der Enthuellung aus einer Datei (UI/enthuellungston.py), jeder Ton ein Platz von 5 s, dahinter die geheimnisvolle Umgebung als Schleife.
-- Nur beim eigenen Spieler, nicht im Raum. Hoechstens 8 Stimmen gleichzeitig, wichtige Toene verdraengen leise. Kleine Tiere klingen hoeher, grosse tiefer.
local SoundService = game:GetService("SoundService")
local K = require(script.Parent:WaitForChild("PetRevealConfig"))
local T = {}
T.__index = T
T.ID = "rbxassetid://77090328491336"
local PLATZ, NR = 5, {}
for i, n in string.split("beule dehnen herz pop popgross lande_klein lande_gross schritt wusch portal glas spann3 spann4 spann5 puls lohn1 lohn2 lohn3 lohn4 lohn5 lohn6 fiep ruf vogel bruell zauber tick stempel karte augen", " ") do NR[n] = i - 1 end
-- Toene der eigenen Anfaenge (UI/szenenton.py): je Szene eine Datei, gleiche Plaetze
T.SZENEN = { Dimensionsbruch = { id = "rbxassetid://70438234845008", namen = { "flirr", "knack1", "knack2", "knack3", "aufriss", "auge", "sog", "tunnel", "loch", "schritt", "hieb", "bruch", "einschlag", "zu" } },
	Goetter = { id = "rbxassetid://74145498918649", namen = { "saeule", "zeichen", "laden", "strahl", "chor", "tor", "pauke", "fluegel", "sturz", "einschlag", "grollen", "klopf", "aufbruch", "herz", "donner" } },
	Meteor = { id = "rbxassetid://121835298465296", namen = { "feder", "start", "wolke", "stille", "riese", "riss", "auge", "herz", "sog", "zuendung", "ritt", "pfeifen", "einschlag", "knack", "ausbruch", "glut", "stampf" } },
	Zeit = { id = "rbxassetid://118378318245916", namen = { "wabern", "platzen", "tock", "stille", "vorbei", "auge", "eintauchen", "unterwasser", "herz", "tick", "schlund", "rueckwaerts", "glanz", "welle", "regen", "stampf" } },
	Kueken = { id = "rbxassetid://93452031899035", namen = { "wackeln", "plopp", "plumps", "tadaa", "grille", "klack", "berg", "donner", "knurr", "schluck", "panik", "sprung", "pfeifen", "schirm", "einschlag", "patsch", "quietsch" } } }
local SCHLEIFE = 30 * PLATZ + 0.5

local function ton(eltern, id)
	local s = Instance.new("Sound")
	s.SoundId, s.PlaybackRegionsEnabled, s.Volume = id, true, 0
	s.Parent = eltern
	return s
end
function T.neu(c)
	local s = setmetatable({ c = c, stimmen = {}, tempo = 1, gesamt = 1, leise = 0 }, T)
	s.ordner = Instance.new("Folder")
	s.ordner.Name, s.ordner.Parent = "EnthuellungsTon", SoundService
	s.atmo = ton(s.ordner, T.ID)
	s.atmo.Looped, s.atmo.PlaybackRegion, s.atmo.LoopRegion = true, NumberRange.new(SCHLEIFE, SCHLEIFE + 8), NumberRange.new(SCHLEIFE, SCHLEIFE + 8)
	s.atmo:Play()
	return s
end
function T:szenenton(szene, name, laut, wichtig, hoch)
	local z = T.SZENEN[szene]
	local nr = z and table.find(z.namen, name)
	if nr then return self:spiel(name, laut, hoch or 1, wichtig, z.id, nr - 1) end
end
function T:spiel(name, laut, hoch, wichtig, id, nr) -- id, nr: andere Datei und Platz darin
	if self.schnell and not wichtig then return end -- beim Vorspulen nur die Hauptmomente
	id = id or T.ID
	local frei
	for _, v in self.stimmen do if not v.s.IsPlaying and v.s.SoundId == id then frei = v break end end
	if not frei then
		if #self.stimmen < 8 then
			frei = { s = ton(self.ordner, id) }
			table.insert(self.stimmen, frei)
		else
			for _, v in self.stimmen do if not frei or v.laut < frei.laut then frei = v end end
			if frei.laut > laut and not wichtig then return end
		end
	end
	local ab = (nr or NR[name]) * PLATZ
	local s = frei.s
	s:Stop()
	if s.SoundId ~= id then s.SoundId = id end
	s.PlaybackRegion = NumberRange.new(ab, ab + PLATZ - 0.12)
	frei.laut, frei.hoch, frei.name, frei.weg = laut, hoch or 1, name, nil
	s.Volume, s.PlaybackSpeed = laut * self.gesamt, frei.hoch
	s:Play()
	return frei
end
function T:laut(art, hoehe, st) -- der Ruf des Tiers
	self:spiel(K.LAUT[art] or "ruf", 0.6 + 0.05 * st, math.clamp(1.3 - 0.27 * math.log(math.max(1.5, hoehe) / 4), 0.85, 1.4), true)
end
function T:ausblenden(name) for _, v in self.stimmen do if v.name == name then v.weg = 1 end end end
-- atmo 0..1 = Lautstaerke der Umgebung, tempo = Zeitlupe (Toene werden mit langsamer)
function T:bild(dt, atmo, tempo)
	self.leise += (atmo - self.leise) * math.min(1, dt * 5)
	self.atmo.Volume = 0.55 * self.leise * self.gesamt
	self.atmo.PlaybackSpeed = 0.9 + 0.1 * tempo
	for _, v in self.stimmen do
		if v.weg then
			v.weg -= dt * 5
			if v.weg <= 0 then v.weg = nil v.s:Stop() else v.s.Volume = v.laut * v.weg * self.gesamt end
		end
		local z = v.hoch * (0.8 + 0.2 * tempo)
		if v.s.IsPlaying and math.abs(v.s.PlaybackSpeed - z) > 0.01 then v.s.PlaybackSpeed = z end
	end
end
function T:weg() -- klingt kurz aus, dann ist alles weg
	local o, alle = self.ordner, {}
	for _, s in o:GetChildren() do alle[s] = s.Volume end
	task.spawn(function()
		for i = 1, 12 do
			task.wait(0.03)
			for s, v in alle do s.Volume = v * (1 - i / 12) end
		end
		o:Destroy()
	end)
end
return T
