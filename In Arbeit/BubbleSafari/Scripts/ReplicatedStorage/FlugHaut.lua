-- Bubble Safari: FlugHaut (ModuleScript). Schillernde Seifenhaut fuer die normale Blase und fuer OVERCHARGE. Beide haben sonst nur eine einfache Kugel; Tornado, Cosmic und Divine bringen ihre eigene Haut mit.
-- Gehoert zur Blase, waechst beim Pusten mit und bleibt bis zu ihrem Ende. Dadurch gibt es beim Start nichts auszutauschen.
local RS = script.Parent
local Z = require(RS:WaitForChild("FlugTeile"))
local H = Z.H
local zeig, rgb, WEISS = Z.zeig, Z.rgb, Z.WEISS
local S = {}
S.__index = S

function S.neu(r)
	local n = r.hautteil
	local s = setmetatable({ r = r, n = n, u = math.random() * 20, sicht = 1, da = 0, hell = 0 }, S)
	s.strom = r.art == "overcharge"
	if s.strom then
		s.film = Z.bild(n, "film", { LightEmission = 0.3, Brightness = 1.3, ZOffset = 0.1 })
		s.lage = Z.bild(n, "haut2", { LightEmission = 0.4, Brightness = 1.2, ZOffset = 0.05, Color = Z.farbe(rgb(90, 200, 255), rgb(120, 130, 255)) })
		s.rand = Z.bild(n, "rand", { LightEmission = 0.7, Brightness = 2.2, ZOffset = 0.2, Color = Z.farbe(rgb(70, 225, 255)) })
	else
		s.hinten = Z.bild(n, "haut2", { LightEmission = 0.1, Brightness = 1, ZOffset = -0.5 })
		s.lage1 = Z.bild(n, "haut1", { LightEmission = 0.15, Brightness = 1.2, ZOffset = 0.1 })
		s.lage2 = Z.bild(n, "haut2", { LightEmission = 0.3, Brightness = 1.25, ZOffset = 0.15 })
		s.rand = Z.bild(n, "rand", { LightEmission = 0.5, Brightness = 1.5, ZOffset = 0.18 })
		s.licht = Z.bild(n, "glanzlicht", { LightEmission = 0.8, Brightness = 1.6, ZOffset = 0.2 })
	end
	return s
end

-- da: 0..1, wie weit die Haut die alte Kugel schon ersetzt
function S:schritt(dt, da)
	local r = self.r
	local blase = r.blase
	self.u += dt
	local u = self.u
	local cam = workspace.CurrentCamera.CFrame
	self.sicht += ((blase:GetAttribute("Sicht") or 1) - self.sicht) * math.min(1, dt * 5)
	local gr = blase.Size
	local rad = math.min(gr.X, gr.Y, gr.Z) / 2
	local s = if rad > 0.03 then self.sicht * da else 0
	local zurKamera = cam.Position - r.pos
	local weit = math.max(zurKamera.Magnitude, rad + 0.5)
	local vor = math.min(rad + 0.05, weit - 0.3)
	local d = 2 * (weit - vor) * math.tan(math.asin(math.min(0.95, rad / weit))) -- trifft genau den Kugelrand
	local ort = zurKamera.Unit * vor
	local form = gr / (2 * rad + 0.001)
	local dehn = r.dehn
	local function lage(o, wo, w, g, sicht)
		local oben = cam.UpVector * math.cos(w) + cam.RightVector * math.sin(w)
		local quer = cam.RightVector * math.cos(w) - cam.UpVector * math.sin(w)
		local h, b = (oben * form).Magnitude * H.dehnen(dehn, oben), (quer * form).Magnitude * H.dehnen(dehn, quer)
		zeig(o, wo, g * h, sicht, oben, b / h)
	end
	local rw = H.randWinkel(dehn, cam)
	if self.strom then
		lage(self.lage, ort, u * 0.8, d * 0.98, 0.3 * s)
		lage(self.film, ort, math.sin(u * 1.3) * 0.25, d, s)
		lage(self.rand, ort, rw, d * 1.13, (0.72 + 0.12 * math.sin(u * 40) + 0.3 * self.hell) * s)
	else
		local f = blase.Color
		local kraeftig = 0.42 -- so stark faerbt die Seife die Haut
		local t1, t2 = Color3.fromHSV(u * 0.1 % 1, 0.35, 1):Lerp(f, kraeftig), Color3.fromHSV((u * 0.1 + 0.4) % 1, 0.35, 1):Lerp(f, kraeftig)
		Z.farbig(self.lage1, t1, t2)
		Z.farbig(self.lage2, t2, t1)
		Z.farbig(self.hinten, f)
		Z.farbig(self.rand, f:Lerp(WEISS, 0.35), f:Lerp(WEISS, 0.1))
		lage(self.hinten, -zurKamera.Unit * rad * 0.3, -u * 0.4, 2 * rad * 0.98, 0.3 * s)
		lage(self.lage1, ort, u * 0.33 + 0.3 * math.sin(u * 0.8), d * 0.99, 0.55 * s)
		lage(self.lage2, ort, -u * 0.24 + 0.25 * math.sin(u * 1.2), d * 0.99, (0.32 + 0.16 * math.sin(u * 1.5)) * s)
		lage(self.rand, ort, rw, d * 1.13, (0.75 + 0.25 * self.hell) * s)
		lage(self.licht, ort, 0.06 * math.sin(u * 1.1), d, (0.9 + self.hell) * s)
	end
	local ersetzt = Z.da(if self.strom then "film" else "haut1") and Z.da("rand")
	if da > 0.02 and ersetzt then
		blase.Transparency = if da >= 0.98 then 1 else math.max(blase.Transparency, da)
		r.innen.Transparency = 1
	end
end

return S
