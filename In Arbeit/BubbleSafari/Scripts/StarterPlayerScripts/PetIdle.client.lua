-- Bubble Safari: lebendige Bewegung der Blender-Pets im Gehege und in der Tierschau (nur lokal).
-- Modelle mit Tag "PetIdle" (TierModelle.bauen) haben MeshParts mit Attribut "Glied" (Body, Head, Neck, Jaw, Tail, EarL, WingR ...)
-- und am Model die Drehpunkte J_<Glied> (Modellraum bei Skala 1, Boden-Mitte = 0) + Eltern E_<Glied>.
-- Aufbau je Tier und Bild:
--   1. Tempo aus der Bewegung des Models (Client.client.lua laesst die Tiere wandern) -> Gangart mit Schritten nach zurueckgelegtem Weg
--   2. Im Stand: atmen, Gewicht verlagern, umsehen (auch zum Spieler), blinzeln, Ohren zucken, dazu zufaellige Gesten
--   3. Fuesse bleiben am Boden: jedes Bein zeigt von der Huefte (bewegt sich mit dem Rumpf) zu seinem Fusspunkt
--   4. Kopf, Ohren und Schwanz haengen an Federn und schwingen nach
-- Modellraum: vorne = -Z, oben = +Y. Nicken + = nach oben, Gieren + = nach links (-X), seite = +1/-1 je nach X des Drehpunkts.
local CS = game:GetService("CollectionService")
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local K = require(RS:WaitForChild("PetRevealConfig"))
local LID = require(RS:WaitForChild("PetAnimationController")).LID
local cam = workspace.CurrentCamera
local rng = Random.new()
local STUDIO = RunService:IsStudio()

local WEITE = 150 -- nur Pets in dieser Entfernung animieren
local WEITE_VOLL = 80 -- dahinter nur jedes zweite Bild
local WEITE_AUGEN = 60 -- Blinzeln nur in der Naehe
local rad, sin, cos, pi, max, min, abs, clamp = math.rad, math.sin, math.cos, math.pi, math.max, math.min, math.abs, math.clamp
local V, CF, W = Vector3.new, CFrame.new, CFrame.Angles

-- Gangart: nichts angegeben = laufen (4 Beine) oder watscheln (2 Beine)
local GANG = { Wiesenhase = "huepf", Seerosenfrosch = "huepf", Fliegenpilzkroete = "huepf", Robbe = "robbe", Nebelschlange = "schlange", Flammenschlange = "schlange", Riesenaal = "schlange", Voidwurm = "schlange", Krake = "kriech" }
local SITZT = { Wiesenhase = true, Pusteblumenfuchs = true, Fennek = true, Polarfuchs = true, Karakal = true, Sphinxkatze = true, Schneeleopard = true, Kristallwolf = true, Feuerwolf = true, Mumienschakal = true, Schattenkatze = true }
local MAENNCHEN = { Wiesenhase = true, Moosmaus = true, Kristallmaus = true, Pilzhutwaschbaer = true, Nebelotter = true }
local WEDELT = { Pusteblumenfuchs = true, Fennek = true, Polarfuchs = true, Kristallwolf = true, Bluetenlamm = true, Feuerwolf = true }
-- eigene Gesten einzelner Arten (doppelt = haeufiger)
local EIGEN = {
	Lavasalamander = { "liegestuetz", "liegestuetz", "liegestuetz" }, Magmakaefer = { "zangen", "zangen", "zangen" }, Flammenschlange = { "zischen", "zischen", "zischen" }, Feuerwolf = { "heulen", "heulen", "bruellen" },
	Magmaraptor = { "bruellen", "bruellen", "pirschen", "pirschen" }, Obsidiannashorn = { "stampfen", "stampfen", "hornstoss", "hornstoss" }, Phoenix = { "schwingen", "schwingen", "schwingen" },
	Kuerbisfledermaus = { "kichern", "kichern", "salto", "salto" }, Laternenratte = { "schwenken", "schwenken", "schwenken" }, Geistereule = { "kopfdrehen", "kopfdrehen", "kopfdrehen" }, Schattenwolf = { "heulen", "heulen", "pirschen", "schnappen", "schnappen" },
	Fluchbaumbaer = { "trommeln", "trommeln", "schmettern", "schmettern" }, Geisterpferd = { "aufbaeumen", "aufbaeumen", "aufbaeumen", "maehneWerfen" }, Skeletthirsch = { "beschwoeren", "beschwoeren", "hornstoss", "stampfen" },
	Sturmfalke = { "sturzflug", "sturzflug", "spaehen", "spaehen" }, Blitzigel = { "aufladen", "aufladen", "aufladen" }, Donnerwidder = { "rammen", "rammen", "rammen", "stampfen" }, Blitzpanther = { "anspringen", "anspringen", "pirschen", "bruellen" },
	Sturmstier = { "hoernerschwung", "hoernerschwung", "stampfen", "stampfen", "hornstoss" }, Donnerdrache = { "doppelbruellen", "doppelbruellen", "zanken", "zanken", "zanken" }, Wolkengreif = { "thronen", "thronen", "schwingen", "spaehen" },
	Lebkuchenaffe = { "affentanz", "affentanz", "brusttrommeln", "brusttrommeln" }, Geschenkmimik = { "zuschnappen", "zuschnappen", "schlecken", "schlecken", "verstecken", "verstecken" }, Krampusziege = { "glockenschlag", "glockenschlag", "rammen", "aufbaeumen" },
	Zuckersaebelzahn = { "anspringen", "anspringen", "pirschen", "bruellen", "bruellen" }, Frostmammut = { "troeten", "troeten", "troeten", "hoernerschwung", "stampfen" }, Frostzerberus = { "dreibruellen", "dreibruellen", "dreizank", "dreizank", "stampfen" },
	Leuchtkrabbe = { "winken", "winken", "scherentanz", "scherentanz", "zangen" }, Stachelkugelfisch = { "aufpusten", "aufpusten", "aufpusten", "pirouette" }, Korallenschildkroete = { "einziehen", "einziehen", "einziehen", "aufbluehen", "aufbluehen" },
	Riesenaal = { "stromschlag", "stromschlag", "stromschlag", "zischen", "zischen" }, Seedrache = { "pirouette", "pirouette", "wogen", "wogen", "bruellen" }, Panzerhai = { "haiangriff", "haiangriff", "haiangriff", "bruellen", "schnappen" },
	Steinskarabaeus = { "kugelrollen", "kugelrollen", "panzerglanz", "panzerglanz", "zangen" }, Tempelaffe = { "affentanz", "affentanz", "brusttrommeln", "bodenschlag", "bodenschlag" }, Mumienschakal = { "auferstehen", "auferstehen", "wache", "wache", "heulen" },
	Gargoyle = { "versteinern", "versteinern", "versteinern", "bruellen", "schwingen" }, Skelettschlachtross = { "geisterritt", "geisterritt", "knochenklappern", "knochenklappern", "maehneWerfen" }, Steinwaechtertitan = { "erwachen", "erwachen", "schmettern", "schmettern", "trommeln" },
	Kettensteinloewe = { "kettenreissen", "kettenreissen", "kettenreissen", "tatzenhieb", "tatzenhieb", "bruellen" },
	Schattenkatze = { "schattensprung", "schattensprung", "schattensprung", "pirschen", "bruellen" }, Rissrochen = { "fassrolle", "fassrolle", "wogen", "wogen", "pirouette" }, Vielaugenspinne = { "drohen", "drohen", "netzweben", "netzweben", "zangen" },
	Voidwurm = { "abtauchen", "abtauchen", "abtauchen", "zischen", "zischen" }, Voidhirsch = { "sternenruf", "sternenruf", "beschwoeren", "maehneWerfen" }, Sternenfresserwal = { "sternefressen", "sternefressen", "walsprung", "walsprung", "walgesang" },
	Voidbehemoth = { "schwarzesloch", "schwarzesloch", "schwarzesloch", "bodenschlag", "bruellen" },
	Krake = { "tentakelsturm", "tentakelsturm", "umklammern", "umklammern", "tentakeltanz", "tentakeltanz" },
}

local FLACKERT = { Kuerbisfledermaus = true, Laternenratte = true, Geistereule = true, Fluchbaumbaer = true, Geisterpferd = true, Skeletthirsch = true, Blitzigel = true, Donnerwidder = true, Blitzpanther = true, Sturmstier = true, Donnerdrache = true, Wolkengreif = true, Krampusziege = true, Zuckersaebelzahn = true, Frostmammut = true, Frostzerberus = true, Leuchtkrabbe = true, Stachelkugelfisch = true, Korallenschildkroete = true, Riesenaal = true, Seedrache = true, Krake = true, Steinskarabaeus = true, Mumienschakal = true, Skelettschlachtross = true, Steinwaechtertitan = true, Kettensteinloewe = true, Schattenkatze = true, Rissrochen = true, Vielaugenspinne = true, Voidwurm = true, Voidhirsch = true, Sternenfresserwal = true, Voidbehemoth = true } -- Licht flackert, bei Gesten heller
local lider = Instance.new("Folder")
lider.Name = "PetLider"
lider.Parent = workspace

local daten = {} -- [model] = Zustand
local bild = 0

local function weich(x) x = clamp(x, 0, 1) return x * x * (3 - 2 * x) end
local function huelle(u, a) return weich(min(u, 1 - u) / a) end -- 0 -> 1 -> 0
local function feder(s, ziel, k, c, dt)
	s.v += (k * (ziel - s.x) - c * s.v) * dt
	s.x += s.v * dt
	return s.x
end
local function neueFeder() return { x = 0, v = 0 } end

-- ---------- Gesten: u = Fortschritt 0..1, P = Haltung (wird addiert), g = Zustand der Geste ----------
local GESTE = {}
GESTE.schnuppern = { 2.6, 4.2, function(u, P, g, t)
	local e = huelle(u, 0.22)
	P.nick -= 5 * e
	P.kn -= (24 + 3 * sin(t * 13) * (0.5 + 0.5 * sin(t * 2.3))) * e
	P.kg += 10 * sin(u * 5) * e * g.s
end }
GESTE.picken = { 1.8, 2.8, function(u, P)
	local e = huelle(u, 0.2)
	local hack = max(0, sin(u * pi * 6)) ^ 3
	P.nick -= (7 + 4 * hack) * e
	P.kn -= (20 + 16 * hack) * e
end }
GESTE.schuetteln = { 0.9, 1.2, function(u, P, _, t)
	local e = sin(pi * u) ^ 0.7
	local s = sin(t * 34)
	P.roll += 5 * s * e
	P.kr -= 11 * sin(t * 34 - 0.9) * e
	P.kn -= 6 * e
	P.schw += 16 * sin(t * 34 - 1.8) * e
	P.ohr += 12 * abs(s) * e
	P.lid = max(P.lid, e)
	P.schlag += 10 * s * e
end }
GESTE.scharren = { 1.8, 2.6, function(u, P, g)
	local e = huelle(u, 0.15)
	local z = (u * 3) % 1
	P.pfote, P.pfoteZ, P.pfoteY = g.s, (if z < 0.45 then -weich(z / 0.45) else -1 + 2 * weich((z - 0.45) / 0.55)) * e, (if z < 0.45 then sin(pi * z / 0.45) else 0.06) * e
	P.roll -= 2.5 * g.s * e
	P.kn -= 14 * e
end }
GESTE.strecken = { 2.6, 3.4, function(u, P)
	local e = huelle(u, 0.32)
	P.nick -= 11 * e
	P.y -= 0.02 * e
	P.vor += -0.05 * e
	P.kn += 16 * e
	P.maul += 14 * e * max(0, sin(pi * u)) ^ 2
	P.schwH += 18 * e
	P.lid = max(P.lid, 0.9 * e)
	P.ohr += 10 * e
end }
GESTE.schief = { 1.8, 3, function(u, P, g)
	local e = huelle(u, 0.14)
	P.kr += 17 * e * g.s
	P.kg += 6 * e * g.s
	P.kn += 3 * e
	P.ohr -= 5 * e
end }
GESTE.gaehnen = { 2.2, 2.8, function(u, P)
	local e = sin(pi * u) ^ 1.6
	P.kn += 15 * e
	P.maul += 24 * e
	P.lid = max(P.lid, min(1, 1.5 * e))
	P.ohr += 9 * e
	P.y += 0.012 * e
end }
GESTE.umsehen = { 2.8, 4, function(u, P, g)
	local e = huelle(u, 0.2)
	P.gier += 9 * e * g.s
	P.kg += 34 * e * g.s
	P.kn += 5 * e
	P.ohr -= 6 * e
end }
GESTE.fluegel = { 1.6, 2.4, function(u, P)
	local e = huelle(u, 0.2)
	P.flug += 14 * e
	P.schlag += 20 * sin(u * pi * 9) * e
	P.y += 0.02 * abs(sin(u * pi * 4.5)) * e
	P.nick += 5 * e
	P.kn += 5 * e
end }
GESTE.freude = { 1.0, 1.3, function(u, P)
	local n = (u * 2) % 1
	local a = clamp((n - 0.25) / 0.55, 0, 1)
	P.luft += 0.11 * 4 * a * (1 - a)
	P.y -= 0.03 * sin(pi * clamp(n / 0.25, 0, 1)) + 0.03 * sin(pi * clamp((n - 0.8) / 0.2, 0, 1))
	P.nick += 7 * sin(2 * pi * a)
	P.kn += 6 * sin(pi * u)
	P.schlag += 16 * sin(pi * a)
	P.ohr += 12 * sin(pi * a)
end }
GESTE.sitzen = { 6, 10, function(u, P)
	local e = huelle(u, 0.09)
	P.sitz += 17 * e
	P.kn += 3 * e
end }
GESTE.maennchen = { 2.6, 4, function(u, P, g)
	local e = huelle(u, 0.16)
	P.hoch += 32 * e
	P.frei += e
	P.kg += 22 * sin(u * 8) * e * g.s
	P.ohr -= 6 * e
end }

