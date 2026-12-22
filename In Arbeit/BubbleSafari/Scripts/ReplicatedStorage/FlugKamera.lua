-- Bubble Safari: FlugKamera (ModuleScript). Kamera der eigenen Blase im Flug: uebernimmt Ort, Blick und Blickfeld der Pusteanimation und gleitet in die Flugkamera; danach fuer jede Blase ein eigener, dezenter Charakter.
-- Ruhige Kamera (Einstellung): kein Schwanken, Wackeln oder Zoom.
local RS = script.Parent
local F = require(RS:WaitForChild("FlugDaten"))
local Buehne = require(RS:WaitForChild("Buehne"))
local function stufe(t, a, b) return math.clamp((t - a) / (b - a), 0, 1) end
local function weich(x) return x * x * (3 - 2 * x) end
local K = {}
K.__index = K
K.blick = nil -- nur Testmenue: { hinter, hoch, seite } ueberschreibt den Standort

function K.neu(cam, art, pos, regler)
	local cf = cam.CFrame
	local weit = math.max(6, (pos - cf.Position):Dot(cf.LookVector))
	return setmetatable({ cam = cam, d = (F[art] or F.normal).kamera, art = art, r = regler, ab0 = cf.Position - pos, blick0 = cf.Position + cf.LookVector * weit - pos, fov0 = cam.FieldOfView, t = 0, ruhig = Buehne.kameraRuhig(), kick = 0 }, K)
end
-- vorne = waagerechte Flugrichtung
function K:bild(pos, vorne, dt, rest)
	self.t += dt
	local t, d, r = self.t, self.d, self.r
	local rechts = vorne:Cross(Vector3.yAxis)
	local hinter, hoch, seite, voraus, fov = d[1], d[2], d[3], d[4], d[5]
	if K.blick then hinter, hoch, seite = K.blick[1], K.blick[2], K.blick[3] voraus = 0 end
	local roll, wack = 0, 0
	if not self.ruhig then
		local m = weich(stufe(t, 0.4, 1.8)) * (1 - weich(stufe(rest or 0, 0.85, 1)))
		local a = self.art
		if a == "normal" then
			seite += 1 * m * math.sin(t * 0.7)
			hoch += 0.6 * m * math.sin(t * 0.9 + 1)
		elseif a == "overcharge" then
			wack = r and r.stossen or 0
			self.kick += ((r and r.stossen or 0) - self.kick) * math.min(1, dt * 9)
			hinter += 2.2 * self.kick
			fov += 5 * self.kick
		elseif a == "tornado" then
			seite += 2.4 * m * math.sin(t * 1.15)
			roll = 1.6 * m * math.sin(t * 1.15 + 0.6)
		elseif a == "cosmic" then
			seite += 3.5 * m * math.sin(t * 0.42)
			hoch += 1.8 * m * math.sin(t * 0.33 + 0.8)
			hinter += 1.5 * m * math.sin(t * 0.27)
			roll = 1.8 * m * math.sin(t * 0.3)
		elseif a == "divine" then
			hoch += 1.6 * m * math.sin(t * 0.4)
			hinter += 1.5 * m * math.sin(t * 0.3 + 1)
		end
		fov += 5 * math.exp(-((t - 0.3) / 0.22) ^ 2) -- Zug nach vorn beim Start
	end
	local ab = -vorne * hinter + Vector3.yAxis * hoch + rechts * seite
	local blick = vorne * voraus - rechts * seite * 0.25
	local g = weich(stufe(t, 0, 0.75))
	ab, blick = self.ab0:Lerp(ab, g), self.blick0:Lerp(blick, g)
	local cf = CFrame.lookAt(pos + ab, pos + blick) * CFrame.Angles(0, 0, math.rad(roll))
	if wack > 0.01 then cf *= CFrame.new(math.noise(t * 23, 1) * wack * 0.9, math.noise(t * 23, 7) * wack * 0.9, 0) end
	self.cam.CFrame = cf
	self.cam.FieldOfView = self.fov0 + (fov - self.fov0) * g
end

return K
