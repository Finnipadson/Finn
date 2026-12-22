-- Bubble Safari: PetPersonalityController (ModuleScript). Wie sich ein Tier nach dem Aufsetzen benimmt: Landung abfedern, umschauen, Kamera entdecken, Persoenlichkeit zeigen, dann eine ruhige Haltung ohne erkennbare Schleife.
-- Alles sind weiche Zeitfenster, die sich ueberlappen; am Ende eines Fensters ist die Haltung von selbst wieder neutral.
local RS = script.Parent
local Buehne = require(RS:WaitForChild("Buehne"))
local K = require(RS:WaitForChild("PetRevealConfig"))
local f = Buehne.fenster
local sin, max, abs, pi, noise = math.sin, math.max, math.abs, math.pi, math.noise
local M = {}
M.__index = M

function M.neu(art, name)
	local r = Random.new()
	return setmetatable({ name = name or K.PERSON[art] or "verspielt", a = r:NextNumber(0.85, 1.15), seite = if r:NextNumber() < 0.5 then -1 else 1, spaet = r:NextNumber(-0.12, 0.12), q = r:NextNumber(0, 90), wahl = r:NextInteger(1, 2) }, M)
end

local AUFTRITT = {}
function AUFTRITT.verspielt(P, t, s, a)
	-- zwei Huepfer, dann Spielverbeugung
	for i, z in { 1.0, 1.42 } do
		local x = (t - z) / 0.36
		if x > 0 and x < 1 then
			P.y += 0.2 * a * 4 * x * (1 - x) * (if i == 1 then 1 else 0.7)
			P.b.sprung = 1
		end
		P.sq += -0.1 * f(t, z - 0.14, z - 0.03, z, z + 0.07) + 0.08 * f(t, z, z + 0.08, z + 0.12, z + 0.26) - 0.13 * f(t, z + 0.33, z + 0.4, z + 0.43, z + 0.62)
	end
	P.gier += 9 * s * f(t, 0.95, 1.2, 1.3, 1.6) - 9 * s * f(t, 1.35, 1.6, 1.7, 2)
	local v = f(t, 1.95, 2.2, 2.6, 2.95)
	P.nick -= 13 * v
	P.kn += 16 * v
	P.kr += 13 * s * f(t, 2.2, 2.5, 3, 3.5)
	P.schw += 0.9 * f(t, 0.6, 1, 3.4, 4.6)
	P.ohr += 0.5 * f(t, 0.9, 1.2, 3, 3.6)
	P.lid += 0.85 * f(t, 2.75, 2.95, 3.15, 3.4)
	P.schlag += 0.5 * f(t, 0.95, 1.1, 1.8, 2.1)
end
function AUFTRITT.schuechtern(P, t, s, a)
	local scheu = f(t, 0.25, 0.6, 1.5, 2.3)
	P.sq -= 0.1 * a * scheu
	P.knie += 0.12 * scheu
	P.kn -= 17 * a * scheu
	P.kg += 30 * s * f(t, 0.3, 0.7, 1.3, 2)
	P.vor -= 0.1 * f(t, 0.35, 0.7, 5, 6.5)
	P.ohr -= 1.1 * f(t, 0.2, 0.45, 1.5, 2.2) - 0.7 * f(t, 2, 2.4, 3.2, 3.8)
	P.lid += 0.4 * f(t, 0.5, 0.7, 1.35, 1.8) + 0.9 * f(t, 2.7, 2.85, 3, 3.2)
	P.kg += -8 * s * f(t, 1.1, 1.3, 1.5, 1.8) -- schielt kurz herueber
	P.schwH -= 0.7 * scheu
	P.schw += 0.35 * f(t, 2.4, 2.9, 3.6, 4.6)
	P.kr -= 8 * s * f(t, 2.3, 2.6, 3.1, 3.7)
end
function AUFTRITT.stolz(P, t, s, a)
	local v = f(t, 0.6, 1.2, 2.6, 3.6)
	P.sq += 0.055 * a * v
	P.nick += 4.5 * a * v
	P.kn += 11 * v
	P.kg += 22 * s * f(t, 0.7, 1.2, 1.4, 1.9) - 16 * s * f(t, 1.5, 2, 2.2, 2.7)
	P.schwH += 0.8 * v
	P.flug += 1 * f(t, 0.7, 1.3, 2.5, 3.4)
	P.schlag += 0.22 * f(t, 1.1, 1.5, 2.2, 2.9)
	P.ohr += 0.6 * v
	P.lid += 0.3 * f(t, 1.2, 1.5, 2.1, 2.5)
	P.roll += 2.5 * s * f(t, 1.4, 1.8, 2.2, 2.7)
end
function AUFTRITT.wild(P, t, s, a)
	local sch = f(t, 0.35, 0.5, 0.8, 1.1) -- schuettelt sich, vom Kopf bis zum Schwanz
	P.roll += 5.5 * a * sch * sin(t * 34)
	P.kr += 12 * sch * sin(t * 34 + 1)
	P.schw += 0.6 * sch
	local hol, br = f(t, 1.1, 1.35, 1.4, 1.6), f(t, 1.42, 1.62, 2.3, 2.7)
	P.sq += -0.07 * hol + 0.06 * br
	P.kn += -14 * hol + 17 * a * br + 1.6 * br * sin(t * 47)
	P.nick += -4 * hol + 6 * br
	P.maul += 1 * br
	P.flug += br
	P.schlag += 0.5 * br
	P.ohr -= 0.9 * br
	P.schwH += 0.6 * br
	P.glut += 0.7 * br
	P.knie += 0.14 * f(t, 2.6, 2.74, 2.8, 3.1)
	P.sq -= 0.07 * f(t, 2.62, 2.74, 2.8, 3.1)
