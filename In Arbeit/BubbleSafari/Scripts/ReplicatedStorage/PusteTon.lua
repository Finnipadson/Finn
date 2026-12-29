-- Bubble Safari: PusteTon (ModuleScript). Toene beim normalen Pusten: Einatmen + Aufpusten, Glocke bei x3 (PERFEKT), grosser Klang bei x5 (MAX), Fanfare + Konfetti beim MAX-Abschuss.
-- Eine Datei aus UI/pusteton.py, 6 Plaetze zu 6 s; die Zeiten darin passen zu ZEIT in PusteFigur.lua (immer gemeinsam aendern). Spezialblasen haben eigene Tonspuren.
local Lighting, Debris = game:GetService("Lighting"), game:GetService("Debris")
local M = {}
M.TON = "rbxassetid://101572605402353"
M.WUCHT = "rbxassetid://89692776950979" -- UI/pustewucht.py: Sog (Wind, Donner) und Knall fuer PERFEKT und MAX, 4 Plaetze zu 4,5 s
local WUCHT_NR = { sog_max = 0, knall_max = 1, sog_perfekt = 2, knall_perfekt = 3 }
local WUCHT_LAUT = { sog_max = 0.6, knall_max = 0.6, sog_perfekt = 0.45, knall_perfekt = 0.6 }
local PLATZ = 6
local PLATZ_NR = { schwach = 0, normal = 1, schnell = 2, max = 3, treffer = 4, jubel = 5 }
local LAUT = { schwach = 0.5, normal = 0.5, schnell = 0.5, max = 0.6, treffer = 0.5, jubel = 0.6 }
local FREMD = 0.45 -- Mitspieler leiser

-- Fertige Stimmen, einmal angelegt: ein neu erzeugter Ton startet hoerbar zu spaet (gemessen ~0,5 s).
-- Eigene Toene liegen im PlayerGui (ohne Entfernung): die Kamera fliegt beim Abschuss sofort weg. Die der Mitspieler haengen an deren Figur.
local eigene
local function stimme(ort, art, eigen)
	local name = "Pusteton_" .. art
	local s = ort:FindFirstChild(name)
	if s then return s end
	s = Instance.new("Sound")
	s.Name, s.SoundId, s.PlaybackRegionsEnabled = name, if art == "sog" or art == "knall" then M.WUCHT else M.TON, true
	if not eigen then s.RollOffMode, s.RollOffMinDistance, s.RollOffMaxDistance = Enum.RollOffMode.InverseTapered, 14, 110 end
	s.Parent = ort
	return s
end
local function spiel(figur, name, eigen)
	local s = stimme(if eigen then eigene else figur.hrp, if name == "treffer" or name == "jubel" then name else "spur", eigen)
	s:Stop()
	local ab = PLATZ_NR[name] * PLATZ
	s.PlaybackRegion = NumberRange.new(ab, ab + PLATZ - 0.1)
	s.Volume = LAUT[name] * (if eigen then 1 else FREMD)
	s:Play()
end
local function wucht(figur, name, eigen, lauter)
	local s = stimme(if eigen then eigene else figur.hrp, string.split(name, "_")[1], eigen)
	s:Stop()
	local ab = WUCHT_NR[name] * 4.5
	s.PlaybackRegion = NumberRange.new(ab, ab + 4.4)
	s.Volume = WUCHT_LAUT[name] * (if eigen then 1 else FREMD) * (lauter or 1)
	s:Play()
end
function M.bereit(figur) -- Mitspieler tritt auf die Linie: Stimmen schon anlegen
	for _, a in { "spur", "treffer", "jubel", "sog", "knall" } do stimme(figur.hrp, a, false) end
end
function M.laden() -- eigener Spieler, einmal beim Spielstart
	if eigene then return end
	eigene = Instance.new("ScreenGui")
	eigene.Name, eigene.ResetOnSpawn = "PusteToene", false
	eigene.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
	local l = {}
	for _, a in { "spur", "treffer", "jubel", "sog", "knall" } do table.insert(l, stimme(eigene, a, true)) end
	pcall(function() game:GetService("ContentProvider"):PreloadAsync(l) end)
end

-- figur = PusteFigur, zone = Trefferzone, lauf = Rueckgabe von figur:spielen(); eigen = eigener Spieler
function M.pusten(figur, zone, lauf, eigen)
	local hrp = figur.hrp
	if eigen and not eigene then M.laden() end
	if not PLATZ_NR[lauf.art] or not hrp.Parent then return end
	spiel(figur, lauf.art, eigen)
	if zone == "perfekt" then spiel(figur, "treffer", eigen) end
	if zone == "max" or zone == "perfekt" then
		if eigen and lauf.art ~= "schnell" then wucht(figur, "sog_" .. zone, true) end
		task.delay(math.max(0, lauf.start + lauf.abschuss - os.clock()), function()
			if hrp.Parent and figur.lauf == lauf then wucht(figur, "knall_" .. zone, eigen, if lauf.art == "schnell" then 0.7 else 1) end
		end)
	end
	if zone ~= "max" then return end
	if eigen then -- Musik leiser, solange dieser neutrale Effekt da ist (Musik.client.lua, LEISER)
		local e = Instance.new("ColorCorrectionEffect")
		e.Name, e.Enabled, e.Parent = "TrefferFarbe", false, Lighting
		Debris:AddItem(e, lauf.abschuss + 2)
	end
	task.delay(math.max(0, lauf.start + lauf.abschuss - os.clock()), function()
		if hrp.Parent and figur.lauf == lauf then spiel(figur, "jubel", eigen) end
	end)
end

return M
