-- Bubble Safari: FlugTon (ModuleScript). 3D-Toene, die mit der Blase mitfliegen: ein nahtloser Dauerton je Blase und kurze Einzeltoene. Erzeugt mit UI/flugton.py (Zeitfenster dort und hier gleich).
local RS = script.Parent
local F = require(RS:WaitForChild("FlugDaten"))
local T = {}
T.__index = T
T.SCHLEIFEN = "rbxassetid://120859936446745"
T.EINZEL = "rbxassetid://116650852451329"
local LAENGE = 8 -- je Schleife 8 s, davor und danach 0.5 s Rand
local SCHLEIFE = { normal = 0, overcharge = 1, tornado = 2, cosmic = 3, divine = 4 }
local PLATZ = 2.5 -- je Einzelton
local EINZEL = { plopp = 0, landen = 1, platzen = 2, blitz = 3, stoss = 4, knall = 5, ring = 6, blub = 7, nova = 8, schnuppe = 9, schlag = 10, glocke = 11, pop = 12, reissen = 13 }

function T.neu(r)
	local self = setmetatable({ r = r, laut = 0, stimmen = {}, nr = 0 }, T)
	local ab = SCHLEIFE[r.art] * (LAENGE + 1) + 0.5
	local s = Instance.new("Sound")
	s.Name, s.SoundId, s.Looped, s.Volume = "Flugton", T.SCHLEIFEN, true, 0
	s.PlaybackRegionsEnabled, s.PlaybackRegion, s.LoopRegion = true, NumberRange.new(ab, ab + LAENGE), NumberRange.new(ab, ab + LAENGE)
	s.RollOffMode, s.RollOffMinDistance, s.RollOffMaxDistance = Enum.RollOffMode.InverseTapered, 32, 260
	s.Parent = r.nabe
	self.dauer = s
	return self
end
function T:los() -- beim Abloesen; blendet unter die ausklingende Pustespur
	self.an = true
	if self.r.lod <= 3 then self.dauer:Play() end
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
	s.PlaybackSpeed = 0.92 + 0.16 * math.min(1, r.mass)
	if r.gelandet and self.laut == 0 and s.IsPlaying then s:Stop() end
end
function T:still() return self.laut <= 0.01 end
function T:spiel(name, laut, tempo)
	local r = self.r
	if r.lod > 2 or not r.nabe then return end
	self.nr = self.nr % 5 + 1
	local s = self.stimmen[self.nr]
	if not s then
		s = Instance.new("Sound")
		s.Name, s.SoundId, s.PlaybackRegionsEnabled = "Einzelton", T.EINZEL, true
		s.RollOffMode, s.RollOffMinDistance, s.RollOffMaxDistance = Enum.RollOffMode.InverseTapered, 32, 260
		s.Parent = r.nabe
		self.stimmen[self.nr] = s
	end
	s:Stop()
	local ab = EINZEL[name] * PLATZ
	s.PlaybackRegion = NumberRange.new(ab, ab + PLATZ - 0.15)
	s.Volume, s.PlaybackSpeed = laut * (if r.eigen then 1 else 0.7), (tempo or 1) * (0.96 + 0.08 * math.random())
	s:Play()
end
function T:weg()
	self.dauer:Destroy()
	for _, s in self.stimmen do s:Destroy() end
	self.stimmen = {}
end
-- einmal beim Spielstart: Toene vorladen
function T.laden()
	local a, b = Instance.new("Sound"), Instance.new("Sound")
	a.SoundId, b.SoundId = T.SCHLEIFEN, T.EINZEL
	pcall(function() game:GetService("ContentProvider"):PreloadAsync({ a, b }) end)
end

return T