-- Vulkan-Tiere
GESTE.liegestuetz = { 2, 2.8, function(u, P) -- Echsen drohen mit Liegestuetzen
	local e = huelle(u, 0.18)
	local s = abs(sin(u * pi * 4))
	P.y += 0.05 * s * e
	P.nick += (3 + 5 * s) * e
	P.kn += 8 * e
	P.schwH += 8 * e
end }
GESTE.zangen = { 1.8, 2.6, function(u, P, g)
	local e = huelle(u, 0.2)
	P.zange += (10 + 20 * sin(u * pi * 10)) * e
	P.nick += 5 * e
	P.kn += 5 * e
	P.kg += 8 * sin(u * 6) * e * g.s
end }
GESTE.zischen = { 2.2, 3, function(u, P, _, t) -- zurueckziehen, vorschnellen, zurueck
	local zieh = weich(u / 0.45) * (1 - weich((u - 0.5) / 0.07))
	local stoss = weich((u - 0.5) / 0.07) * (1 - weich((u - 0.66) / 0.34))
	P.hals += 11 * zieh - 19 * stoss
	P.kn += 4 * zieh + 7 * stoss
	P.kr += 1.5 * sin(t * 30) * zieh
	P.maul += 4 * zieh + 16 * stoss
	P.flamm += zieh + stoss
end }
GESTE.heulen = { 3, 4.2, function(u, P, g, t)
	local e = huelle(u, 0.24)
	P.kn += 34 * e
	P.kg += 6 * sin(u * 5) * e * g.s
	P.nick += 3 * e
	P.maul += (7 + 1.5 * sin(t * 17)) * e
	P.ohr += 14 * e
	P.lid = max(P.lid, 0.75 * e)
	P.flamm += 0.6 * e
end }
GESTE.bruellen = { 2.2, 3, function(u, P, g, t) -- Luft holen, dann losbruellen
	local hol = sin(pi * clamp(u / 0.36, 0, 1))
	local r = huelle(clamp((u - 0.26) / 0.74, 0, 1), 0.18)
	P.kn += -9 * hol + (13 + 1.6 * sin(t * 31)) * r
	P.nick += -3 * hol + 5 * r
	P.y -= 0.018 * hol
	P.vor += 0.02 * hol - 0.035 * r
	P.kg += 13 * sin(u * 7) * r * g.s
	P.maul += 17 * r
	P.schwH += 8 * r
	P.ohr += 10 * r
	P.flamm += r
end }
GESTE.pirschen = { 2.8, 4, function(u, P, g) -- ducken und mit vorgestrecktem Kopf spaehen
	local e = huelle(u, 0.2)
	P.y -= 0.035 * e
	P.nick -= 7 * e
	P.kz -= 0.03 * e
	P.kn += 6 * e
	P.kg += 26 * sin(u * 6.5) * e * g.s
	P.schw += 10 * sin(u * 9) * e
end }
GESTE.stampfen = { 2, 2.8, function(u, P, g)
	local e = huelle(u, 0.12)
	local z = (u * 3) % 1
	local hub = if z < 0.6 then sin(pi * 0.5 * z / 0.6) elseif z < 0.72 then 1 - (z - 0.6) / 0.12 else 0
	P.pfote, P.pfoteY = g.s, 1.1 * hub * e
	local schlag = if z >= 0.72 then sin(pi * (z - 0.72) / 0.28) else 0
	P.roll -= 2.4 * g.s * e
	P.y -= 0.014 * schlag * e
	P.nick -= 2 * schlag * e
	P.kn -= (10 + 5 * schlag) * e
end }
GESTE.hornstoss = { 2, 2.6, function(u, P, g)
	local zieh = weich(u / 0.4) * (1 - weich((u - 0.48) / 0.12))
	local stoss = weich((u - 0.48) / 0.12) * (1 - weich((u - 0.7) / 0.3))
	P.kn += -20 * zieh + 21 * stoss
	P.kr += 9 * stoss * g.s
	P.vor += 0.035 * zieh - 0.045 * stoss
	P.nick += -3 * zieh + 4 * stoss
	P.ohr += 10 * zieh
end }
GESTE.schwingen = { 3.2, 4, function(u, P) -- Phoenix: vier grosse Fluegelschlaege, hebt dabei kurz ab
	local e = huelle(u, 0.25)
	local f = u * pi * 8
	P.flug -= 13 * e
	P.schlag += 25 * sin(f) * e
	P.luft += (0.07 - 0.018 * sin(f + 0.6)) * e * e
	P.nick += 4 * e
	P.kn += 4 * e
	P.schwH += 6 * e
	P.flamm += e
end }

-- Gruselwald-Tiere
GESTE.kichern = { 1.8, 2.6, function(u, P, g) -- der Kuerbis schuettelt sich vor Lachen
	local e = huelle(u, 0.15)
	local s = sin(u * pi * 16)
	P.y += 0.035 * abs(s) * e
	P.roll += (5 * s + 7 * g.s) * e
	P.nick += (8 + 3 * s) * e
	P.schlag += 9 * s * e
	P.ohr += 10 * abs(s) * e
	P.lid = max(P.lid, 0.5 * e)
	P.flamm += e * (0.6 + 0.4 * s)
end }
GESTE.salto = { 1.5, 1.8, function(u, P) -- Rueckwaertssalto in der Luft
	local hol = sin(pi * clamp(u / 0.28, 0, 1))
	local x = clamp((u - 0.2) / 0.6, 0, 1)
	P.y -= 0.07 * hol
	P.luft += 0.42 * sin(pi * x)
	P.nick += 360 * weich(x) - 10 * hol
	P.flug += 16 * hol - 30 * sin(pi * x)
	P.flamm += sin(pi * u)
end, fest = true }
GESTE.schwenken = { 3, 4, function(u, P, g) -- leuchtet mit der Laterne die Gegend ab
	local e = huelle(u, 0.2)
	local s = sin(u * pi * 4) * g.s
	P.schw += 20 * s * e
	P.laterne += 24 * cos(u * pi * 4) * g.s * e
	P.kg -= 26 * s * e
	P.kn += 7 * e
	P.y -= 0.02 * e
	P.roll += 2 * s * e
	P.ohr -= 6 * e
	P.flamm += e
end }
GESTE.kopfdrehen = { 3.2, 4.2, function(u, P, g) -- Eulen drehen den Kopf fast ganz nach hinten
	local hin = weich((u - 0.06) / 0.14) * (1 - weich((u - 0.46) / 0.16))
	local her = weich((u - 0.46) / 0.16) * (1 - weich((u - 0.84) / 0.13))
	P.kg += (158 * hin - 115 * her) * g.s
	P.kr += 12 * her * g.s
	P.gier += (5 * hin - 4 * her) * g.s
	P.y += 0.014 * (hin + her)
	P.flamm += 0.8 * (hin + her)
end }
GESTE.schnappen = { 1.7, 2.3, function(u, P, g) -- ducken, dann zweimal zubeissen
	local duck = weich(u / 0.3) * (1 - weich((u - 0.36) / 0.08))
	local z = clamp((u - 0.36) / 0.5, 0, 1) * 2
	local biss = if z > 0 and z < 2 then sin(pi * (z % 1)) ^ 2 else 0
	P.y -= 0.04 * duck
	P.vor += 0.05 * duck - 0.05 * biss
	P.kn += -10 * duck + 9 * biss
	P.kg += (if z < 1 then 11 else -11) * biss * g.s
	P.maul += 8 * duck + 20 * biss
	P.nick += -4 * duck + 4 * biss
	P.ohr += 14 * max(duck, biss)
end }
GESTE.trommeln = { 2.6, 3.4, function(u, P, _, t) -- aufrichten und mit den Pranken auf die Brust trommeln
	local e = huelle(u, 0.2)
	local s = sin(u * pi * 14)
	P.arme += 48 * e
	P.innen += 30 * e
	P.arm += 17 * s * e
	P.nick += 7 * e
	P.y += (0.018 + 0.008 * abs(s)) * e
	P.kn += 14 * e
	P.kg += 6 * s * e
	P.maul += (12 + 2 * sin(t * 29)) * e
	P.flamm += (0.6 + 0.5 * abs(s)) * e
end }
GESTE.schmettern = { 2.6, 3.2, function(u, P, _, t) -- beide Arme hoch, dann auf den Boden schlagen
	local hoch = weich(u / 0.38) * (1 - weich((u - 0.46) / 0.08))
	local schlag = weich((u - 0.46) / 0.08) * (1 - weich((u - 0.68) / 0.32))
	local beben = if u > 0.53 and u < 0.72 then sin(t * 55) * (0.72 - u) / 0.19 else 0
	P.arme += 125 * hoch + 34 * schlag
	P.innen += 10 * hoch + 12 * schlag
	P.nick += 9 * hoch - 13 * schlag
	P.y += 0.02 * hoch - 0.03 * schlag + 0.008 * beben
	P.kn += 12 * hoch + 14 * schlag
	P.maul += 6 * hoch + 18 * schlag
	P.flamm += 0.5 * hoch + 1.3 * schlag
end }
GESTE.aufbaeumen = { 2.4, 3, function(u, P, g) -- auf die Hinterbeine steigen und mit den Hufen schlagen
	local hol = sin(pi * clamp(u / 0.2, 0, 1))
	local e = weich((u - 0.12) / 0.2) * (1 - weich((u - 0.74) / 0.2))
	P.y -= 0.02 * hol + 0.02 * sin(pi * clamp((u - 0.88) / 0.12, 0, 1))
	P.nick -= 3 * hol
	P.hoch += 33 * e
	P.frei += e
	P.tritt += e
	P.takt = u * 26
	P.kn += 8 * e
	P.kg += 9 * sin(u * 14) * e * g.s
	P.ohr += 12 * e
	P.flamm += e
end }
GESTE.maehneWerfen = { 1.6, 2.2, function(u, P, g)
	local e = huelle(u, 0.2)
	P.kn += 15 * sin(u * pi * 4) * e
	P.kr += 9 * sin(u * pi * 4 + 0.8) * e * g.s
	P.ohr += 8 * e
	P.schw += 14 * sin(u * pi * 5) * e
	P.flamm += 0.6 * e
end }
GESTE.beschwoeren = { 3.6, 4.6, function(u, P, g, t) -- Haupt senken, dann das Geweih aufflammen lassen
	local tief = weich(u / 0.3) * (1 - weich((u - 0.4) / 0.16))
	local auf = weich((u - 0.4) / 0.16) * (1 - weich((u - 0.82) / 0.18))
	P.kn += -20 * tief + 19 * auf
	P.nick += -4 * tief + 5 * auf
	P.y += -0.02 * tief + 0.014 * auf
	P.kr += 1.2 * sin(t * 27) * auf
	P.kg += 8 * sin(u * 6) * auf * g.s
	P.ohr += 10 * auf
	P.flamm += 0.3 * tief + 2 * auf
end }

