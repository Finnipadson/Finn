-- Bubble Safari: FlugTon (ModuleScript). 3D-Toene, die mit der Blase mitfliegen: ein nahtloser Dauerton je Blase und kurze Einzeltoene. Erzeugt mit UI/flugton.py (Zeitfenster dort und hier gleich).
local RS = script.Parent
local F = require(RS:WaitForChild("FlugDaten"))
local T = {}
T.__index = T
T.SCHLEIFEN = "rbxassetid://120859936446745"
T.EINZEL = "rbxassetid://116650852451329"
T.ABSCHUSS = "rbxassetid://84975882088472" -- UI/abschusston.py: Spannung und Abschuss je Blase, Impulse, dahinter der Wind als Schleife
local LAENGE = 8 -- je Schleife 8 s, davor und danach 0.5 s Rand
local SCHLEIFE = { normal = 0, overcharge = 1, tornado = 2, cosmic = 3, divine = 4 }
local PLATZ = 2.5 -- je Einzelton
local EINZEL = { plopp = 0, landen = 1, platzen = 2, blitz = 3, stoss = 4, knall = 5, ring = 6, blub = 7, nova = 8, schnuppe = 9, schlag = 10, glocke = 11, pop = 12, reissen = 13 }
local PLATZ2 = 4 -- je Ton in ABSCHUSS
local GROSS = { spann_normal = 0, los_normal = 1, spann_overcharge = 2, los_overcharge = 3, spann_tornado = 4, los_tornado = 5, spann_cosmic = 6, los_cosmic = 7, spann_divine = 8, los_divine = 9, ueberschall = 10, warp = 11, burst = 12, wirbel = 13 }
local WIND = 14 * PLATZ2 + 0.5

-- Eigene Blase ohne Richtung (sonst liegt der Ton im Kopfhoerer ganz auf einem Ohr), fremde fliegen raeumlich mit
local function ort(r) return if r.eigen then game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui") else r.nabe end

function T.neu(r)
	local self = setmetatable({ r = r, laut = 0, stimmen = {}, nr = 0 }, T)
	local ab = SCHLEIFE[r.art] * (LAENGE + 1) + 0.5
	local s = Instance.new("Sound")
	s.Name, s.SoundId, s.Looped, s.Volume = "Flugton", T.SCHLEIFEN, true, 0
	s.PlaybackRegionsEnabled, s.PlaybackRegion, s.LoopRegion = true, NumberRange.new(ab, ab + LAENGE), NumberRange.new(ab, ab + LAENGE)
	s.RollOffMode, s.RollOffMinDistance, s.RollOffMaxDistance = Enum.RollOffMode.InverseTapered, 32, 260
	s.Parent = ort(r)
	self.dauer = s
	local w = s:Clone() -- Fahrtwind: lauter und hoeher mit dem Tempo
	w.Name, w.SoundId = "Wind", T.ABSCHUSS
	w.PlaybackRegion, w.LoopRegion = NumberRange.new(WIND, WIND + LAENGE), NumberRange.new(WIND, WIND + LAENGE)
	w.Parent = ort(r)
	self.wind, self.windLaut = w, 0
	return self
end
function T:los() -- beim Abloesen; blendet unter die ausklingende Pustespur
	self.an = true
	if self.r.lod <= 3 then
		self.dauer:Play()
		self.wind:Play()
	end
end
function T:bild(dt)
	local r = self.r
	if not self.an then return end
	local soll = if r.gelandet or r.lod > 3 then 0 else F[r.art].laut * (0.55 + 0.45 * math.min(1, r.mass)) * r.kraft
	self.laut += (soll - self.laut) * math.min(1, dt * (if soll < self.laut then 7 else 4))
	if self.laut < 0.004 then self.laut = 0 end
	local s = self.dauer
	if self.laut > 0 and not s.IsPlaying and r.lod <= 3 then s:Play() end
	s.Volume = self.laut
	s.PlaybackSpeed = 0.92 + 0.16 * math.min(1, r.mass) + 0.06 * r.entladung - 0.05 * r.laden
	local m = math.min(1, r.mass)
	local wsoll = if r.gelandet or r.lod > 2 then 0 else 0.34 * m ^ 1.6 * r.kraft * (1 - 0.6 * r.laden) * (1 + 0.5 * r.entladung)
	self.windLaut += (wsoll - self.windLaut) * math.min(1, dt * 6)
	self.wind.Volume = self.windLaut
	self.wind.PlaybackSpeed = 0.75 + 0.4 * m + 0.2 * r.entladung
	if r.gelandet and self.laut == 0 and s.IsPlaying then
		s:Stop()
		self.wind:Stop()
	end
end
function T:still() return self.laut <= 0.01 end
function T:spiel(name, laut, tempo)
	local r = self.r
	if r.lod > 2 or not r.nabe then return end
	local gross = GROSS[name]
	local platz = name
	if not gross then
		self.nr = self.nr % 5 + 1
		platz = self.nr
	end
	local s = self.stimmen[platz] -- grosse Toene haben eine eigene Stimme und werden nie abgeschnitten
	if not s then
		s = Instance.new("Sound")
		s.Name, s.SoundId, s.PlaybackRegionsEnabled = "Einzelton", if gross then T.ABSCHUSS else T.EINZEL, true
		s.RollOffMode, s.RollOffMinDistance, s.RollOffMaxDistance = Enum.RollOffMode.InverseTapered, 32, 260
		s.Parent = ort(r)
		self.stimmen[platz] = s
	end
	s:Stop()
	local lang = if gross then PLATZ2 else PLATZ
	local ab = (gross or EINZEL[name]) * lang
	s.PlaybackRegion = NumberRange.new(ab, ab + lang - 0.1)
	s.Volume, s.PlaybackSpeed = laut * (if r.eigen then 1 else 0.7), (tempo or 1) * (if gross then 1 else 0.96 + 0.08 * math.random())
	s:Play()
end
function T:weg()
	self.dauer:Destroy()
	self.wind:Destroy()
	for _, s in self.stimmen do s:Destroy() end
	self.stimmen = {}
end
-- einmal beim Spielstart: Toene vorladen
function T.laden()
	local l = {}
	for i, id in { T.SCHLEIFEN, T.EINZEL, T.ABSCHUSS } do
		l[i] = Instance.new("Sound")
		l[i].SoundId = id
	end
	pcall(function() game:GetService("ContentProvider"):PreloadAsync(l) end)
end

return T
