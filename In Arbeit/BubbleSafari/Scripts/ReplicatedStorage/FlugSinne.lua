-- Bubble Safari: FlugSinne (ModuleScript). Nur fuer den Spieler, dem die Blase gehoert: feine Tempolinien und Lichtpunkte, die raeumlich an der Kamera vorbeiziehen (Bildmitte bleibt frei),
-- Stimmung des Bildes rund um den Abschuss und das Leiserwerden der uebrigen Geraeusche. "Ruhige Kamera" und "Weniger Lichtblitze" machen alles sanfter.
local Lighting = game:GetService("Lighting")
local RS = script.Parent
local Z = require(RS:WaitForChild("FlugTeile"))
local Buehne = require(RS:WaitForChild("Buehne"))
local H = Z.H
local stufe, weich = H.stufe, H.weich
local rgb, WEISS = Z.rgb, Z.WEISS
local rng = Random.new()
local pi2 = math.pi * 2
local S = {}
S.__index = S
-- linie: Farbe der Tempolinien; dunkel: so viel dunkler wird es vor dem Abschuss; ton, toen: Farbstich beim Aufladen und bei Energieimpulsen
local ART = {
	normal = { linie = WEISS, dunkel = 0.02, ton = WEISS, toen = 0 }, overcharge = { linie = rgb(190, 240, 255), dunkel = 0.09, ton = rgb(170, 220, 255), toen = 0.5 }, tornado = { linie = rgb(225, 243, 255), dunkel = 0.06, ton = rgb(215, 230, 255), toen = 0.3 },
	cosmic = { linie = rgb(220, 200, 255), dunkel = 0.15, ton = rgb(190, 150, 255), toen = 0.7 }, divine = { linie = rgb(255, 238, 190), dunkel = 0.1, ton = rgb(255, 226, 165), toen = 0.5 },
}
local TIEFE = 120

function S.neu(r)
	local c = ART[r.art]
	local s = setmetatable({ r = r, c = c, ruhig = Buehne.kameraRuhig() }, S)
	s.teil = H.teil(r.ordner, { Name = "Tempo" })
	s.linien, s.punkte = {}, {}
	for i = 1, math.ceil(44 * r.viel) do s.linien[i] = { o = Z.bild(s.teil, "linie", { LightEmission = 0.5, Brightness = 1.6, Color = Z.farbe(c.linie) }), z = rng:NextNumber(-10, TIEFE) } end
	for i = 1, math.ceil(18 * r.viel) do s.punkte[i] = { o = Z.bild(s.teil, "glanz", { LightEmission = 0.8, Brightness = 1.8, Color = Z.farbe(c.linie) }), z = rng:NextNumber(-10, TIEFE) } end
	s.farbe = H.neu("ColorCorrectionEffect", { Name = "FlugFarbe", Parent = Lighting })
	return s
end
local function wuerfeln(p)
	p.w, p.rad, p.v, p.l, p.b, p.da = rng:NextNumber(0, pi2), 8 + 26 * rng:NextNumber() ^ 0.8, rng:NextNumber(0.7, 1.35), rng:NextNumber(0.5, 1.2), rng:NextNumber(0.16, 0.38), rng:NextNumber(0.45, 1)
end
function S:bild(dt, a)
	local r, c, lz = self.r, self.c, self.r.lade
	local cam = workspace.CurrentCamera.CFrame
	-- Umgebung leiser: erst gedaempft, kurz vor dem Abschuss fast still, danach weich zurueck
	if a >= -lz and not self.leiser and not self.fertig then self.leiser = Buehne.daempfer() end
	if self.leiser then
		self.leiser(if a < 0 then 1 - 0.55 * weich(stufe(a, -lz, -lz * 0.4)) - 0.35 * stufe(a, -lz * 0.2, -lz * 0.1) else 0.1 + 0.9 * weich(stufe(a, 0.1, 1.3)))
		if a > 1.3 then self.leiser() self.leiser, self.fertig = nil, true end
	end
	local licht = if r.wenig then 0.2 else 1
	local vor = if a < 0 then 0.5 * r.sammeln + 0.5 * r.druck else 1 - stufe(a, 0, 0.12)
	local blitz = if a >= 0 then math.exp(-a * 13) * r.d.wucht * licht else 0
	local impuls = if a > 0.8 then math.max(r.entladung, 0.5 * r.laden) else 0
	self.farbe.Brightness = -c.dunkel * vor + 0.13 * blitz
	self.farbe.Contrast, self.farbe.Saturation = 0.08 * vor + 0.05 * blitz, -0.18 * vor * (c.dunkel / 0.1)
	self.farbe.TintColor = WEISS:Lerp(c.ton, c.toen * math.min(1, vor + 0.75 * impuls * (if r.wenig then 0.5 else 1)))

	-- Tempolinien und Lichtpunkte
	local m = math.min(1, r.mass)
	local da = if r.imFlug and not r.gelandet then stufe(a, 0.05, 0.3) * stufe(m, 0.3, 0.95) * (if self.ruhig then 0.5 else 1.15) * (1 + 0.4 * r.entladung) else 0
	if da < 0.02 then
		if self.an then
			self.an = false
			for _, l in { self.linien, self.punkte } do for _, p in l do Z.an(p.o, 0) end end
		end
		return
	end
	self.an = true
	self.teil.CFrame = CFrame.new(cam.Position)
	local weg = (45 + 215 * m) * (1 + 0.7 * r.entladung) * dt
	local f, q1, q2 = r.f, r.q1, r.q2
	for i, l in { self.linien, self.punkte } do
		for _, p in l do
			if not p.w then wuerfeln(p) end
			p.z -= weg * p.v
			if p.z < -12 then
				wuerfeln(p)
				p.z = TIEFE * rng:NextNumber(0.75, 1)
			end
			local ort = f * p.z + (q1 * math.cos(p.w) + q2 * math.sin(p.w)) * p.rad
			local rand = stufe(p.rad / math.max(p.z, 1), 0.4, 0.8) -- Bildmitte bleibt frei
			local s = da * p.da * rand * (1 - stufe(p.z, TIEFE * 0.7, TIEFE))
			if i == 1 then Z.linie(p.o, ort, ort + f * (2 + 13 * m * m + 10 * r.entladung) * p.l, p.b, s) else Z.zeig(p.o, ort, p.b * 2.4, s, cam.UpVector) end
		end
	end
end
function S:weg()
	if self.leiser then self.leiser() self.leiser = nil end
	self.farbe:Destroy()
end

return S