-- Gewitterberge-Tiere
local function fenster(u, a, b, s) return weich((u - a) / s) * (1 - weich((u - b + s) / s)) end -- 0 vor a, 1 dazwischen, 0 nach b
GESTE.sturzflug = { 2.6, 3.2, function(u, P) -- hochflattern, Fluegel anlegen, herunterstuerzen, abfangen
	local hol = sin(pi * clamp(u / 0.16, 0, 1))
	local auf = weich((u - 0.12) / 0.36)
	local sturz = clamp((u - 0.56) / 0.2, 0, 1)
	local steig = fenster(u, 0.12, 0.58, 0.08)
	local jagd = fenster(u, 0.52, 0.78, 0.07)
	local fang = fenster(u, 0.72, 0.98, 0.08)
	P.y -= 0.05 * hol
	P.luft += 0.5 * auf * (1 - sturz * sturz)
	P.schlag += 30 * sin(u * pi * 26) * steig + 12 * sin(u * pi * 24) * fang
	P.flug += 12 * steig - 26 * jagd + 26 * fang
	P.nick += 12 * steig - 34 * jagd + 10 * fang
	P.kn += 14 * jagd
	P.schwH += 14 * fang
	P.flamm += 0.5 * steig + jagd
end, fest = true }
GESTE.spaehen = { 2.4, 3.4, function(u, P, g) -- Greifvogel: der Kopf ruckt von Punkt zu Punkt
	local e = huelle(u, 0.12)
	local x = u * 5
	local i = math.floor(x)
	local z = weich((x - i) / 0.22)
	local W1 = { 0, 34, -22, 40, -36, 0 }
	local W2 = { 0, 10, -8, -12, 14, 0 }
	P.kg += (W1[i + 1] + ((W1[i + 2] or 0) - W1[i + 1]) * z) * g.s * e
	P.kr += (W2[i + 1] + ((W2[i + 2] or 0) - W2[i + 1]) * z) * g.s * e
	P.kn += 4 * e
end }
GESTE.aufladen = { 2.4, 3.2, function(u, P, _, t) -- Stacheln laden sich auf, dann springt der Funke
	local lad = weich(u / 0.55) * (1 - weich((u - 0.6) / 0.06))
	local entlad = weich((u - 0.6) / 0.06) * (1 - weich((u - 0.7) / 0.3))
	P.y -= 0.045 * lad
	P.seit += 0.007 * sin(t * 61) * lad
	P.kn -= 9 * lad
	P.kz += 0.02 * lad
	P.lid = max(P.lid, 0.6 * lad)
	P.stachel += 0.7 * lad * (1 + 0.25 * sin(t * 47)) + 1.7 * entlad
	P.luft += 0.09 * sin(pi * clamp((u - 0.6) / 0.16, 0, 1))
	P.kn += 9 * entlad
	P.ohr += 12 * lad
	P.flamm += 0.7 * lad + 2.2 * entlad
end, fest = true }
GESTE.rammen = { 2.4, 3, function(u, P, g) -- zuruecklehnen, Kopf senken, mit den Hoernern vorstossen, abschuetteln
	local zieh = weich(u / 0.34) * (1 - weich((u - 0.42) / 0.07))
	local stoss = weich((u - 0.42) / 0.07) * (1 - weich((u - 0.56) / 0.18))
	local nach = fenster(u, 0.66, 1, 0.1)
	P.kn += 10 * zieh - 24 * stoss
	P.vor += 0.06 * zieh - 0.09 * stoss
	P.nick += 5 * zieh - 6 * stoss
	P.y -= 0.02 * zieh
	P.kr += 9 * sin(u * 62) * nach
	P.kg += 5 * sin(u * 62 + 1) * nach * g.s
	P.ohr += 13 * max(zieh, stoss)
	P.flamm += 1.6 * stoss
end, fest = true }
GESTE.anspringen = { 2.6, 3.2, function(u, P, g) -- Raubkatze: ducken, Hinterteil wackelt, Satz, weiche Landung
	local duck = weich(u / 0.24) * (1 - weich((u - 0.56) / 0.05))
	local a = clamp((u - 0.57) / 0.2, 0, 1)
	local flug = if a > 0 and a < 1 then 4 * a * (1 - a) else 0
	local land = sin(pi * clamp((u - 0.76) / 0.2, 0, 1))
	P.y -= 0.075 * duck + 0.045 * land
	P.vor += 0.03 * duck
	P.nick -= 5 * duck
	P.gier += 4.5 * sin(u * 52) * fenster(u, 0.26, 0.58, 0.07) * g.s
	P.kn += 9 * duck + 8 * land
	P.luft += 0.24 * flug
	P.nick += 15 * cos(pi * a) * (if a > 0 and a < 1 then 1 else 0) * min(1, flug * 3)
	P.schw += 16 * sin(u * 21) * duck
	P.schwH += 10 * flug
	P.maul += 6 * duck + 15 * max(flug, land * 0.6)
	P.ohr += 13 * max(duck, flug)
	P.flamm += 0.4 * duck + 1.4 * flug
end, fest = true }
GESTE.hoernerschwung = { 2.4, 3, function(u, P, g) -- der Stier reisst die Hoerner tief nach links und rechts hoch
	local e = huelle(u, 0.16)
	local s = sin(u * pi * 4) * g.s
	P.kn += (-17 + 20 * abs(s) ^ 1.5) * e
	P.kr += 20 * s * e
	P.kg += 15 * s * e
	P.roll += 2.5 * s * e
	P.nick -= 3 * e
	P.vor -= 0.03 * abs(s) * e
	P.ohr += 10 * e
	P.flamm += 1.3 * abs(s) * e
end }
GESTE.doppelbruellen = { 3.8, 4.6, function(u, P, _, t) -- erst der eine Kopf, dann der andere, zum Schluss beide
	local a, b = fenster(u, 0.04, 0.38, 0.08), fenster(u, 0.3, 0.64, 0.08)
	local z = fenster(u, 0.66, 1, 0.09)
	local hol = fenster(u, 0.58, 0.72, 0.06)
	local zit = 1.4 * sin(t * 31)
	P.solo = 1
	P.kn += (13 + zit) * a - 5 * b - 10 * hol + (17 + zit) * z
	P.kn2 += (13 + zit) * b - 5 * a - 10 * hol + (17 - zit) * z
	P.kg += 9 * a - 5 * b + 9 * z
	P.kg2 += -9 * b + 5 * a - 9 * z
	P.maul += 19 * max(a, z)
	P.maul2 += 19 * max(b, z)
	P.nick += 5 * z - 3 * hol
	P.y -= 0.02 * hol
	P.flug += 18 * z - 8 * hol
	P.schlag += 5 * sin(t * 15) * z
	P.schwH += 8 * z
	P.flamm += 0.7 * max(a, b) + 1.8 * z
end, fest = true }
GESTE.zanken = { 3.2, 4, function(u, P) -- die beiden Koepfe fauchen sich an und schnappen abwechselnd
	local e = huelle(u, 0.14)
	local z = clamp((u - 0.2) / 0.6, 0, 1) * 4
	local n = math.floor(z)
	local biss = if z > 0 and z < 4 then sin(pi * (z % 1)) ^ 2 else 0
	local a, b = if n % 2 == 0 then biss else 0, if n % 2 == 1 then biss else 0
	P.solo = 1
	P.kg -= (9 + 9 * a - 14 * b) * e -- nach innen schauen, der Angegriffene weicht aus
	P.kg2 += (9 + 9 * b - 14 * a) * e
	P.kn += (3 - 7 * a + 11 * b) * e
	P.kn2 += (3 - 7 * b + 11 * a) * e
	P.kr -= 9 * e
	P.kr2 += 9 * e
	P.maul += (5 + 16 * a) * e
	P.maul2 += (5 + 16 * b) * e
	P.roll += 1.6 * (a - b) * e
	P.schw += 12 * sin(u * 17) * e
	P.flamm += 0.8 * biss
end }
GESTE.thronen = { 3.4, 4.2, function(u, P, g, t) -- der Greif steigt auf, breitet die Fluegel aus und ruft
	local hol = sin(pi * clamp(u / 0.18, 0, 1))
	local e = weich((u - 0.12) / 0.2) * (1 - weich((u - 0.78) / 0.18))
	P.y -= 0.03 * hol + 0.025 * sin(pi * clamp((u - 0.88) / 0.12, 0, 1))
	P.hoch += 25 * e
	P.frei += e
	P.tritt += 0.8 * e
	P.takt = u * 17
	P.flug += 10 * hol - 16 * e
	P.schlag += 17 * sin(u * pi * 12) * e
	P.kn += 15 * e + 1.2 * sin(t * 29) * e
	P.kg += 9 * sin(u * 9) * e * g.s
	P.schwH += 6 * e
	P.flamm += 1.6 * e
end, fest = true }

-- Winterkugel-Tiere
GESTE.affentanz = { 2.2, 3, function(u, P, g) -- huepft frech von einer Seite auf die andere
	local e = huelle(u, 0.14)
	local s = sin(u * pi * 6) * g.s
	P.roll += 7 * s * e
	P.seit -= 0.05 * s * e
	P.luft += 0.08 * abs(cos(u * pi * 6)) * e
	P.kr -= 14 * s * e
	P.kn += 6 * e
	P.schw += 22 * s * e
	P.ohr += 9 * abs(s) * e
end }
GESTE.brusttrommeln = { 2.4, 3, function(u, P, g) -- stellt sich auf und trommelt mit den Vorderpfoten
	local e = weich(u / 0.2) * (1 - weich((u - 0.78) / 0.2))
	P.hoch += 30 * e
	P.frei += e
	P.tritt += 0.75 * e
	P.takt = u * 44
	P.kn += 14 * e
	P.kg += 12 * sin(u * 15) * e * g.s
	P.y += 0.01 * abs(sin(u * 44)) * e
	P.schwH += 8 * e
	P.ohr += 8 * e
end, fest = true }
GESTE.zuschnappen = { 1.9, 2.4, function(u, P) -- Deckel weit auf, dann dreimal zuklappen
	local hol = weich(u / 0.28) * (1 - weich((u - 0.32) / 0.06))
	local z = clamp((u - 0.32) / 0.54, 0, 1) * 3
	local biss = if z > 0 and z < 3 then abs(sin(pi * z)) ^ 0.7 else 0
	P.deckel += 11 * hol - 13 * biss
	P.zunge += 10 * hol - 12 * biss
	P.vor += 0.03 * hol - 0.045 * biss
	P.nick += 5 * hol - 5 * biss
	P.luft += 0.035 * biss
end, fest = true }
GESTE.schlecken = { 2.6, 3.4, function(u, P, g) -- die Zunge faehrt gierig hin und her
	local e = huelle(u, 0.18)
	P.zungeG += 30 * sin(u * pi * 6) * e * g.s
	P.zunge += (9 + 9 * sin(u * pi * 12)) * e
	P.deckel += 5 * e
	P.gier += 5 * sin(u * pi * 6 - 0.6) * e * g.s
	P.nick -= 3 * e
end }
GESTE.verstecken = { 3.2, 4.2, function(u, P, _, t) -- tut so, als waere es ein Geschenk, und springt dann auf
	local still = weich(u / 0.16) * (1 - weich((u - 0.62) / 0.05))
	local auf = weich((u - 0.62) / 0.05) * (1 - weich((u - 0.8) / 0.2))
	P.deckel += -13 * still + 14 * auf + 0.8 * sin(t * 24) * fenster(u, 0.36, 0.62, 0.06)
	P.zunge += -12 * still + 14 * auf
	P.y -= 0.03 * still
	P.lid = max(P.lid, still * (if u > 0.34 and u < 0.5 then 0.3 else 1))
	P.luft += 0.16 * sin(pi * clamp((u - 0.62) / 0.18, 0, 1))
	P.nick += 7 * auf
end, fest = true }
GESTE.glockenschlag = { 2.4, 3.2, function(u, P, g) -- schuettelt den Hals, bis die Glocke laeutet
	local e = huelle(u, 0.15)
	local s = sin(u * pi * 10) * g.s
	P.kr += 9 * s * e
	P.kg += 8 * s * e
	P.roll += 3 * s * e
	P.glocke += 34 * sin(u * pi * 10 - 1.1) * g.s * e
	P.kn += 6 * e
	P.maul += 8 * e
	P.ohr += 9 * e
	P.flamm += 0.8 * abs(s) * e
end }
GESTE.troeten = { 3, 3.8, function(u, P, g, t) -- Ruessel hoch und laut troeten
	local hol = sin(pi * clamp(u / 0.26, 0, 1))
	local e = weich((u - 0.16) / 0.16) * (1 - weich((u - 0.78) / 0.2))
	P.kn += -8 * hol + 15 * e + 1.1 * sin(t * 33) * e
	P.ruessel += -10 * hol + 62 * e
	P.ruessel2 += 24 * hol - 34 * e
	P.ruesselG += 7 * sin(u * 16) * e * g.s
	P.nick += -2 * hol + 6 * e
	P.y -= 0.018 * hol
	P.ohr += 20 * e * (0.7 + 0.3 * sin(u * 40))
	P.schwH += 14 * e
	P.flamm += 1.4 * e
end, fest = true }
GESTE.dreibruellen = { 4, 4.8, function(u, P, _, t) -- links, rechts, Mitte, dann alle drei
	local l, r, m = fenster(u, 0.02, 0.28, 0.07), fenster(u, 0.18, 0.44, 0.07), fenster(u, 0.36, 0.62, 0.07)
	local z, hol = fenster(u, 0.7, 1, 0.08), fenster(u, 0.6, 0.74, 0.06)
	local zit = 1.3 * sin(t * 31)
	P.solo = 1
	P.knL += (12 + zit) * (l + z) - 8 * hol
	P.knR += (12 - zit) * (r + z) - 8 * hol
	P.kn += (12 + zit) * (m + z) - 8 * hol
	P.kgL += 10 * (l + z)
	P.kgR -= 10 * (r + z)
	P.maulL += 15 * (l + z)
	P.maulR += 15 * (r + z)
	P.maul += 15 * (m + z)
	P.nick += 5 * z - 3 * hol
	P.y -= 0.02 * hol
	P.schwH += 9 * z
	P.flamm += 0.6 * (l + r + m) + 1.9 * z
end, fest = true }
GESTE.dreizank = { 3.2, 4, function(u, P) -- die aeusseren Koepfe schnappen nach der Mitte, die wehrt sich
	local e = huelle(u, 0.14)
	local z = clamp((u - 0.18) / 0.64, 0, 1) * 4
	local n = math.floor(z)
	local biss = if z > 0 and z < 4 then sin(pi * (z % 1)) ^ 2 else 0
	local a, b = if n % 2 == 0 then biss else 0, if n % 2 == 1 then biss else 0
	P.solo = 1
	P.kgL -= 9 * a * e
	P.kgR += 9 * b * e
	P.knL += (3 - 6 * a) * e
	P.knR += (3 - 6 * b) * e
	P.maulL += (4 + 14 * a) * e
	P.maulR += (4 + 14 * b) * e
	P.kg += (8 * a - 8 * b) * e
	P.kn += 6 * biss * e
	P.maul += 8 * biss * e
	P.roll += 1.6 * (a - b) * e
	P.flamm += 0.8 * biss
end }