end
function AUFTRITT.magisch(P, t, s, a)
	local v = f(t, 0.6, 1.4, 2.8, 3.8)
	P.y += (0.13 * a + 0.018 * sin(t * 2.6)) * v -- hebt sanft ab
	local x = math.clamp((t - 0.9) / 1.9, 0, 1)
	P.gier += 360 * s * x * x * x * (x * (6 * x - 15) + 10) -- eine langsame volle Drehung
	P.flug += v
	P.schlag += 0.55 * v
	P.kn += 8 * v
	P.lid += 0.75 * f(t, 1, 1.4, 2, 2.5)
	P.glut += 0.55 * f(t, 2.1, 2.5, 3, 3.8)
	P.schw += 0.35 * v
	P.sq += 0.05 * v
	P.zauber = v
end
function AUFTRITT.verschlafen(P, t, s, a)
	P.lid += 0.5 * f(t, 0.25, 0.6, 2.2, 2.7)
	local g = f(t, 0.9, 1.35, 1.8, 2.3) -- Gaehnen und Strecken
	P.maul += g
	P.kn += -9 * f(t, 0.3, 0.6, 0.8, 1.2) + 17 * a * g
	P.lid += 0.5 * g
	P.sq += 0.05 * g
	P.nick -= 8 * f(t, 1.25, 1.7, 2.1, 2.6)
	P.kr += 7 * s * f(t, 0.4, 0.8, 1.1, 1.6)
	P.roll += 1.6 * s * sin(t * 2.2) * f(t, 0.3, 0.7, 2, 2.5)
	local w = f(t, 2.45, 2.52, 2.75, 3) -- schuettelt den Schlaf ab
	P.kr += 9 * w * sin(t * 38)
	P.zl += w * abs(sin(t * 30))
	P.zr += w * abs(sin(t * 30 + 1))
	P.ohr += 0.6 * f(t, 2.7, 3, 3.6, 4.2)
	P.schw += 0.35 * f(t, 2.8, 3.2, 3.8, 4.8)
end

-- t = Sekunden seit dem Aufsetzen, zurKamera = Winkel des Kopfes zur Kamera (Grad), kp = Koerpergroesse
function M:haltung(P, t, zurKamera, kp, gelenkig)
	local tp, s, a = kp.tempo, self.seite, self.a
	local u = t * (0.75 + 0.25 * tp)
	-- Landung: nachfedern (schwer = tiefer und langsamer)
	local w = 15 * tp ^ 0.6
	local fd = math.exp(-t * (6.2 * tp ^ 0.5)) * math.cos(t * w)
	P.sq -= (0.2 + 0.06 * kp.schwer) * fd
	P.knie += (0.16 + 0.2 * kp.schwer) * max(0, fd)
	P.nick -= 5 * fd * (1 - kp.schwer * 0.5)
	-- Umschauen, dann die Kamera entdecken
	local ab = 0.18 + self.spaet
	P.kg += -24 * s * f(u, ab, ab + 0.2, ab + 0.34, ab + 0.5) + 20 * s * f(u, ab + 0.4, ab + 0.6, ab + 0.7, ab + 0.9)
	local sieht = f(u, ab + 0.72, ab + 0.98, 1e5, 2e5)
	P.kg += zurKamera * 0.75 * sieht
	P.gier += zurKamera * 0.2 * sieht
	P.ohr += 0.9 * f(u, ab + 0.74, ab + 0.86, ab + 1.1, ab + 1.7) -- Ohren schnellen hoch
	P.kn += 5 * f(u, ab + 0.74, ab + 0.9, ab + 1.05, ab + 1.5)
	AUFTRITT[self.name](P, u - 0.35, s, a)
	-- Ruhe: unregelmaessig, wiederholt sich nicht
	local r = f(u, 2.8, 4.4, 1e5, 2e5)
	local q = self.q
	P.kg += r * 24 * math.clamp(noise(t * 0.36, q) * 2.6, -1, 1)
	P.kn += r * 13 * noise(t * 0.45, q + 9)
	P.kr += r * 20 * noise(t * 0.33, q + 20)
	P.roll += r * 2.4 * noise(t * 0.5, q + 33)
	P.gier += r * 7 * noise(t * 0.21, q + 80)
	P.sq += r * 0.009 * sin(t * 1.9)
	P.schw += 0.1 + r * max(0, noise(t * 0.31, q + 41)) * 0.9
	local z = noise(t * 0.8, q + 55)
	P.zl += r * max(0, z - 0.3) * 4 * abs(sin(t * 24))
	P.zr += r * max(0, -z - 0.3) * 4 * abs(sin(t * 24))
	P.flug += r * 0.25 * max(0, noise(t * 0.23, q + 70)) + 0.12
	P.schlag += 0.04
	if self.name == "verschlafen" then P.lid += 0.22 * r end
	if self.name == "stolz" then P.kn += 4 * r end
end
-- Einteilige Netze haben keinen eigenen Kopf: der ganze Koerper uebernimmt die Bewegung
function M.starr(P, H, L)
	P.gier += P.kg * 0.5
	P.nick += P.kn * 0.35
	P.roll += P.kr * 0.4 + 2.2 * P.schw * sin(os.clock() * 9)
	P.sq += 0.02 * P.ohr + 0.03 * P.maul
end
return M