-- Tiefsee-Tiere
GESTE.winken = { 2.4, 3.2, function(u, P, g) -- Winkerkrabbe: hebt eine Schere und winkt
	local e = huelle(u, 0.16)
	local k = if g.s > 0 then "zangeR" else "zangeL"
	P[k] += (46 + 13 * sin(u * pi * 10)) * e
	P.zange += 9 * abs(sin(u * pi * 5)) * e
	P.roll += 3.5 * g.s * e
	P.nick += 4 * e
	P.kr += 7 * sin(u * pi * 5) * e * g.s
	P.flamm += 0.6 * e
end }
GESTE.scherentanz = { 2.6, 3.4, function(u, P, g) -- tanzt seitwaerts, die Scheren gehen abwechselnd hoch
	local e = huelle(u, 0.14)
	local s = sin(u * pi * 6) * g.s
	P.seit += 0.075 * s * e
	P.roll -= 3 * s * e
	P.y += 0.03 * abs(cos(u * pi * 6)) * e
	P.zangeR += 34 * max(0, s) * e
	P.zangeL += 34 * max(0, -s) * e
	P.zange += 10 * abs(sin(u * pi * 12)) * e
	P.kr += 6 * s * e
	P.flamm += 0.8 * abs(s) * e
end }
GESTE.aufpusten = { 3.2, 4, function(u, P, g, t) -- Kugelfisch: Luft holen, prall aufblasen, dann saust er wie ein Ballon
	local hol = sin(pi * clamp(u / 0.2, 0, 1))
	local prall = weich((u - 0.15) / 0.13) * (1 - weich((u - 0.6) / 0.3))
	local raus = fenster(u, 0.6, 0.96, 0.08)
	P.puff += -0.07 * hol + 0.34 * prall + 0.012 * sin(t * 26) * prall
	P.y -= 0.03 * hol
	P.flug += 14 * prall
	P.schlag += 8 * sin(t * 24) * prall
	P.roll += 9 * sin(u * 46) * raus
	P.seit += 0.09 * sin(u * 31) * raus * g.s
	P.luft += 0.12 * raus
	P.dreher += 360 * weich((u - 0.6) / 0.34) * g.s
	P.flamm += 1.2 * prall
end, fest = true }
GESTE.pirouette = { 1.9, 2.5, function(u, P, g) -- einmal um sich selbst, dabei hochsteigen
	local e = sin(pi * u)
	P.dreher += 360 * weich(clamp((u - 0.1) / 0.75, 0, 1)) * g.s
	P.luft += 0.16 * e
	P.y -= 0.04 * sin(pi * clamp(u / 0.18, 0, 1))
	P.roll += 7 * e * g.s
	P.flug += 14 * e
	P.schwH += 10 * e
	P.kn += 6 * e
	P.flamm += e
end, fest = true }
GESTE.einziehen = { 3.4, 4.4, function(u, P, g) -- Kopf in den Panzer, warten, vorsichtig herausschauen
	local rein = weich(u / 0.12) * (1 - weich((u - 0.58) / 0.3))
	local still = fenster(u, 0.1, 0.62, 0.05)
	local spaeh = fenster(u, 0.6, 0.97, 0.1)
	P.kz += 0.15 * rein
	P.y -= 0.06 * rein
	P.lid = max(P.lid, still * (if u > 0.4 then 0.45 else 1))
	P.kn -= 5 * rein
	P.kg += 24 * sin((u - 0.6) * 17) * spaeh * g.s
	P.kn += 5 * spaeh
	P.schwH -= 6 * rein
end, fest = true }
GESTE.aufbluehen = { 2.6, 3.4, function(u, P, _, t) -- die Korallen leuchten auf und wiegen sich
	local e = huelle(u, 0.24)
	P.koralle += e
	P.flamm += (1.4 + 0.4 * sin(t * 9)) * e
	P.kn += 13 * e
	P.lid = max(P.lid, 0.6 * e)
	P.y += 0.02 * e
	P.roll += 1.6 * sin(u * pi * 6) * e
end }
GESTE.stromschlag = { 2.6, 3.2, function(u, P, _, t) -- Zitteraal: aufrichten, laden, entladen
	local lad = weich(u / 0.45) * (1 - weich((u - 0.54) / 0.06))
	local zap = weich((u - 0.54) / 0.05) * (1 - weich((u - 0.72) / 0.28))
	P.hals += 13 * lad - 15 * zap
	P.kn += -8 * lad + 10 * zap
	P.kr += (1.5 * lad + 4 * zap) * sin(t * 57)
	P.kg += 3 * zap * sin(t * 49 + 1)
	P.maul += 3 * lad + 17 * zap
	P.schw += 6 * zap * sin(t * 53)
	P.ohr += 16 * max(lad * 0.6, zap)
	P.lid = max(P.lid, 0.5 * lad)
	P.flamm += 0.8 * lad * (1 + 0.6 * sin(t * 40)) + 3 * zap * (0.75 + 0.25 * sin(t * 71))
end, fest = true }
GESTE.wogen = { 3, 4, function(u, P, g) -- laesst eine Welle vom Kopf bis zur Schwanzspitze laufen
	local e = huelle(u, 0.18)
	local f = u * pi * 6
	P.nick += 11 * sin(f) * e
	P.kn += 13 * sin(f + 0.9) * e
	P.schwH -= 20 * sin(f - 1.1) * e
	P.y += 0.05 * sin(f - 0.5) * e
	P.vor -= 0.05 * cos(f) * e
	P.flug += 8 * e
	P.kr += 5 * sin(u * pi * 3) * e * g.s
end }
GESTE.haiangriff = { 2.8, 3.4, function(u, P, g, t) -- flach anpirschen, die Flosse kreuzt, dann vorschnellen und beissen
	local duck = weich(u / 0.2) * (1 - weich((u - 0.56) / 0.06))
	local stoss = weich((u - 0.56) / 0.06) * (1 - weich((u - 0.72) / 0.28))
	local biss = if u > 0.56 and u < 0.86 then abs(sin((u - 0.56) / 0.1 * pi)) else 0
	P.y -= 0.055 * duck
	P.kg += 15 * sin(u * 24) * duck * g.s
	P.gier -= 5 * sin(u * 24 - 0.7) * duck * g.s
	P.schw += 18 * sin(u * 24 - 1.4) * duck * g.s
	P.flosse += 7 * sin(u * 24 - 1) * duck * g.s
	P.vor += 0.035 * duck - 0.085 * stoss
	P.nick += -3 * duck + 6 * stoss
	P.kn += 4 * duck + 7 * stoss
	P.maul += 4 * duck + 19 * biss
	P.kr += 8 * sin(t * 30) * fenster(u, 0.66, 0.9, 0.08) -- Beute schuetteln
end, fest = true }
GESTE.tentakelsturm = { 3.4, 4.2, function(u, P, g, t) -- der Krake stemmt sich hoch, reisst alle freien Arme empor und schlaegt zu
	local hol = sin(pi * clamp(u / 0.2, 0, 1))
	local auf = weich((u - 0.14) / 0.22) * (1 - weich((u - 0.6) / 0.07))
	local schlag = weich((u - 0.6) / 0.07) * (1 - weich((u - 0.76) / 0.24))
	P.y += -0.03 * hol + 0.1 * auf - 0.035 * schlag
	P.armH += -8 * hol + 34 * auf - 26 * schlag
	P.armV += 26 * auf
	P.armW += 7 * auf
	P.kn += 13 * auf - 11 * schlag
	P.kg += 8 * sin(u * 11) * auf * g.s
	P.krone += auf * sin(t * 33)
	P.flamm += 1.3 * auf + 1.8 * schlag
end, fest = true }
GESTE.umklammern = { 2.8, 3.6, function(u, P, g) -- die Arme greifen nach vorn und ziehen etwas heran
	local vor = weich(u / 0.35) * (1 - weich((u - 0.42) / 0.12))
	local zu = weich((u - 0.42) / 0.12) * (1 - weich((u - 0.7) / 0.3))
	P.armH += 14 * vor + 6 * zu
	P.greif += -16 * vor + 24 * zu
	P.kn += 6 * vor - 9 * zu
	P.kr += 7 * vor * g.s
	P.y += 0.03 * vor - 0.02 * zu
	P.flamm += 0.4 * vor + zu
end }
GESTE.tentakeltanz = { 3.2, 4.2, function(u, P, g) -- eine Welle laeuft reihum durch alle Arme
	local e = huelle(u, 0.16)
	P.armW += 15 * e
	P.armV += 13 * e
	P.dreher += 9 * sin(u * pi * 4) * e * g.s
	P.kr += 9 * sin(u * pi * 4) * e * g.s
	P.y += 0.025 * e
	P.flamm += 0.7 * e
end }

-- Ruinen-Tiere
GESTE.kugelrollen = { 3, 4, function(u, P, g) -- Skarabaeus: stemmt sich gegen eine unsichtbare Kugel und schiebt sie ruckweise an
	local e = huelle(u, 0.16)
	local z = (u * 4) % 1
	local schub = weich(z / 0.3) * (1 - weich((z - 0.45) / 0.55))
	P.nick -= 5 * e
	P.kn += (-7 + 11 * schub) * e
	P.vor += (0.035 - 0.075 * schub) * e
	P.y += 0.012 * schub * e
	P.zange += 12 * schub * e
	P.roll += 2 * sin(u * pi * 8) * e * g.s
	P.flamm += 0.5 * schub * e
end }
GESTE.panzerglanz = { 2.6, 3.4, function(u, P, _, t) -- duckt sich, dann leuchtet der Kristallpanzer auf
	local duck = weich(u / 0.28) * (1 - weich((u - 0.36) / 0.1))
	local glanz = weich((u - 0.36) / 0.1) * (1 - weich((u - 0.72) / 0.28))
	P.y += -0.05 * duck + 0.045 * glanz
	P.lid = max(P.lid, 0.8 * duck)
	P.kn += -6 * duck + 9 * glanz
	P.zange += 16 * glanz
	P.roll += 0.8 * sin(t * 40) * duck
	P.flamm += 0.3 * duck + 2.4 * glanz
end }
GESTE.bodenschlag = { 2.4, 3, function(u, P, g) -- aufrichten und mit beiden Faeusten auf den Boden hauen
	local hoch = weich((u - 0.05) / 0.32) * (1 - weich((u - 0.44) / 0.08))
	local schlag = weich((u - 0.5) / 0.03) * (1 - weich((u - 0.6) / 0.35))
	P.hoch += 36 * hoch
	P.frei += min(1, hoch * 2)
	P.y -= 0.05 * schlag
	P.kn += 10 * hoch - 12 * schlag
	P.kr += 9 * sin(u * 34) * schlag * g.s
	P.maul += 9 * hoch + 16 * schlag
	P.ohr += 12 * max(hoch, schlag)
	P.schwH += 8 * hoch
	P.flamm += 0.4 * hoch + 1.4 * schlag
end, fest = true }
GESTE.auferstehen = { 4, 5, function(u, P, g, t) -- Mumie: starr mit gesenktem Kopf, dann ein Ruck durch den Koerper und die Augen gluehen
	local starr = weich(u / 0.12) * (1 - weich((u - 0.44) / 0.08))
	local ruck = fenster(u, 0.4, 0.62, 0.06)
	local auf = weich((u - 0.54) / 0.1) * (1 - weich((u - 0.82) / 0.18))
	P.kn += -26 * starr + 22 * auf
	P.lid = max(P.lid, starr)
	P.y += -0.02 * starr + 0.014 * auf
	P.kr += 7 * sin(t * 38) * ruck
	P.kg += 5 * sin(t * 31 + 1) * ruck
	P.schw += 14 * sin(t * 26) * ruck
	P.ohr += 16 * ruck - 8 * auf
	P.nick += 4 * auf
	P.schwH += 14 * auf
	P.flamm += 1.2 * ruck + 1.8 * auf
end, fest = true }
GESTE.wache = { 3.4, 4.4, function(u, P, g) -- stolzer Tempelwaechter: Brust raus, der Blick streicht langsam ueber das Land
	local e = huelle(u, 0.18)
	P.nick += 5 * e
	P.kn += 6 * e
	P.kg += 40 * sin(clamp((u - 0.12) / 0.76, 0, 1) * pi * 2) * e * g.s
	P.ohr -= 9 * e
	P.y += 0.012 * e
	P.schwH += 9 * e
	P.flamm += 0.8 * e
end }
GESTE.versteinern = { 4.4, 5.4, function(u, P, g, t) -- Gargoyle: kauert sich hin, erstarrt zur Statue und bricht dann bruellend heraus
	local starr = weich(u / 0.14) * (1 - weich((u - 0.56) / 0.05))
	local beben = fenster(u, 0.42, 0.6, 0.05)
	local frei = weich((u - 0.56) / 0.06) * (1 - weich((u - 0.8) / 0.2))
	P.y -= 0.045 * starr
	P.nick += -9 * starr + 6 * frei
	P.kn += -13 * starr + 17 * frei
	P.lid = max(P.lid, starr)
	P.flug += -13 * starr + 17 * frei
	P.schlag += 7 * sin(t * 17) * frei
	P.arme += 14 * starr + 34 * frei
	P.innen += 12 * starr - 16 * frei
	P.roll += 1.6 * sin(t * 52) * beben
	P.kr += 2.5 * sin(t * 47 + 1) * beben
	P.maul += (18 + 1.5 * sin(t * 31)) * frei
	P.schw += 14 * sin(u * 24) * frei
	P.flamm += 0.8 * beben + 1.8 * frei
end, fest = true }
GESTE.knochenklappern = { 2.4, 3.2, function(u, P, g, t) -- Skelett: der ganze Koerper klappert, die Ketten rasseln
	local e = huelle(u, 0.14)
	P.roll += 1.8 * sin(t * 46) * e
	P.kr += 7 * sin(t * 41 + 1) * e
	P.kn += (5 + 3 * sin(t * 37)) * e
	P.maul += 9 * abs(sin(t * 23)) * e
	P.schw += 15 * sin(t * 33) * e
	P.ohr += 9 * abs(sin(t * 29)) * e
	P.kette += 24 * sin(t * 15) * e
	P.flamm += (0.9 + 0.5 * sin(t * 23)) * e
end }
GESTE.geisterritt = { 3.2, 4, function(u, P, g) -- Schlachtross: scharrt, senkt den Kopf und springt mit den Vorderhufen los
	local tief = weich(u / 0.2) * (1 - weich((u - 0.46) / 0.08))
	local auf = weich((u - 0.48) / 0.12) * (1 - weich((u - 0.76) / 0.16))
	local z = (u * 6) % 1
	P.pfote, P.pfoteZ, P.pfoteY = g.s, (if z < 0.45 then -weich(z / 0.45) else -1 + 2 * weich((z - 0.45) / 0.55)) * tief, 0.4 * sin(pi * min(1, z / 0.45)) * tief
	P.kn += -19 * tief + 12 * auf
	P.nick -= 3 * tief
	P.hoch += 27 * auf
	P.frei += auf
	P.tritt += auf
	P.takt = u * 34
	P.maul += 14 * auf
	P.kette += 20 * auf * sin(u * 40)
	P.y -= 0.02 * sin(pi * clamp((u - 0.88) / 0.12, 0, 1))
	P.schwH += 10 * auf
	P.ohr += 12 * max(tief, auf)
	P.flamm += 0.5 * tief + 1.8 * auf
end, fest = true }
GESTE.erwachen = { 4.6, 5.6, function(u, P, g, t) -- Titan: sackt wie eine alte Statue zusammen, dann erwacht er und breitet die Arme aus
	local schlaf = weich(u / 0.18) * (1 - weich((u - 0.46) / 0.14))
	local ruck = fenster(u, 0.36, 0.56, 0.06)
	local auf = weich((u - 0.52) / 0.16) * (1 - weich((u - 0.82) / 0.18))
	P.kn += -13 * schlaf + 12 * auf
	P.nick += -6 * schlaf + 5 * auf
	P.y += -0.025 * schlaf + 0.012 * auf
	P.lid = max(P.lid, schlaf)
	P.arme += 7 * schlaf + 26 * auf
	P.innen -= 17 * auf
	P.roll += 0.7 * sin(t * 44) * ruck
	P.kg += 14 * sin((u - 0.6) * 14) * auf * g.s
	P.flamm += 0.5 * ruck + 2 * auf
end, fest = true }
GESTE.kettenreissen = { 4, 5, function(u, P, g, t) -- Loewe: stemmt sich gegen die Kette, reisst sich los und bruellt
	local zieh = weich(u / 0.16) * (1 - weich((u - 0.46) / 0.05))
	local ruck = zieh * max(0, sin(u * pi * 13))
	local auf = weich((u - 0.47) / 0.12) * (1 - weich((u - 0.82) / 0.17))
	P.vor += 0.05 * zieh + 0.022 * ruck
	P.y -= 0.035 * zieh
	P.nick += -3 * zieh + 2 * ruck
	P.kn += -10 * zieh + (15 + 1.4 * sin(t * 30)) * auf
	P.kg += 17 * sin(u * 30) * zieh * g.s
	P.kr += 9 * sin(u * 30 + 0.7) * zieh * g.s
	P.hoch += 21 * auf
	P.frei += auf
	P.tritt += 0.12 * auf -- wenig: die Kette liegt teils auf den Schultern
	P.takt = u * 19
	P.maul += 6 * zieh + 18 * auf
	P.schw += 16 * sin(u * 26) * max(zieh, auf)
	P.schwH += 9 * auf
	P.ohr += 12 * max(zieh, auf)
	P.flamm += 0.5 * ruck + 2.2 * auf
end, fest = true }
GESTE.tatzenhieb = { 2, 2.6, function(u, P, g) -- hebt die Pranke und schlaegt zweimal zu
	local e = huelle(u, 0.12)
	local z = (u * 2) % 1
	local hub = weich(z / 0.45) * (1 - weich((z - 0.5) / 0.14))
	local hieb = weich((z - 0.5) / 0.14) * (1 - weich((z - 0.68) / 0.32))
	P.pfote, P.pfoteY, P.pfoteZ = g.s, (1.35 * hub + 0.5 * hieb) * e, (0.3 * hub - 1.15 * hieb) * e
	P.roll -= 3.5 * hub * g.s * e
	P.gier += 6 * hieb * g.s * e
	P.kn += (4 * hub - 8 * hieb) * e
	P.maul += 14 * max(hub * 0.5, hieb) * e
	P.ohr += 10 * e
	P.flamm += hieb * e
end }

-- Void-Tiere
GESTE.schattensprung = { 3.2, 4, function(u, P, g) -- Katze: duckt sich, wird zum Schatten, springt unsichtbar zur Seite und taucht zurueck auf
	local duck = weich(u / 0.2) * (1 - weich((u - 0.3) / 0.06))
	local geist = weich((u - 0.22) / 0.1) * (1 - weich((u - 0.66) / 0.1))
	local a = clamp((u - 0.32) / 0.2, 0, 1)
	local b = clamp((u - 0.56) / 0.2, 0, 1)
	local flug = 4 * a * (1 - a) + 4 * b * (1 - b)
	local land = sin(pi * clamp((u - 0.76) / 0.16, 0, 1))
	P.geist = max(P.geist, 0.95 * geist)
	P.y -= 0.07 * duck + 0.045 * land
	P.nick += -5 * duck + 9 * flug * (if a < 1 then cos(pi * a) else cos(pi * b))
	P.kn += 9 * duck + 7 * land
	P.luft += 0.16 * flug
	P.seit += 0.3 * weich(a) * (1 - weich(b)) * g.s
	P.gier += 4 * sin(u * 60) * duck * g.s
	P.schw += 18 * sin(u * 24) * max(duck, land)
	P.maul += 14 * land + 5 * duck
	P.ohr += 13 * max(duck, flug)
	P.flamm += 0.4 * duck + 2 * land - 0.6 * geist
end, fest = true }
GESTE.fassrolle = { 2, 2.6, function(u, P, g) -- Rochen: dreht sich im Gleiten einmal um die Laengsachse
	local e = sin(pi * u)
	P.roll += 360 * weich(clamp((u - 0.16) / 0.64, 0, 1)) * g.s
	P.luft += 0.75 * e
	P.nick += 9 * cos(pi * u) * huelle(u, 0.15)
	P.flug += 14 * e
	P.schwH += 8 * e
	P.flamm += 1.2 * e
end, fest = true }
GESTE.drohen = { 3, 3.8, function(u, P, g, t) -- Spinne: richtet sich auf und hebt drohend die Vorderbeine, die Zaehne spreizen sich
	local e = huelle(u, 0.16)
	P.nick += 9 * e
	P.y += 0.03 * e
	P.frei += e
	P.tritt += e
	P.takt = t * 7
	P.zange += (22 + 8 * sin(t * 15)) * e
	P.kn += 6 * e
	P.leib += 6 * e
	P.roll += 1.5 * sin(t * 7) * e * g.s
	P.flamm += (1 + 0.5 * sin(t * 11)) * e
end, fest = true }
GESTE.netzweben = { 3, 4, function(u, P, g, t) -- Spinne: der Hinterleib hebt sich und kreist, als wuerde sie ein Netz spinnen
	local e = huelle(u, 0.2)
	P.nick -= 6 * e
	P.leib += (13 + 7 * sin(u * pi * 8)) * e
	P.schw += 34 * cos(u * pi * 8) * e * g.s
	P.kn += 9 * e
	P.kg += 12 * sin(u * 7) * e * g.s
	P.zange += 6 * e
	P.flamm += 0.7 * e
end }
GESTE.abtauchen = { 4.4, 5.4, function(u, P, g, t) -- Wurm: versinkt im Boden, die Erde bebt, dann bricht er bruellend heraus
	local ab = weich((u - 0.06) / 0.24) * (1 - weich((u - 0.5) / 0.07))
	local raus = weich((u - 0.5) / 0.08) * (1 - weich((u - 0.8) / 0.2))
	local sprung = sin(pi * clamp((u - 0.5) / 0.22, 0, 1))
	P.tief += 1.06 * ab
	P.luft += 0.13 * sprung
	P.gier += 40 * weich((u - 0.06) / 0.28) * (1 - weich((u - 0.5) / 0.12)) * g.s
	P.seit += 0.012 * sin(t * 47) * max(0, ab - 0.6)
	P.hals += -7 * ab + 9 * raus
	P.kn += -9 * ab + (11 + 1.6 * sin(t * 31)) * raus
	P.kg += 9 * sin(u * 34) * raus * g.s
	P.maul += 9 * raus
	P.schwH += 26 * raus
	P.lid = max(P.lid, weich((u - 0.04) / 0.08) * (1 - weich((u - 0.46) / 0.05)))
	P.flamm += 0.4 * ab + 2.2 * raus
end, fest = true }
GESTE.sternenruf = { 3.8, 4.8, function(u, P, g, t) -- Hirsch: stampft auf, steigt leicht und das Geweih lodert
	local tief = weich(u / 0.16) * (1 - weich((u - 0.36) / 0.1))
	local auf = weich((u - 0.38) / 0.14) * (1 - weich((u - 0.8) / 0.2))
	P.pfote, P.pfoteY = g.s, 0.9 * abs(sin(u * pi * 8)) * tief
	P.kn += -16 * tief + 16 * auf
	P.nick -= 3 * tief
	P.hoch += 20 * auf
	P.frei += auf
	P.tritt += 0.8 * auf
	P.takt = u * 16
	P.kg += 9 * sin(u * 9) * auf * g.s
	P.kr += 1.3 * sin(t * 25) * auf
	P.ohr += 11 * auf
	P.schwH += 14 * auf
	P.flamm += 0.4 * tief + 2.4 * auf
end, fest = true }
GESTE.sternefressen = { 3.6, 4.4, function(u, P, g, t) -- Wal: reisst das Maul auf, saugt Sterne ein und klappt zu
	local auf = weich((u - 0.05) / 0.22) * (1 - weich((u - 0.62) / 0.05))
	local zu = weich((u - 0.62) / 0.05) * (1 - weich((u - 0.78) / 0.22))
	P.maul += 24 * auf - 1.5 * zu
	P.kn += 9 * auf - 6 * zu
	P.nick += 7 * auf - 4 * zu
	P.vor += 0.09 * auf - 0.13 * zu
	P.roll += 1.2 * sin(t * 38) * auf
	P.kr += 9 * sin(u * 60) * zu
	P.flug += 10 * auf
	P.schwH += 14 * auf - 10 * zu
	P.flamm += 1.1 * auf + 1.8 * zu
end, fest = true }
GESTE.walsprung = { 3.4, 4.2, function(u, P, g) -- Wal: taucht an, springt im Bogen und legt sich auf die Seite
	local hol = sin(pi * clamp(u / 0.26, 0, 1))
	local a = clamp((u - 0.2) / 0.62, 0, 1)
	local bogen = 4 * a * (1 - a)
	P.y -= 0.1 * hol
	P.luft += 0.62 * bogen
	P.nick += -9 * hol + 27 * cos(pi * a) * min(1, bogen * 2)
	P.roll += 24 * bogen * g.s
	P.schwH += -14 * hol + 16 * cos(pi * a) * min(1, bogen * 2)
	P.flug += 22 * bogen
	P.maul += 7 * bogen
	P.flamm += 1.3 * bogen
end, fest = true }
GESTE.walgesang = { 3.6, 4.6, function(u, P, g, t) -- Wal: hebt den Kopf und singt
	local e = huelle(u, 0.22)
	P.nick += 11 * e
	P.kn += 7 * e
	P.maul += (7 + 3 * sin(t * 9)) * e
	P.roll += 7 * sin(u * pi * 3) * e * g.s
	P.lid = max(P.lid, 0.8 * e)
	P.schwH -= 10 * sin(u * pi * 5) * e
	P.flamm += (0.8 + 0.5 * sin(t * 6)) * e
end }
GESTE.schwarzesloch = { 4.6, 5.6, function(u, P, g, t) -- Behemoth: baeumt sich auf, das Loch in der Brust zieht alles an, dann kracht er herunter
	local sog = weich((u - 0.04) / 0.22) * (1 - weich((u - 0.6) / 0.06))
	local schlag = weich((u - 0.62) / 0.04) * (1 - weich((u - 0.72) / 0.28))
	P.hoch += 30 * sog
	P.frei += min(1, sog * 1.6)
	P.tritt += 0.3 * sog
	P.takt = u * 9
	P.kn += (6 + 1.4 * sin(t * 29)) * sog - 7 * schlag
	P.maul += 6 * sog + 13 * schlag
	P.roll += 0.9 * sin(t * 41) * sog
	P.vor += 0.03 * sog - 0.03 * schlag
	P.y -= 0.045 * schlag
	P.kg += 10 * sin(u * 30) * schlag * g.s
	P.schw += 14 * sin(u * 22) * max(sog, schlag)
	P.flamm += (1.3 + 0.7 * sin(t * 13)) * sog + 2.4 * schlag
end, fest = true }

local function neueGeste(d, t)
	local name = d.gesten[rng:NextInteger(1, #d.gesten)]
	if name == d.letzte then name = d.gesten[rng:NextInteger(1, #d.gesten)] end
	local test = STUDIO and workspace:GetAttribute("TestGeste") -- nur in Studio: eine Geste erzwingen
	if test == "eigen" and EIGEN[d.art] then test = EIGEN[d.art][rng:NextInteger(1, #EIGEN[d.art])] end
	if test and table.find(d.gesten, test) then name = test end
	d.letzte = name
	local g = GESTE[name]
	d.geste = { f = g[3], t0 = t, dauer = rng:NextNumber(g[1], g[2]) * d.traege, s = if rng:NextNumber() < 0.5 then 1 else -1, fest = g.fest }
end

-- ---------- Vorbereitung ----------
local function vorbereiten(m)
	local piv, skala = m:GetPivot(), m:GetScale()
	local art = m:GetAttribute("Art") or ""
	local h = m:GetExtentsSize().Y / skala
	local d = {
		glieder = {}, beine = {}, art = art, h = h, schwebt = m:GetAttribute("Schwebt"), gehege = m.Parent ~= nil and m.Parent.Name == "GehegeTiere",
		ph = rng:NextNumber(0, 100), traege = clamp(0.8 + h * skala * 0.035, 0.85, 1.35), -- grosse Tiere bewegen sich ruhiger
		pos = piv.Position, blick = piv.LookVector, v = 0, dreh = 0, go = 0, weg = rng:NextNumber(), rest = 0,
		kg = neueFeder(), kn = neueFeder(), kr = neueFeder(), schw = neueFeder(), schwH = neueFeder(), ohr = neueFeder(),
		sieh = 0, siehG = 0, siehN = 0, zuck = {}, blinz = 0, schw2 = 0, P = {},
	}
	for name, wert in m:GetAttributes() do
		if name:sub(1, 2) == "J_" then
			local key = name:sub(3)
			local e = m:GetAttribute("E_" .. key)
			d.glieder[key] = { dp = wert, eltern = (e ~= "" and e) or nil, teile = {}, seite = if wert.X >= 0 then 1 else -1 }
		end
	end
	local anzahl = 0
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			local key = p:GetAttribute("Glied") or ""
			local g = d.glieder[key]
			if g then
				local o = piv:ToObjectSpace(p.CFrame)
				table.insert(g.teile, { p, o })
				anzahl += 1
				if key:sub(1, 3) == "Leg" and not g.fuss then
					-- Fusspunkt: Huefte -> Beinmitte verlaengert, Hoehe = Unterkante
					local c = o.Position / skala
					g.fuss = V(2 * c.X - g.dp.X, max(0, c.Y - p.Size.Y / skala / 2), 2 * c.Z - g.dp.Z)
					g.lang = max(0.2, g.dp.Y - g.fuss.Y)
					d.beine[key] = g
				end
			end
		end
	end
	if anzahl == 0 then return nil end
	local gl = d.glieder
	local vier = gl.LegFL ~= nil
	d.gang = GANG[art] or (if gl.Leg1L or gl.LegML then "krabbel" elseif vier then "lauf" else "watschel")
	-- Schrittversatz und Schrittweite
	local summe, n = 0, 0
	for key, g in d.beine do
		local links = key:sub(-1) == "L"
		local nr = tonumber(key:sub(4, 4))
		if nr == 1 and art == "Vielaugenspinne" then g.vorn = true end -- Drohgeste mit dem ersten Beinpaar
		if nr then g.versatz = if (nr % 2 == 0) == links then 0.5 else 0
		elseif gl.LegML then g.versatz = if (key:sub(4, 4) == "M") == links then 0.5 else 0 -- 6 Beine: immer drei am Boden
		elseif d.gang == "robbe" then g.versatz = 0
		elseif vier then
			local vorn = key:sub(4, 4) == "F"
			g.vorn = vorn
			if h * skala > 7 then g.versatz = if vorn then (if links then 0.25 else 0.75) else (if links then 0 else 0.5) -- gross: Viertakt-Schritt
			else g.versatz = (if vorn == links then 0 else 0.5) + (if vorn then 0.06 else 0) end -- klein: Trab, Beine ueber Kreuz
		else g.versatz = if links then 0 else 0.5 end
		g.kurz = g.lang < 0.2 * h
		summe += if g.kurz then 0.09 * h else g.lang * 0.4
		n += 1
	end
	d.schritt = if n > 0 then summe / n else 0.1 * h
	if art == "Krake" then -- Richtung und Reihenfolge der Arme rund um den Koerper; "boden" = der Arm liegt auf
		for key, g in gl do
			if key:sub(1, 3) == "Arm" then
				local lo, hi = V(1, 1, 1) * 1e4, V(1, 1, 1) * -1e4
				for _, e in g.teile do
					local c, z = e[2].Position / skala, e[1].Size / skala / 2
					lo, hi = lo:Min(c - z), hi:Max(c + z)
				end
				g.lo, g.hi = lo, hi
			end
		end
		for key, g in gl do
			local spitze = g.lo and gl[key .. "2"] -- ab der Manschette ein zweites Glied, es schwingt nach
			if g.lo and #key == 5 then
				local lo, hi = g.lo, g.hi
				if spitze then lo, hi = lo:Min(spitze.lo), hi:Max(spitze.hi) end
				local r = (lo + hi) / 2 - g.dp
				g.boden = lo.Y < 0.09 * h
				g.weit = max(0.12 * h, V(r.X, 0, r.Z).Magnitude * 1.5)
				g.achse = V(r.X, 0, r.Z).Unit:Cross(Vector3.yAxis)
				g.phase = math.atan2(r.X, -r.Z)
				if spitze then spitze.spitze, spitze.boden, spitze.achse, spitze.phase = true, spitze.lo.Y < 0.05 * h and key:sub(4, 4) ~= "E", g.achse, g.phase end
			end
		end
	end
	d.stand = if h * skala > 7 then 0.64 else 0.56
	-- Hebel fuer Sitzen und Maennchen
	d.hinten = if gl.LegBL then gl.LegBL.dp.Z else 0
	d.vorne = if gl.LegFL then gl.LegFL.dp.Z else 0
	-- Gesten
	local l = { "schuetteln", "schief", "umsehen", "gaehnen", "schief", "umsehen" }
	if vier then for _, x in { "schnuppern", "schnuppern", "strecken" } do table.insert(l, x) end
		if d.gang == "lauf" then table.insert(l, "scharren") end
	elseif gl.LegL and not d.schwebt and d.gang ~= "robbe" and art ~= "Yeti" and art ~= "Magmaraptor" and art ~= "Fluchbaumbaer" and art ~= "Geistereule" and art ~= "Sturmfalke" and art ~= "Gargoyle" and art ~= "Steinwaechtertitan" then table.insert(l, "picken") table.insert(l, "picken")
	else table.insert(l, "schnuppern") end
	if gl.WingL and art ~= "Phoenix" then table.insert(l, "fluegel") table.insert(l, "fluegel") end
	if h * skala < 7 and d.gang ~= "schlange" and not art:find("schildkroete") then table.insert(l, "freude") end
	if SITZT[art] then table.insert(l, "sitzen") table.insert(l, "sitzen") end
	if MAENNCHEN[art] then table.insert(l, "maennchen") table.insert(l, "maennchen") end
	for _, x in EIGEN[art] or {} do
		if x ~= "salto" or (d.schwebt and d.gehege) then table.insert(l, x) end -- Salto nur im Flug
	end
	if FLACKERT[art] then
		d.licht = m:FindFirstChildWhichIsA("PointLight", true)
		d.hell = d.licht and d.licht.Brightness
	end
	d.gesten = l
	d.naechste = os.clock() + rng:NextNumber(0.5, 6)
	-- Augen fuer das Blinzeln (gleiche Masse wie in der Enthuellung)
	local a = K.AUGEN[art]
	local fell = LID[m:GetAttribute("Mutation")] or (a and a.fell)
	if a and fell and (gl.Head or gl.Face or art == "Kuerbisfledermaus") then
		local H = h - 0.5 -- h zaehlt die untere Haelfte der unsichtbaren "Wurzel" mit
		d.augen = { fell = fell, glied = if art == "Geschenkmimik" then "Body" elseif gl.Head then "Head" elseif gl.Face then "Face" else "Body" }
		for i, x in ipairs(a) do -- 3 und 4 = zweiter Kopf, beim Zerberus 3/4 links und 5/6 rechts
			d.augen[i] = { glied = if gl.FuehlerL and art == "Leuchtkrabbe" then (if x[1] > 0 then "FuehlerR" else "FuehlerL") elseif gl.HeadL then (if i > 4 then "HeadR" elseif i > 2 then "HeadL" else nil) elseif i > 2 and gl.Head2 then "Head2" else nil, cf = CFrame.lookAlong(V(x[1] * H, H / 2 + x[2] * H, x[3] * H), V(x[6], x[7], x[8]).Unit), b = x[4] * H * 0.96, h = x[5] * H * 1.02 }
		end
	end
	daten[m] = d
	m.Destroying:Once(function()
		daten[m] = nil
		if d.ordner then d.ordner:Destroy() end
	end)
	return d
end

-- ---------- Lider ----------
local function liderSetzen(d, zu, basis, skala, andere)
	local an = zu > 0.04
	if not an and not d.liderAn then return end
	if not d.ordner then
		d.ordner = Instance.new("Folder")
		d.ordner.Parent = lider
		for i = 1, #d.augen do
			for _, n in { "lid", "strich" } do
				local p = Instance.new("Part")
				p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Material = true, false, false, false, false, Enum.Material.SmoothPlastic
				p.Color = if n == "lid" then d.augen.fell else d.augen.fell:Lerp(Color3.new(), 0.62)
				p.Parent = d.ordner
				d.augen[i][n] = p
			end
		end
	end
	d.liderAn = an
	for i = 1, #d.augen do
		local a = d.augen[i]
		local basis = if an and a.glied then andere(a.glied) else basis
		local tr = if an then 0 else 1
		a.lid.Transparency, a.strich.Transparency = tr, tr
		if an then
			local cf = basis * CF(a.cf.Position * skala) * a.cf.Rotation
			local b, ho, ti = a.b * skala, a.h * skala, max(0.02, 0.012 * d.h * skala)
			local hh = max(0.05, ho * zu)
			a.lid.Size, a.lid.CFrame = V(b, hh, ti), cf * CF(0, (ho - hh) / 2, -ti * 0.5)
			a.strich.Size, a.strich.CFrame = V(b, max(0.03, ho * 0.12), ti * 1.25), cf * CF(0, ho / 2 - hh, -ti * 0.5)
		end
	end
end

-- ---------- Haltung berechnen ----------
local NULL = { "y", "seit", "vor", "luft", "nick", "gier", "roll", "kg", "kn", "kr", "kz", "schw", "schwH", "ohr", "maul", "lid", "flug", "schlag", "sitz", "hoch", "frei", "pfote", "pfoteZ", "pfoteY", "arm", "hals", "zange", "flamm", "laterne", "arme", "innen", "tritt", "takt", "stachel", "solo", "kg2", "kn2", "kr2", "maul2", "deckel", "zunge", "zungeG", "glocke", "kette", "geist", "tief", "leib", "ruessel", "ruessel2", "ruesselG", "knL", "knR", "kgL", "kgR", "maulL", "maulR", "zangeL", "zangeR", "puff", "dreher", "koralle", "flosse", "krone", "armH", "armV", "armW", "greif" }

local function haltung(d, piv, t, dt, spieler)
	local P = d.P
	for _, k in NULL do P[k] = 0 end
	local tr = d.traege
	-- Tempo und Drehung aus der Bewegung des Models
	if d.gehege and dt > 0 then
		local weg = piv.Position - d.pos
		local v = V(weg.X, 0, weg.Z).Magnitude / dt
		local bl = piv.LookVector
		local dreh = math.asin(clamp(d.blick:Cross(bl).Y, -1, 1)) / dt -- + = links herum
		if v > 40 then v, dreh = 0, 0 end -- versetzt, nicht gelaufen
		local a = 1 - math.exp(-dt * 10)
		d.v += (v - d.v) * a
		d.dreh += (dreh - d.dreh) * a
		d.pos, d.blick = piv.Position, bl
	end
	local ziel = clamp(d.v / 1.2 + abs(d.dreh) / 1.6, 0, 1)
	d.go += (ziel - d.go) * (1 - math.exp(-dt * 7))
	if d.go < 0.01 then d.go = 0 end
	local go, still = d.go, 1 - d.go
	local h = d.h

	-- im Stand: Atmen und Gewicht verlagern (Rauschen statt Sinus, damit sich nichts sichtbar wiederholt)
	local atem = sin(t * 2.1 / tr + d.ph)
	P.y += 0.009 * atem
	P.nick += 0.7 * atem
	P.kn -= 1.2 * sin(t * 2.1 / tr + d.ph - 0.7)
	P.schlag += 3 * sin(t * 2.1 / tr + d.ph - 0.4)
	local last = clamp(math.noise(t * 0.22, d.ph) * 2.4, -1, 1)
	P.seit += 0.018 * last * still
	P.roll -= 2.2 * last * still
	P.gier += 3 * math.noise(t * 0.16, d.ph + 20) * still

	-- Blick: springt zu einem neuen Ziel und bleibt dort eine Weile
	if t > d.sieh then
		d.sieh = t + rng:NextNumber(1.2, 4.5) * tr
		d.spieler = spieler ~= nil and rng:NextNumber() < 0.4
		d.siehG, d.siehN = rng:NextNumber(-32, 32), rng:NextNumber(-8, 10)
	end
	local bg, bn = d.siehG, d.siehN
	if d.spieler and spieler then
		local r = piv:PointToObjectSpace(spieler)
		local g = math.deg(math.atan2(-r.X, -r.Z))
		if abs(g) < 100 and r.Magnitude < 45 then
			bg = clamp(g, -42, 42)
			bn = clamp(math.deg(math.atan2(r.Y - h * 0.75, V(r.X, 0, r.Z).Magnitude)), -14, 16)
		end
	end
	bg, bn = bg * (still * 0.75 + 0.25), bn * still
	bg += clamp(math.deg(d.dreh) * 0.22, -26, 26) -- in die Kurve schauen

	-- Gesten nur im Stand
	if d.geste then
		local u = (t - d.geste.t0) / d.geste.dauer
		if u >= 1 or (go > 0.6 and not d.geste.fest) then
			d.geste, d.naechste = nil, t + rng:NextNumber(1.2, 5) * tr
		else
			local g = table.clone(P)
			d.geste.f(u, g, d.geste, t)
			for k, x in g do P[k] += (x - P[k]) * (if d.geste.fest then 1 else still) end
			if d.geste.f == GESTE.schnuppern[3] or d.geste.f == GESTE.umsehen[3] or d.geste.f == GESTE.picken[3] or d.geste.f == GESTE.kopfdrehen[3] then
				local e = 1 - huelle(u, 0.2)
				bg *= e
				bn *= e
			end
		end
	elseif t > d.naechste and go < 0.05 then
		neueGeste(d, t)
	end

	-- Gang: die Phase folgt dem Weg, dadurch rutschen die Fuesse nicht
	local D = if d.gang == "huepf" then 0.4 * h + 1.1 elseif d.gang == "robbe" then 0.5 * h else 2 * d.schritt / d.stand
	local rate = (d.v / d.skala + abs(d.dreh) * 0.35 * h) / D
	d.weg = (d.weg + min(rate, 3.4) * dt) % 1
	local p = d.weg
	local w2 = 2 * pi * p
	if go > 0 and not d.schwebt then
		if d.gang == "huepf" then
			local a = clamp((p - 0.26) / 0.74, 0, 1)
			local boden = clamp(p / 0.26, 0, 1)
			P.luft += 0.2 * 4 * a * (1 - a) * go
			P.vor -= (a - p) * D / h * go
			P.y -= 0.05 * sin(pi * boden) * go
			P.nick += (if a > 0 then 13 * cos(pi * a) else -13 * cos(pi * boden)) * go
			P.ohr += (12 * sin(pi * a)) * go
			d.sprung = a
		elseif d.gang == "robbe" then
			P.luft += 0.05 * max(0, sin(w2)) * go
			P.nick += 9 * sin(w2 + 0.6) * go
			P.kn += 6 * sin(w2 - 0.6) * go
			P.schwH -= 12 * sin(w2 - 0.8) * go
		elseif d.gang == "schlange" then
			P.gier += 9 * sin(w2) * go
			P.seit += 0.05 * sin(w2 + 1) * go
			P.kg -= 7 * sin(w2 - 0.5) * go
		elseif d.gang == "watschel" then
			local hochbein = d.schritt > 0.13 * h or d.art == "Rosenpfau" or d.art == "Phoenix"
			P.roll += (if hochbein then 2.6 else 7) * sin(w2) * go
			P.gier += (if hochbein then 2 else 5) * cos(w2) * go
			P.y += 0.018 * abs(cos(w2)) * go
			P.nick -= 2 * go
			if d.art == "Phoenix" then P.schlag += 4 * sin(2 * w2) * go end -- Fluegel federn bei jedem Schritt
			if d.art == "Magmaraptor" then -- Lauf eines Raubsauriers: Kopf ruhig und tief, Schwanz als Gegengewicht
				P.nick -= 5 * go
				P.kn += (3 + 1.5 * sin(2 * w2 + 0.6)) * go
				P.schw += 10 * cos(w2) * go
				P.arm -= 9 * cos(w2) * go
			elseif d.art ~= "Yeti" and d.art ~= "Fluchbaumbaer" and d.art ~= "Gargoyle" and d.art ~= "Steinwaechtertitan" then P.kz -= 0.035 * sin(2 * w2) * go P.kn -= 3 * sin(2 * w2 + 0.6) * go end -- Vogelnicken
			P.arm += 15 * cos(w2) * go
		else
			local g = if d.gang == "krabbel" or d.gang == "kriech" then 0.4 else 1
			P.y += 0.014 * cos(2 * w2 + 0.6) * go * g
			P.roll += 1.9 * sin(w2) * go * g
			P.gier += 2.2 * cos(w2) * go * g
			P.nick += 1.5 * sin(2 * w2) * go * g
			P.kn += (2.6 * sin(2 * w2 + 2.4) - 3) * go
			P.schw += 9 * sin(w2 - 0.8) * go
			P.arm += 5 * sin(w2) * go
			if d.art == "Lavasalamander" then -- Echse schlaengelt sich vorwaerts
				P.gier += 6 * cos(w2) * go
				P.kg -= 8 * cos(w2) * go
				P.schw -= 13 * cos(w2 - 0.7) * go
			end
		end
	end
	if d.schwebt and d.gehege then
		local f = t * 13 / tr + d.ph
		P.flug += 8
		if d.art == "Rissrochen" or d.art == "Sternenfresserwal" then -- gleitet: langsame, grosse Fluegelschlaege, der Schwanz zieht nach
			local wal = d.art == "Sternenfresserwal"
			local w = t * (if wal then 1.05 else 1.9) * (1 + 0.5 * go) + d.ph
			P.flug -= if wal then 8 else 6
			P.schlag += (if wal then 9 else 15) * sin(w)
			P.y += (if wal then 0.05 else 0.12) * sin(w - 0.6)
			P.nick += (if wal then 3 else 4) * cos(w - 0.6) + 5 * go
			P.kn += 2 * cos(w - 1.1)
			P.schwH -= (if wal then 10 else 7) * sin(w - 1.3)
		elseif d.art == "Stachelkugelfisch" or d.art == "Seedrache" then -- schwimmt durch die Luft: kleine schnelle Flossen, weiches Auf und Ab
			local w = t * 1.7 / tr + d.ph
			P.flug -= 5
			P.schlag += (if d.art == "Seedrache" then 15 else 19) * sin(f * 1.25)
			P.y += 0.05 * sin(w)
			P.nick += 3.5 * cos(w)
			P.schw += (7 + 9 * go) * sin(t * (3.2 + 3 * go) + d.ph)
			P.schwH -= 6 * cos(w - 0.8)
		else
			P.schlag += 30 * sin(f)
			P.y -= 0.018 * sin(f - 0.5)
		end
		P.nick -= 10 * go
		P.kn += 7 * go
		P.roll += clamp(math.deg(d.dreh) * 0.1, -12, 12) + 2 * sin(t * 1.3 + d.ph)
	end

	-- Federn: Kopf dreht zuegig und kommt weich an, Schwanz und Ohren schwingen nach
	local k = 75 / (tr * tr)
	local c = 1.7 * math.sqrt(k)
	if d.glieder.Head2 then -- zweiter Kopf: macht allgemeine Gesten mit, schaut sonst fuer sich
		if t > (d.sieh2 or 0) then
			d.sieh2 = t + rng:NextNumber(1, 4) * tr
			d.g2, d.n2 = rng:NextNumber(-30, 30), rng:NextNumber(-8, 10)
			d.f2g, d.f2n = d.f2g or neueFeder(), d.f2n or neueFeder()
		end
		local mit = 1 - P.solo
		local bl = (1 - P.solo) * (0.25 + 0.75 * still)
		P.kg2 += 0.8 * P.kg * mit + feder(d.f2g, d.g2 * bl, k, c, dt)
		P.kn2 += 0.8 * P.kn * mit + feder(d.f2n, d.n2 * bl, k, c, dt)
		P.maul2 += P.maul * mit
		bg *= mit
		bn *= mit
	end
	if d.glieder.HeadL then -- Zerberus: die aeusseren Koepfe schauen fuer sich
		local mit = 1 - P.solo
		for _, x in { "L", "R" } do
			local f = d[x]
			if not f then f = { t = 0, g = 0, n = 0, fg = neueFeder(), fn = neueFeder() } d[x] = f end
			if t > f.t then f.t, f.g, f.n = t + rng:NextNumber(1, 4) * tr, rng:NextNumber(-6, 20) * (if x == "L" then 1 else -1), rng:NextNumber(-7, 9) end
			P["kg" .. x] += 0.25 * P.kg * mit + feder(f.fg, f.g * mit, k, c, dt)
			P["kn" .. x] += 0.7 * P.kn * mit + feder(f.fn, f.n * mit, k, c, dt)
			P["maul" .. x] += 0.8 * P.maul * mit
		end
		bg *= 0.35 * mit
		bn *= mit
	end
	P.kg += feder(d.kg, bg, k, c, dt)
	P.kn += feder(d.kn, bn, k, c, dt)
	P.kr += feder(d.kr, -bg * 0.12 + 4 * math.noise(t * 0.3, d.ph + 40), k, c, dt)
	P.gier += 0.14 * d.kg.x * still -- Rumpf geht ein wenig mit
	local wedel = if WEDELT[d.art] then 20 * sin(t * 11) * clamp(math.noise(t * 0.25, d.ph + 60) * 3 + (if d.spieler then 0.5 else 0), 0, 1) else 0
	local pendel = 11 * sin(t * 1.15 / tr + d.ph) * (0.6 + math.noise(t * 0.2, d.ph + 80)) + 9 * math.noise(t * 0.5, d.ph + 90)
	P.schw += wedel + pendel * (0.4 + 0.6 * still) + feder(d.schw, clamp(-math.deg(d.dreh) * 0.25, -25, 25), 40, 6, dt)
	P.schwH += 4 * math.noise(t * 0.35, d.ph + 70) + feder(d.schwH, P.luft * -90, 60, 7, dt)
	P.ohr += feder(d.ohr, clamp(d.kg.v * 0.05, -10, 10) + P.luft * 60, 90, 8, dt)

	if d.gang == "schlange" and not d.schwebt then -- liegt breit auf dem Boden: nicht kippen
		P.roll *= 0.15
		P.nick *= 0.15
		P.y = max(P.y, 0) * 0.5
	end
	if d.gang == "kriech" then -- Krake: der Koerper bleibt fast gerade, sonst taucht ein Arm in den Boden
		P.roll *= 0.3
		P.nick *= 0.3
		P.gier *= 0.6
	end
	d.schw2 += (P.schw - d.schw2) * (1 - math.exp(-dt * 6)) -- Schwanzspitze folgt spaeter

	-- Blinzeln, manchmal doppelt
	if t > d.blinz + 0.18 then d.blinz = t + (if rng:NextNumber() < 0.18 then 0.12 else rng:NextNumber(1.8, 5.5)) end
	if t > d.blinz then P.lid = max(P.lid, sin(pi * clamp((t - d.blinz) / 0.18, 0, 1)) ^ 0.6) end
	return P
end

-- ---------- Drehung der einzelnen Glieder ----------
local function glied(d, key, g, P, t, h)
	local seite = g.seite
	if d.glieder.Head2 and (key == "Head" or key == "Head2") then -- lange Haelse nebeneinander: nicht ineinander drehen
		local zwei = key == "Head2"
		local mitte, halb = (P.kg + P.kg2) * 0.25, max((P.kg - P.kg2) * 0.25, -11)
		local kn = if zwei then P.kn2 else P.kn
		local eigen = sin(t * (if zwei then 1.05 else 0.85) + d.ph)
		return W(0, rad(mitte + (if zwei then -halb else halb) - P.gier * 0.4), 0) * W(rad(kn * 0.7 + 1.8 * eigen - P.nick * 0.6 - P.hoch * 0.6), 0, rad((if zwei then P.kr2 else P.kr) * 0.7 - P.roll * 0.5 + 1.2 * eigen))
	elseif key == "HeadL" or key == "HeadR" then
		local x = key:sub(5)
		local eigen = sin(t * (if x == "L" then 1.05 else 0.83) + d.ph)
		local kg = if x == "L" then clamp(P.kgL, -9, 26) else clamp(P.kgR, -26, 9)
		return W(0, rad(kg - P.gier * 0.4), 0) * W(rad(P["kn" .. x] * 0.75 + 1.6 * eigen - P.nick * 0.5), 0, rad(P.kr * 0.4 - P.roll * 0.5 + 1.2 * eigen))
	elseif key == "Head" and d.art == "Sternenfresserwal" then -- kein Hals: nur wenig drehen, sonst klafft hinter dem Kopf ein Spalt
		return W(rad(P.kn * 0.45 - P.nick * 0.15), rad(P.kg * 0.22), rad(P.kr * 0.3))
	elseif key == "Head" and d.glieder.HeadL then -- mittlerer Kopf hat wenig Platz zur Seite
		return W(0, rad(clamp(P.kg, -13, 13) - P.gier * 0.4), 0) * W(rad(P.kn * 0.8 + 1.3 * sin(t * 0.95 + d.ph) - P.nick * 0.6 - P.hoch * 0.6), 0, rad(P.kr * 0.5 - P.roll * 0.5))
	elseif key == "JawL" or key == "JawR" then
		return W(rad(-P["maul" .. key:sub(4)] - 1.5 - 1.5 * sin(t * 1.7 / d.traege + d.ph + (if key == "JawL" then 1 else 3))), 0, 0)
	elseif key == "Head" and d.art == "Geschenkmimik" then -- der Deckel: klappt am Scharnier hinten
		return W(rad(clamp(P.deckel + 0.25 * P.kn + 2.2 * sin(t * 1.9 / d.traege + d.ph), -14, 15)), 0, rad(0.2 * P.kr))
	elseif key == "Zunge" then
		return W(0, rad(P.zungeG + 0.3 * P.kg + 5 * sin(t * 1.3 + d.ph)), 0) * W(rad(P.zunge + 3.5 * sin(t * 2.1 + d.ph)), 0, 0)
	elseif key == "Glocke" then -- pendelt am Kettenring nach
		return W(rad(-P.nick + 3 * sin(t * 1.7 + d.ph) + 7 * d.go * sin(4 * pi * d.weg)), 0, rad(-P.roll + P.glocke + 4 * sin(t * 1.4 + d.ph) + clamp(-d.kg.v * 0.1, -14, 14)))
	elseif key:sub(1, 5) == "Kette" then -- haengt an der Brust und pendelt nach
		return W(rad(-P.nick - P.hoch + 4 * sin(t * 1.6 + d.ph + seite) + 9 * d.go * sin(4 * pi * d.weg + seite)), 0, rad(-P.roll + P.kette + 3 * sin(t * 1.3 + d.ph - seite) + clamp(-d.kg.v * 0.08, -10, 10)))
	elseif key == "Ruessel" then
		return W(rad(P.ruessel - P.kn * 0.5 + 4 * sin(t * 0.9 + d.ph)), rad(P.ruesselG), rad(5 * sin(t * 0.7 + d.ph + 1) + P.schw * 0.25))
	elseif key == "Ruessel2" then
		return W(rad(P.ruessel2 + 7 * sin(t * 0.9 + d.ph - 0.8)), 0, rad(6 * sin(t * 0.7 + d.ph)))
	elseif key == "Jaw2" then
		return W(rad(-P.maul2 - 1.5 - 1.5 * sin(t * 1.8 / d.traege + d.ph + 2)), 0, 0)
	elseif key == "Stacheln" then -- Blitz-Igel: straeuben sich
		return CF(0, (0.045 * P.stachel + 0.002 * sin(t * 2.1 / d.traege + d.ph)) * h, -0.012 * P.stachel * h) * W(rad(-6 * P.stachel - P.nick * 0.2), 0, rad(P.roll * 0.3 + 0.8 * P.stachel * sin(t * 43)))
	elseif key == "Head" or key == "Face" then
		local a = if d.glieder.Neck and key == "Head" then 0.65 else 1
		-- Kopf gleicht die Rumpfbewegung zum Teil aus
		return CF(0, 0, P.kz * h) * W(0, rad(P.kg * a - P.gier * 0.5), 0) * W(rad(P.kn * a - P.hals * 0.8 - P.nick * 0.6 - P.sitz * 0.7 - P.hoch * 0.6), 0, rad(P.kr - P.roll * 0.6))
	elseif key == "Neck" then
		return W(rad(P.hals + P.kn * 0.35 + 2 * sin(t * 0.9 + d.ph)), rad(P.kg * 0.35), rad(3 * sin(t * 0.7 + d.ph)))
	elseif key == "Jaw" then
		return W(rad(-P.maul - 1.5 - 1.5 * sin(t * 2.1 / d.traege + d.ph)), 0, 0)
	elseif key == "Tail" and d.art == "Rosenpfau" then -- Pfauenrad: neigen und zittern
		local z = max(0, math.noise(t * 0.3, d.ph + 55)) * 2.2 * sin(t * 30)
		return W(rad(2.5 * sin(t * 0.9 + d.ph)), 0, rad(P.schw * 0.12 + z))
	elseif key == "Tail" and d.art == "Phoenix" then -- Schleppe reicht bis zum Boden: nur nach oben
		return W(rad(-P.nick - max(0.5, P.schwH + 2.5)), rad(P.schw * 0.5), rad(P.schw * 0.12))
	elseif key == "Tail" and d.art == "Laternenratte" then -- die Laterne haengt ueber dem Ruecken: kaum nicken
		return W(rad(-P.schwH * 0.25), rad(P.schw), rad(P.schw * 0.2))
	elseif key == "Laterne" then -- haengt am Haken und pendelt nach
		return W(rad(-P.nick + P.schwH * 0.25 + 5 * sin(t * 1.9 + d.ph) + 5 * d.go * sin(4 * pi * d.weg)), 0, rad(-P.roll - P.schw * 0.2 + P.laterne + 6 * sin(t * 1.5 + d.ph) + clamp(-d.schw.v * 0.12, -14, 14)))
	elseif key == "Tail" and (d.art == "Schattenwolf" or d.art == "Geisterpferd") then -- Schweif reicht bis zum Boden: nur nach oben
		return W(rad(-P.nick - P.hoch * 0.8 - max(0.5, P.schwH + 2.5)), rad(P.schw * 0.8), rad(P.schw * 0.15))
	elseif key == "Mane" and d.art == "Geisterpferd" or key == "Maehne" and (d.art == "Schattenwolf" or d.art == "Blitzpanther") then -- weht weich, kein Feuer
		local s = if key == "Mane" then 2.6 * (1 + 0.8 * P.flamm + 0.6 * d.go) else 1.1
		return W(rad(s * (sin(t * 2.3 + d.ph) - 1) * 0.6 - P.ohr * 0.12), rad(s * sin(t * 1.7 + d.ph + 1)), rad(s * 0.7 * sin(t * 2.9 + d.ph)))
	elseif key == "Tail2" then
		return W(rad(-P.schwH * 0.6), rad(d.schw2 * 1.1), rad(d.schw2 * 0.3))
	elseif key == "Flamme" or key == "Maehne" then -- Feuer flackert, bei Aufregung staerker
		local s = (if key == "Flamme" then 5 else 1.8) * (1 + 1.4 * P.flamm)
		return W(rad(s * math.noise(t * 5, d.ph) * 2 + P.ohr * 0.15), rad(s * math.noise(t * 4, d.ph + 11) * 2 + (if key == "Flamme" then P.schw * 0.5 else 0)), rad(s * math.noise(t * 6, d.ph + 23) * 2))
	elseif key:sub(1, 5) == "Zange" then
		return W(rad((if key == "ZangeR" then P.zangeR elseif key == "ZangeL" then P.zangeL else 0) + (if d.art == "Leuchtkrabbe" then 2.5 * sin(t * 1.6 + d.ph + seite) + 2 else 0)), rad(-seite * (P.zange + 3 + 4 * math.noise(t * 0.7, d.ph + 5) * 2)), 0)
	elseif g.spitze then -- Armspitze der Krake: kringelt sich auf und zu und folgt dem Arm etwas spaeter; aufliegende Spitzen nur zur Seite und nach oben
		local w = t * 1.25 / d.traege + d.ph + g.phase - 1.1
		local gang = 2 * pi * d.weg + g.phase * 2 - 0.9
		local welle = sin(t * 5 + g.phase * 2 - 1)
		local hebt = 9 * max(0, sin(gang)) * d.go + P.armW * (0.4 + 0.4 * welle)
		if g.boden then hebt += 1.5 + 1.5 * sin(w) + max(0, P.armH) * 0.3 else hebt += 8 * sin(w) + P.armH * 0.5 + P.armV * 0.6 end
		return CFrame.Angles(0, rad((if g.boden then 5 else 8) * sin(w * 0.8 + 0.3) + 0.5 * P.armW * sin(t * 5 + g.phase * 2 + 0.3) - 7 * cos(gang) * d.go + seite * P.greif * 0.7 - P.dreher * 0.6), 0) * CFrame.fromAxisAngle(g.achse, rad(hebt))
	elseif g.achse then -- Krakenarm: anheben, zur Seite schwingen; aufliegende Arme gleichen die Hoehe des Koerpers aus
		local w = t * 1.25 / d.traege + d.ph + g.phase
		local gang = 2 * pi * d.weg + g.phase * 2
		local hebt = P.armW * (0.5 + 0.5 * sin(t * 5 + g.phase * 2)) + 11 * max(0, sin(gang)) * d.go
		local quer = 3 * sin(w * 0.8 + 1) + 0.5 * P.armW * sin(t * 5 + g.phase * 2 + 1.3) - 10 * cos(gang) * d.go + seite * P.greif * (0.5 + 0.5 * cos(g.phase)) - P.dreher
		if g.boden then
			hebt += max(0, P.armH) * 0.35 + 1.2 + 1.2 * sin(w) - math.deg(math.atan((P.y + P.luft) * h / g.weit))
		else
			hebt += P.armH + P.armV + 5 * sin(w) - 3
		end
		return CFrame.Angles(0, rad(quer), 0) * CFrame.fromAxisAngle(g.achse, rad(hebt))
	elseif key == "FlosseL" or key == "FlosseR" then -- Wal: rudert langsam
		return W(rad(P.schlag * 0.5), rad(-seite * P.schlag * 0.3), rad(seite * (P.flug * 0.6 + P.schlag)))
	elseif key == "Hinterleib" then -- Spinne: atmet, wippt beim Laufen
		return W(rad(1.6 * sin(t * 1.7 / d.traege + d.ph) - P.nick * 0.5 + 2.5 * d.go * sin(4 * pi * d.weg) - P.leib), rad(P.schw * 0.25), rad(-P.roll * 0.4))
	elseif key:sub(1, 4) == "Zahn" then -- Beisszangen
		return W(rad(-P.zange * 0.5), 0, rad(seite * (1.5 + 3 * math.noise(t * 0.9, d.ph + seite) + P.zange * 0.7)))
	elseif key == "Neck2" then
		return W(rad(P.hals * 0.6 + P.kn * 0.2 + 1.6 * sin(t * 0.9 + d.ph - 0.8)), rad(P.kg * 0.25), rad(2 * sin(t * 0.7 + d.ph - 0.8)))
	elseif d.art == "Voidwurm" and key:sub(1, 4) == "Tail" then -- liegt auf dem Boden: eine Welle laeuft nach hinten, nur die Spitze hebt sich
		local nr = tonumber(key:sub(5)) or 1
		return W(rad(if nr >= 3 then -max(0, P.schwH) * 0.5 - 1 - sin(t * 1.1 + d.ph) else 0), rad(P.schw * 0.3 + (4 + 9 * d.go) * sin(t * 1.5 + 2 * pi * d.weg * d.go - nr * 0.9 + d.ph)), 0)
	elseif key == "Flosse" then
		return W(0, rad(P.schw * 0.12), rad(P.flosse - P.roll * 0.4 - P.schw * 0.25 + 2.2 * sin(t * 1.4 + d.ph)))
	elseif key == "Korallen" then -- wiegen sich wie in der Stroemung
		return W(rad(0.8 * sin(t * 1.1 + d.ph) + 2.2 * P.koralle * sin(t * 4)), 0, rad(1.1 * sin(t * 0.9 + d.ph + 1) + 3 * P.koralle * sin(t * 3.1)))
	elseif key == "Krone" then
		return CF(0, 0.004 * P.luft * h, 0) * W(rad(0.6 * sin(t * 1.9 + d.ph)), 0, rad(0.8 * sin(t * 1.6 + d.ph) + 1.6 * P.krone))
	elseif key:sub(1, 4) == "Tail" then
		return W(rad(-P.schwH), rad(P.schw), rad(P.schw * 0.25))
	elseif key:sub(1, 3) == "Ear" then
		-- jedes Ohr zuckt fuer sich
		local z = d.zuck[key]
		if not z or t > z + 0.4 then z = t + rng:NextNumber(0.8, 6) d.zuck[key] = z end
		local u = clamp((t - z) / 0.4, 0, 1)
		local zuck = sin(u * pi * 4) * (1 - u) * 15
		return W(rad(P.ohr * 0.8 + zuck * 0.3), rad(seite * zuck * 0.5), rad(-seite * (P.ohr * 0.5 + max(zuck, -4))))
	elseif key:sub(1, 4) == "Wing" then
		if d.art == "Kristallmotte" or d.art == "Leuchtfledermaus" then -- grosse Flaechen nach vorn: klappen auch um die Hochachse
			return W(0, rad(-seite * P.schlag * 0.9), rad(seite * P.schlag * 0.35))
		end
		return W(0, rad(-seite * P.schlag * 0.25), rad(seite * (P.flug + P.schlag)))
	elseif key:sub(1, 6) == "Antenn" or key:sub(1, 7) == "Fuehler" then
		return W(rad(P.kn * 0.3 + 6 * sin(t * 1.7 + d.ph)), 0, rad(seite * 6 * math.noise(t * 0.8, d.ph + seite) * 2 - P.kg * 0.15))
	elseif key:sub(1, 3) == "Arm" then -- Yeti-Arme schwingen gegen die Beine, Skorpion-Scheren greifen
		return W(rad(P.arm * -seite + P.arme + 2.5 * sin(t * 1.1 + d.ph + seite)), rad(seite * 6 * math.noise(t * 0.5, d.ph + seite * 3)), rad(-seite * P.innen))
	elseif key:sub(1, 5) == "Lampe" then
		return W(rad(-P.nick * 1.5 + 7 * sin(t * 1.5 + d.ph)), 0, rad(-P.roll * 1.5 + 6 * sin(t * 1.2 + d.ph + seite)))
	elseif key == "Cape" then
		return W(rad(1.6 * sin(t * 1.0 + d.ph) - 1 - 2 * d.go), 0, rad(-P.roll * 0.3))
	elseif key:sub(1, 4) == "Foot" or (key:sub(1, 3) == "Leg" and d.schwebt and d.gehege) then -- baumeln im Flug
		return W(rad(-14 * d.go + 5 * sin(t * 2.3 + d.ph + seite)), 0, 0)
	end
	return nil
end

-- Bein: der Fuss steht (oder schwingt im Schritt), die Huefte folgt dem Rumpf
local function bein(d, g, P, B, h)
	local fuss = g.fuss
	local ziel = fuss + V(0, 0, 0)
	local go, S = d.go, d.schritt
	if go > 0 then
		if d.gang == "huepf" then
			local a = d.sprung or 0
			local z = if a > 0 then (if g.vorn then -0.9 * sin(pi * min(a * 1.1, 1)) else cos(pi * a) * sin(pi * a) * 2) else 0
			ziel += V(0, 0, z * S * go)
		else
			local u = (d.weg + g.versatz) % 1
			local st = d.stand
			local seitw = clamp(math.deg(d.dreh) / 90, -1, 1) * (1 - clamp(d.v / 2, 0, 1)) -- auf der Stelle drehen: kleinere Schritte
			local s = S * go * (1 - 0.5 * abs(seitw))
			if u < st then
				ziel += V(0, 0, s * (2 * u / st - 1)) -- am Boden: Fuss bleibt stehen, Koerper zieht vorbei
			else
				local q = (u - st) / (1 - st)
				ziel += V(0, sin(pi * q) * (if g.kurz then 0.05 * h else 0.28 * g.lang) * go, s * (1 - 2 * weich(q)))
			end
		end
	end
	if P.pfote ~= 0 and g.vorn and g.seite == P.pfote then ziel += V(0, 0.3 * g.lang * P.pfoteY, 0.4 * g.lang * P.pfoteZ) end
	ziel += V(0, P.luft * h, P.vor * h * (if d.gang == "huepf" then go else 0))
	if g.vorn and P.frei > 0 then ziel = ziel:Lerp(B * fuss, P.frei) end
	if g.vorn and P.tritt > 0 and d.art == "Vielaugenspinne" then -- Drohgeste: Vorderbeine zeigen nach vorn oben
		ziel = ziel:Lerp(B * (g.dp + V((fuss.X - g.dp.X) * 0.8, g.lang * (0.55 + 0.22 * sin(P.takt + g.seite * 1.5)), -g.lang * 1.1)), P.tritt)
	elseif g.vorn and P.tritt > 0 then -- Vorderhufe schlagen in der Luft
		ziel = ziel:Lerp(B * (fuss + V(0, g.lang * (0.34 + 0.14 * sin(P.takt + g.seite * 1.5)), -g.lang * (0.42 + 0.2 * cos(P.takt + g.seite * 1.5)))), P.tritt)
	end
	local huefte = B * g.dp
	local alt, neu = fuss - g.dp, ziel - huefte
	if neu.Magnitude < 0.05 then return B end
	local r = CFrame.fromRotationBetweenVectors(alt.Unit, neu.Unit)
	if g.kurz then r = CFrame.identity:Lerp(r, 0.35) end
	return CF(ziel) * r * CF(-fuss)
end

local teile, ziele = {}, {}
RunService.RenderStepped:Connect(function(dtBild)
	local kp = cam.CFrame.Position
	local t = os.clock()
	bild += 1
	table.clear(teile)
	table.clear(ziele)
	local ich = Players.LocalPlayer.Character
	local kopf = ich and ich:FindFirstChild("Head")
	local spieler = kopf and kopf.Position
	for i, m in CS:GetTagged("PetIdle") do
		if not m:IsA("Model") or not m:IsDescendantOf(workspace) then continue end
		local piv = m:GetPivot()
		local fern = (piv.Position - kp).Magnitude
		if fern > WEITE then
			if daten[m] and daten[m].liderAn then liderSetzen(daten[m], 0) end -- sonst bleiben halb geschlossene Lider stehen
			continue
		end
		local d = daten[m] or vorbereiten(m)
		if not d then continue end
		d.rest += dtBild
		if fern > WEITE_VOLL and (bild + i) % 2 == 0 then continue end
		local dt = min(d.rest, 0.05)
		local echt = d.rest
		d.rest = 0
		if echt > 0.5 then d.pos, d.blick = piv.Position, piv.LookVector end -- war ausser Sicht
		local skala = m:GetScale()
		d.skala = skala
		local P = haltung(d, piv, t, max(dt, 1 / 240), if spieler and (spieler - piv.Position).Magnitude < 40 then spieler else nil)
		if d.licht then d.licht.Brightness = d.hell * max(0.2, 0.9 + 0.5 * math.noise(t * 2.6, d.ph) + 1.3 * P.flamm) end
		if P.geist > 0.01 or d.geistert then -- Schattenkatze loest sich kurz in Schatten auf
			d.geistert = P.geist > 0.01
			for _, g in d.glieder do for _, e in g.teile do e[1].LocalTransparencyModifier = min(0.94, P.geist) end end
		end
		local h = d.h
		-- Rumpf (alles im Modellraum bei Skala 1)
		local b = d.glieder.Body
		local mitte = if b then b.dp else V(0, h * 0.3, 0)
		local B = CF(mitte + V(P.seit * h, (P.y + P.luft - P.tief) * h, P.vor * h)) * W(rad(P.nick), rad(P.gier + P.dreher), rad(P.roll)) * CF(-mitte)
		if P.sitz ~= 0 then
			local q = V(0, mitte.Y, d.vorne)
			B = CF(q) * W(rad(P.sitz), 0, 0) * CF(-q) * B
		end
		if P.hoch ~= 0 then
			local q = V(0, mitte.Y * 0.6, d.hinten)
			B = CF(q) * W(rad(P.hoch), 0, 0) * CF(-q) * B
		end
		-- Kugelfisch: alle Teile wachsen um die Koerpermitte
		local pf = 1
		if P.puff ~= 0 or d.prall then
			pf = 1 + P.puff
			B = CF((B * (mitte * (1 - pf))) / pf) * B.Rotation -- Bild 1/pf kleiner, unten wird mit pf vergroessert
			for _, g in d.glieder do
				for _, e in g.teile do
					e[3] = e[3] or e[1].Size
					e[1].Size = e[3] * pf
				end
			end
			d.prall = P.puff ~= 0
		end
		local welt = {}
		local function gelenk(key)
			local w = welt[key]
			if w then return w end
			local g = d.glieder[key]
			if not g or key == "Body" then return B end
			if g.fuss and not (d.schwebt and d.gehege) then
				w = bein(d, g, P, B, h)
			else
				local basis = if g.eltern then gelenk(g.eltern) else B
				local r = glied(d, key, g, P, t, h)
				w = if r then basis * CF(g.dp) * r * CF(-g.dp) else basis
			end
			welt[key] = w
			return w
		end
		for key, g in d.glieder do
			local j = gelenk(key)
			local js = piv * CF(j.Position * skala * pf) * j.Rotation
			for _, e in g.teile do
				table.insert(teile, e[1])
				table.insert(ziele, js * (if pf == 1 then e[2] else CF(e[2].Position * pf) * e[2].Rotation))
			end
		end
		if d.augen and (fern < WEITE_AUGEN or d.liderAn) then
			local j = gelenk(d.augen.glied)
			liderSetzen(d, if fern < WEITE_AUGEN then P.lid else 0, piv * CF(j.Position * skala * pf) * j.Rotation, skala * pf, function(key)
				local j2 = gelenk(key)
				return piv * CF(j2.Position * skala * pf) * j2.Rotation
			end)
		end
	end
	if #teile > 0 then
		workspace:BulkMoveTo(teile, ziele, Enum.BulkMoveMode.FireCFrameChanged)
	end
end)
