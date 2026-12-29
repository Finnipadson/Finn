-- Bubble Safari: PetAnimationController (ModuleScript). Macht aus einem fertigen Tiermodell (TierModelle.bauen) eine bewegliche Figur: Gelenke, Stauchen und Strecken, nachschwingende Ohren/Schwanz/Fluegel, Lider, Silhouette.
-- Arbeitet nur mit der uebergebenen Kopie; Vorlagen und Groessenwerte bleiben unberuehrt. Jedes Bild wird die ganze Haltung neu gerechnet (nichts ist ein Tween), deshalb gibt es nie einen Sprung zwischen zwei Bewegungen.
-- Gelenke: Blender-Tiere bringen sie mit (Attribute J_/E_/Glied). Block-Tiere bekommen sie hier aus Namen und Lage ihrer Teile. Einteilige Netze (Bluetenhirsch, Rosenpfau, Fruehlingseinhorn, Karakal, Panzerskorpion, Sphinxkatze) bewegen sich als Ganzes;
-- fuer eigene Kopf-, Ohren-, Schwanz- und Fluegelbewegung muessten sie in Blender in Glieder zerlegt werden (wie pet_glieder_lua.py).
-- Haltung P (Grad, Anteile der Koerperhoehe): y seit vor | gier nick roll | sq (+ gestreckt, - gestaucht) knie | kg kn kr (Kopf) | ohr zl zr | schw schwH | flug (gefaltet..offen) schlag | maul | lid | glut | b[bein] h[bein]
local CS = game:GetService("CollectionService")
local K = require(script.Parent:WaitForChild("PetRevealConfig"))
local rad, sin, cos, max, min = math.rad, math.sin, math.cos, math.max, math.min
local A = {}
A.__index = A
local V = Vector3.new
local SCHWARZ = Color3.fromRGB(12, 10, 22)

-- Augenlider mutierter Tiere
local LID = { Gold = Color3.fromRGB(214, 150, 30), Frost = Color3.fromRGB(150, 215, 245), Blitz = Color3.fromRGB(40, 36, 110), Lava = Color3.fromRGB(52, 24, 24), Galaxie = Color3.fromRGB(58, 32, 120), Regenbogen = Color3.fromRGB(225, 170, 240) }

local function leer() return { y = 0, seit = 0, vor = 0, gier = 0, nick = 0, roll = 0, sq = 0, knie = 0, kg = 0, kn = 0, kr = 0, ohr = 0, zl = 0, zr = 0, schw = 0, schwH = 0, flug = 0, schlag = 0, maul = 0, lid = 0, glut = 0, b = {}, h = {} } end
A.leer = leer

-- Block-Tiere: Gelenke aus Namen und Lage
local function blockGelenke(teile, g)
	local koerper, kopf
	for _, e in teile do
		if e.p.Name == "Koerper" then koerper = e elseif e.p.Name == "Kopf" then kopf = e end
	end
	if not (koerper and kopf) then return end
	local kp, ks = koerper.o.Position, koerper.z
	g.Body = { dp = kp }
	local hp, hs = kopf.o.Position, kopf.z
	g.Head = { dp = V(hp.X, hp.Y - hs.Y * 0.3, hp.Z + hs.Z * 0.4), eltern = "Body" }
	local hinten = {}
	for _, e in teile do
		local n, o, z = e.p.Name, e.o.Position, e.z
		if e == kopf or n == "Auge" or n == "Pupille" or n == "Braue" or e.p:GetAttribute("AmKopf") then
			e.glied = "Head"
			local oben = o.Y - z.Y / 2 > hp.Y + hs.Y * 0.4
			if oben and e.p:GetAttribute("AmKopf") and math.abs(o.X) > hs.X * 0.18 and z.Y > hs.Y * 0.3 and z.X < hs.X * 0.5 and not e.p.Material.Name:find("Neon") then -- hohe Teile links und rechts oben: Ohren
				local s = if o.X < 0 then "L" else "R"
				if not g["Ear" .. s] then g["Ear" .. s] = { dp = V(o.X, o.Y - z.Y / 2, o.Z), eltern = "Head" } end
				e.glied = "Ear" .. s
			end
		elseif n == "Bein" then
			local key = "Leg" .. (if math.abs(o.Z - kp.Z) < 0.05 then "" elseif o.Z < kp.Z then "F" else "B") .. (if o.X < 0 then "L" else "R")
			g[key] = { dp = V(o.X, o.Y + z.Y / 2, o.Z), eltern = "Body" }
			e.glied = key
		elseif n == "Fluegel" then
			local s = if o.X < 0 then -1 else 1
			local key = "Wing" .. (if s < 0 then "L" else "R")
			g[key] = { dp = V(o.X - s * z.X / 2, o.Y + z.Y * 0.4, o.Z - z.Z * 0.2), eltern = "Body" }
			e.glied = key
		elseif e ~= koerper and o.Z > kp.Z + ks.Z * 0.5 + 0.02 then
			table.insert(hinten, e)
		else
			e.glied = "Body"
		end
	end
	table.sort(hinten, function(a, b) return a.o.Position.Z < b.o.Position.Z end)
	local nr, letzt = 0, -math.huge
	for _, e in hinten do -- Schwanz aus mehreren Stuecken: jedes haengt am Stueck davor
		local vorn = e.o.Position.Z - e.z.Z / 2
		if nr == 0 or (e.o.Position.Z - letzt > 0.45 and nr < 8) then
			nr += 1
			local key = if nr == 1 then "Tail" else "Tail" .. nr
			g[key] = { dp = V(0, e.o.Position.Y, vorn), eltern = if nr == 1 then "Body" elseif nr == 2 then "Tail" else "Tail" .. (nr - 1) }
			letzt = e.o.Position.Z
		end
		e.glied = if nr == 1 then "Tail" else "Tail" .. nr
	end
end

function A.neu(modell, art)
	CS:RemoveTag(modell, "PetIdle") -- die Gehege-Bewegung soll hier nicht mitrechnen
	local s0, piv = modell:GetScale(), modell:GetPivot()
	local self = setmetatable({ m = modell, art = art, voll = s0, teile = {}, g = {}, t = math.random() * 10, u = 0, extra = {}, geister = {}, q = nil, federn = {}, schwanz = 0, fluegel = 0, blinz = 1 + math.random(), blinzAb = -9, sicht = -1, augen = {} }, A)
	local lo, hi = V(1, 1, 1) * 1e4, V(1, 1, 1) * -1e4
	for _, p in modell:GetDescendants() do
		if p:IsA("BasePart") then
			p.CastShadow = false
			if p.Name == "Wurzel" and p.Transparency >= 1 then continue end
			local o = piv:ToObjectSpace(p.CFrame)
			o = CFrame.new(o.Position / s0) * o.Rotation
			local z = p.Size / s0
			local e = { p = p, o = o, z = z, glied = p:GetAttribute("Glied") or "", tr = p.Transparency, farbe = p.Color, stoff = p.Material, bild = if p:IsA("MeshPart") then p.TextureID else nil, haut = p:FindFirstChildOfClass("SurfaceAppearance") }
			local x, y, w = o.RightVector, o.UpVector, o.LookVector
			local halb = V(math.abs(x.X) * z.X + math.abs(y.X) * z.Y + math.abs(w.X) * z.Z, math.abs(x.Y) * z.X + math.abs(y.Y) * z.Y + math.abs(w.Y) * z.Z, math.abs(x.Z) * z.X + math.abs(y.Z) * z.Y + math.abs(w.Z) * z.Z) / 2
			lo, hi = lo:Min(o.Position - halb), hi:Max(o.Position + halb)
			-- wie stark jede Achse des Teils von Breite/Hoehe/Tiefe abhaengt (zum Stauchen)
			e.mx, e.my, e.mz = V(x.X * x.X, x.Y * x.Y, x.Z * x.Z), V(y.X * y.X, y.Y * y.Y, y.Z * y.Z), V(w.X * w.X, w.Y * w.Y, w.Z * w.Z)
			table.insert(self.teile, e)
		elseif p:IsA("ParticleEmitter") or p:IsA("PointLight") then
			if p.Enabled then table.insert(self.extra, p) end
			p.Enabled = false
		end
	end
	self.lo, self.hi = lo, hi
	self.H, self.W, self.L = hi.Y - lo.Y, hi.X - lo.X, hi.Z - lo.Z
	local g = self.g
	for name, wert in modell:GetAttributes() do
		if name:sub(1, 2) == "J_" then
			local e = modell:GetAttribute("E_" .. name:sub(3))
			g[name:sub(3)] = { dp = wert, eltern = if e ~= "" then e else nil }
		end
	end
	if not next(g) then blockGelenke(self.teile, g) end
	self.gelenkig = next(g) ~= nil
	self.beine = {}
	local bl = 0
	for key, j in g do
		j.seite = if j.dp.X >= 0 then 1 else -1
		if key:sub(1, 3) == "Leg" or key:sub(1, 4) == "Foot" then
			table.insert(self.beine, key)
			j.lang = max(0.1, j.dp.Y - lo.Y)
			bl = max(bl, j.lang)
			-- Diagonalgang: vorn links mit hinten rechts
			j.phase = if key:find("FL") or key:find("BR") or key == "LegL" or key == "FootL" then 0 else 0.5
			if g.LegML then j.phase = if key == "LegFL" or key == "LegMR" or key == "LegBL" then 0 else 0.5 end -- 6 Beine: Dreibeingang
			j.vorn = key:find("^LegF") ~= nil
		end
	end
	self.beinlang = bl
	self.fluegelig = g.WingL ~= nil or g.WingUL ~= nil
	-- Augen: Leuchten, Lider, Wimpernstrich
	self.halter = Instance.new("Folder")
	self.halter.Name = "Augen"
	local liste = {}
	local daten = K.AUGEN[art]
	local kopf = if art == "Geschenkmimik" then "Body" elseif g.Head then "Head" elseif g.Face then "Face" elseif art == "Kuerbisfledermaus" then "Body" else ""
	if daten then
		local h, mitte = self.H + (if daten.w then 0.5 else 0), 0
		mitte = if daten.w then h / 2 - 0.0 else lo.Y + self.H / 2
		for i, a in ipairs(daten) do
			local n = V(a[6], a[7], a[8]).Unit
			table.insert(liste, { cf = CFrame.lookAlong(V(a[1] * h, mitte + a[2] * h, a[3] * h), n), b = a[4] * h * 0.96, h = a[5] * h * 1.02, glied = if art == "Leuchtkrabbe" and g.FuehlerL then (if a[1] > 0 then "FuehlerR" else "FuehlerL") elseif g.HeadL then (if i > 4 then "HeadR" elseif i > 2 then "HeadL" else nil) elseif i > 2 then (if g.Head2 then "Head2" else "Head") else nil })
		end
	else
		for _, e in self.teile do
			if e.p.Name == "Auge" then table.insert(liste, { cf = e.o * CFrame.new(0, 0, -e.z.Z / 2 - 0.06), b = e.z.X * 1.04, h = e.z.Y * 1.06 }) end
			if e.p.Name == "Kopf" then self.fell = e.farbe end
		end
	end
	local fell = LID[modell:GetAttribute("Mutation")] or daten and daten.fell or self.fell
	for i, a in liste do
		if i > 2 and not a.glied then break end
		local function platte(farbe, stoff)
			local p = Instance.new("Part")
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Color, p.Material, p.Transparency, p.Size = true, false, false, false, false, farbe, stoff, 1, V(0.05, 0.05, 0.05)
			p.Parent = self.halter
			return p
		end
		local tief = max(0.02, 0.012 * self.H)
		table.insert(self.augen, { cf = a.cf, b = a.b, h = a.h, tief = tief, glied = a.glied or kopf, glut = platte(Color3.new(1, 1, 1), Enum.Material.Neon), lid = fell and platte(fell, Enum.Material.SmoothPlastic), strich = fell and platte(fell:Lerp(SCHWARZ, 0.62), Enum.Material.SmoothPlastic) })
	end
	local hl = Instance.new("Highlight")
	hl.Name, hl.Enabled, hl.FillColor, hl.FillTransparency, hl.OutlineTransparency, hl.DepthMode = "Schatten", false, SCHWARZ, 0, 1, Enum.HighlightDepthMode.Occluded
	hl.Adornee, hl.Parent = modell, self.halter
	self.hl = hl
	return self
end

-- ---------- Silhouette ----------
function A:dunkel() -- Schattenriss: hinter der Seifenhaut sichtbar
	self.schatten = true
	-- Roblox wirft ungenutzte Bilder aus dem Speicher, das Tier waere nach dem Schatten kurz grau:
	-- je Bild haengt eine fast unsichtbare Kopie vor der Kamera (schattenSetzen)
	self.warm = {}
	local schon = {}
	for _, e in self.teile do
		if e.bild and e.bild ~= "" and not schon[e.bild] and #self.warm < 6 then
			schon[e.bild] = true
			local p = e.p:Clone()
			p:ClearAllChildren()
			p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Transparency = "Warm", true, false, false, false, false, 0.98
			p.Size *= 1.2 / math.max(p.Size.X, p.Size.Y, p.Size.Z)
			p.Parent = self.halter
			table.insert(self.warm, p)
		end
	end
	for _, e in self.teile do
		if e.bild then e.p.TextureID = "" end
		if e.haut then e.haut.Parent = nil end -- Regenbogen-Mutation
		e.p.Color, e.p.Material = SCHWARZ, Enum.Material.SmoothPlastic
	end
end
function A:schattenton(farbe) -- anderer Ton statt Schwarz: das Licht zeichnet die Form mit
	if not self.schatten or self.nass or self.ton == farbe then return end
	self.ton = farbe
	for _, e in self.teile do e.p.Color, e.p.Material = farbe or SCHWARZ, if farbe then Enum.Material.Fabric else Enum.Material.SmoothPlastic end -- Stoff glaenzt nicht
end
function A:sichtbar(x) -- 0..1, nur solange es ein Schattenriss ist
	if math.abs(x - self.sicht) < 0.015 and x ~= 1 and x ~= 0 or x == self.sicht then return end
	self.sicht = x
	for _, e in self.teile do e.p.Transparency = 1 - (1 - e.tr) * x end
end
-- Aus Wasser: x = 0..1 waechst von unten nach oben, glanz = 0..1 heller Streifen laeuft ueber den Koerper (nur solange Schattenriss)
local WASSER, TIEFBLAU, SCHAUM = Color3.fromRGB(22, 118, 224), Color3.fromRGB(6, 40, 150), Color3.fromRGB(170, 240, 255)
function A:wasser(x, glanz)
	if not self.schatten then return end
	if not self.nass then
		self.nass = true
		for i, e in self.teile do
			e.spiegel = e.p.Reflectance
			e.p.Material, e.p.Reflectance = Enum.Material.SmoothPlastic, 0.04
			e.y = math.clamp((e.o.Position.Y - self.lo.Y) / self.H, 0, 1)
			e.p.Color = TIEFBLAU:Lerp(WASSER, 0.35 + 0.65 * e.y)
		end
	end
	self.sicht = -1
	for _, e in self.teile do
		local da = math.clamp((x * 1.2 - e.y) / 0.2, 0, 1)
		e.p.Transparency = 1 - (1 - e.tr) * 0.8 * da
		local g = math.max(0, 1 - math.abs(e.y - glanz * 1.3 + 0.15) / 0.16)
		if g > 0 or e.hell then
			e.hell = g > 0
			e.p.Color = TIEFBLAU:Lerp(WASSER, 0.35 + 0.65 * e.y):Lerp(SCHAUM, g)
		end
	end
end
-- Farben zurueck; das Highlight deckt sie noch ab und wird dann mit :schattenSetzen weich durchsichtig
function A:faerben()
	if not self.schatten then return end
	self.schatten = false
	self.hl.Enabled = true
	if self.nass then
		self.nass = nil
		for _, e in self.teile do e.p.Reflectance = e.spiegel end
	end
	for _, e in self.teile do
		e.p.Color, e.p.Material, e.p.Transparency = e.farbe, e.stoff, e.tr
		if e.bild then e.p.TextureID = e.bild end
		if e.haut then e.haut.Parent = e.p end
	end
	self.sicht = 1
	for _, p in self.warm or {} do p:Destroy() end
	self.warm = nil
end
function A:schattenSetzen(x, farbe, rand) -- x = 1 ganz dunkel .. 0 ganz sichtbar
	if self.schatten and self.warm then for i, p in self.warm do p.CFrame = workspace.CurrentCamera.CFrame * CFrame.new(i * 0.6 - 2, 0, -5) end end
	local hl = self.hl
	if x <= 0.005 and (rand or 0) <= 0.005 then hl.Enabled = false return end
	hl.Enabled = true
	hl.FillTransparency, hl.OutlineTransparency = 1 - x, 1 - (rand or 0)
	if farbe then hl.OutlineColor = farbe end
end
function A:leben() -- Glitzer und Licht, die zum Tier gehoeren
	for _, e in self.extra do e.Enabled = true end
end

-- ---------- Federn ----------
local function feder(self, name, ziel, steif, daempf, stoss, dt)
	local f = self.federn[name]
	if not f then f = { x = ziel, v = 0 } self.federn[name] = f end
	f.v += stoss
	local n = max(1, math.ceil(dt * 90))
	local h = dt / n
	for _ = 1, n do
		f.v += ((ziel - f.x) * steif - f.v * daempf) * h
		f.x += f.v * h
	end
	f.x = math.clamp(f.x, -75, 75)
	return f.x
end

-- ---------- Gelenk-Drehungen (vorne = -Z) ----------
local function drehung(self, key, j, P, d)
	local t, s = self.u, j.seite
	if key == "Body" then
		return CFrame.new(0, self.H * 0.009 * sin(t * 1.9) - P.knie * self.beinlang, 0) * CFrame.Angles(0, rad(d.kopfG * 0.06), 0)
	elseif key:sub(1, 3) == "Leg" or key:sub(1, 4) == "Foot" then -- Fuesse bleiben stehen, wenn der Koerper atmet oder in die Knie geht
		return CFrame.new(0, -self.H * 0.009 * sin(t * 1.9) + P.knie * self.beinlang + (P.h[key] or 0) * j.lang, 0) * CFrame.Angles(rad((P.b[key] or 0) + d.bein * (if j.vorn then 1 else -1)), 0, 0)
	elseif self.g.Head2 and (key == "Head" or key == "Head2") then -- zwei Koepfe: gleiche Haltung, aber jeder lebt fuer sich
		local zwei = key == "Head2"
		local eigen = if zwei then sin(t * 1.7 + 2) else sin(t * 1.4)
		return CFrame.Angles(rad(d.kopfN * 0.6 + 2.5 * eigen), rad(d.kopfG * 0.5 - s * (3 + 3 * eigen)), rad(P.kr * (if zwei then -0.5 else 0.6)))
	elseif key == "Head" and self.art == "Geschenkmimik" then -- Deckel klappt am Scharnier hinten: zu, wenn das Maul zu ist
		return CFrame.Angles(rad(-9 + 24 * P.maul + 2 * sin(t * 1.9)), 0, 0)
	elseif key == "Zunge" then
		return CFrame.Angles(rad(-6 + 16 * P.maul + 3 * sin(t * 2.3)), rad(9 * sin(t * 1.7) + d.schwG * 0.3), 0)
	elseif key == "HeadL" or key == "HeadR" then -- aeussere Koepfe des Zerberus
		local eigen = sin(t * (if key == "HeadL" then 1.6 else 1.3) + s)
		return CFrame.Angles(rad(d.kopfN * 0.6 + 2.4 * eigen), rad(d.kopfG * 0.3 - s * (3 + 3 * eigen)), rad(P.kr * 0.3))
	elseif key == "JawL" or key == "JawR" then
		self.maul2 = (self.maul2 or 0) + (P.maul - (self.maul2 or 0)) * 0.1
		return CFrame.Angles(rad(-24 * self.maul2 - 2 - 2 * sin(t * 2.2 + s)), 0, 0)
	elseif key == "Glocke" then
		return CFrame.Angles(rad(4 * sin(t * 2.1) + d.lose * 0.5), 0, rad(6 * sin(t * 1.8) + d.schwG * 0.5))
	elseif key == "Ruessel" then
		return CFrame.Angles(rad(4 * sin(t * 1.3) + 46 * P.maul + d.schwN * 0.3), 0, rad(5 * sin(t * 1.1) + d.schwG * 0.4))
	elseif key == "Ruessel2" then
		return CFrame.Angles(rad(7 * sin(t * 1.3 - 0.8) - 24 * P.maul), 0, rad(5 * sin(t * 1.1 - 0.6)))
	elseif key == "Jaw2" then -- der zweite Kopf bruellt einen Moment spaeter
		self.maul2 = (self.maul2 or 0) + (P.maul - (self.maul2 or 0)) * 0.16
		return CFrame.Angles(rad(-32 * self.maul2 - 2 - 2 * sin(t * 2.2 + 1)), 0, 0)
	elseif key == "Head" or key == "Face" then
		local a = if self.g.Neck then 0.62 else 1
		if key == "Face" then a = 0.45 end
		return CFrame.Angles(rad(d.kopfN * a), rad(d.kopfG * a), rad(P.kr))
	elseif key == "Neck" then
		return CFrame.Angles(rad(d.kopfN * 0.38), rad(d.kopfG * 0.38), 0)
	elseif key == "Jaw" then
		return CFrame.Angles(rad(-32 * P.maul - 2 - 2 * sin(t * 1.9)), 0, 0)
	elseif key == "TailFin" then
		return CFrame.Angles(rad(-8 + 13 * sin(self.schwanz * 0.8) * (0.4 + P.schw) + d.schwN), rad(8 * sin(self.schwanz * 0.5)), 0)
	elseif key == "Tail" and self.art == "Rosenpfau" then -- Pfauenrad: nur leicht neigen
		return CFrame.Angles(rad(-6 * P.schwH + 0.4 * d.schwN), 0, rad(3 * sin(self.schwanz * 0.5) * (0.4 + P.schw)))
	elseif key == "Tail" and (self.art == "Laternenratte" or self.art == "Schattenwolf" or self.art == "Geisterpferd") then -- Laterne haengt ueber dem Ruecken, Schweif reicht bis zum Boden: kaum nicken
		local w, n = (5 + 14 * P.schw) * sin(self.schwanz - 0.75), (-P.schwH * 26 + d.schwN) * 0.3
		return CFrame.Angles(rad(if self.art == "Laternenratte" then n else min(n, 0)), rad(w + d.schwG * 0.6), rad(w * 0.2))
	elseif key:sub(1, 4) == "Tail" and self.art == "Voidwurm" then -- liegt auf dem Boden: nur zur Seite
		return CFrame.Angles(0, rad((3 + 6 * P.schw) * sin(self.schwanz * 0.7 - (tonumber(key:sub(5)) or 1) * 0.9)), 0)
	elseif key:sub(1, 4) == "Tail" then
		local nr = tonumber(key:sub(5)) or 1
		local kette = self.g.Tail2 ~= nil
		local w = (7 + 21 * P.schw) * (if kette then 0.6 else 1)
		local ph = self.schwanz - nr * 0.75
		return CFrame.Angles(rad((-P.schwH * 26 + d.schwN) * (if kette then 0.4 else 1) + 3 * sin(ph * 0.5)), rad(w * sin(ph) + d.schwG * (if kette then 0.5 else 1)), rad(w * 0.25 * sin(ph - 0.8)))
	elseif key:sub(1, 3) == "Ear" then
		local z = if s < 0 then P.zl else P.zr
		return CFrame.Angles(rad(d.ohr * 0.9 - 7 * P.ohr - 12 * z), rad(s * 16 * z), rad(s * (4.5 * P.ohr - 0.5 * math.abs(d.ohr) + 9 * z + 1.6 * sin(t * 1.3 + s))))
	elseif key:sub(1, 4) == "Wing" then
		local unten = key:sub(5, 5) == "D"
		local f = self.fluegel - (if unten then 0.55 else 0)
		local falt = (1 - P.flug)
		local weit = if self.art == "Kristallmotte" then 34 elseif self.art == "Sturmfalke" or self.art == "Donnerdrache" then 18 elseif self.beinlang > 0 and self.W < self.H * 1.1 then 16 else 46
		return CFrame.Angles(rad(8 * cos(f) * P.schlag), rad(-s * weit * falt), rad(s * ((2 + 30 * P.schlag) * sin(f) + 10 * P.flug * P.schlag + d.flug - 6 * falt)))
	elseif key:sub(1, 5) == "Zange" then -- vorne offen + zuschnappen
		return CFrame.Angles(0, rad(-s * (4 + 4 * sin(t * 2.1) + 26 * P.maul)), 0)
	elseif key == "Flamme" or (key == "Maehne" and self.art ~= "Schattenwolf" and self.art ~= "Blitzpanther") then -- Feuer flackert
		return CFrame.Angles(rad(2.5 * sin(t * 9.1) + d.lose * 0.3), rad(2.5 * sin(t * 6.7 + 1) + d.schwG * 0.4), rad(2.5 * sin(t * 11.3)))
	elseif key:sub(1, 6) == "Antenn" or key:sub(1, 7) == "Fuehler" then
		return CFrame.Angles(rad(5 * sin(t * 2.3 + s) + d.ohr * 0.8), 0, rad(s * (4 * sin(t * 1.7) + 6 * P.ohr)))
	elseif key:sub(1, 3) == "Arm" and self.art == "Krake" then -- Krakenarme: Welle reihum, aufliegende Arme nur zur Seite
		local spitze = #key == 6 -- zweites Glied ab der Manschette schwingt nach
		local ph = t * 1.7 + (if key:sub(5, 5) == "L" then 0 else 1.6) + key:byte(4) * 1.3 - (if spitze then 1 else 0)
		local frei = key:sub(4, 4) == "F" or (spitze and key:sub(4, 4) == "E")
		return CFrame.Angles(if frei then rad(4 * sin(ph) - 10 * P.schlag) else 0, rad((if spitze then 6 else 4) * sin(ph * 0.8 + 1) + d.schwG * 0.2), rad(if frei then s * (5 * sin(ph + 0.7) + 14 * P.flug * P.schlag) else 0))
	elseif key == "Flosse" then
		return CFrame.Angles(0, rad(d.schwG * 0.15), rad(3 * sin(t * 1.6) + d.schwG * 0.3))
	elseif key:sub(1, 3) == "Arm" then
		return CFrame.Angles(rad(3 * sin(t * 1.4 + s) - 12 * P.schlag), rad(s * 3 * sin(t * 1.1)), 0)
	elseif key:sub(1, 5) == "Lampe" or key == "Laterne" or key:sub(1, 5) == "Kette" then
		return CFrame.Angles(rad(6 * sin(t * 1.9) + d.lose * 0.5), 0, rad(6 * sin(t * 1.5 + s) + d.schwG * 0.4))
	elseif key == "Hinterleib" then -- Spinne: atmet und wippt
		return CFrame.Angles(rad(2 * sin(t * 1.9) + d.lose * 0.2 - 8 * P.maul), rad(d.schwG * 0.3), 0)
	elseif key:sub(1, 4) == "Zahn" then
		return CFrame.Angles(rad(-10 * P.maul), 0, rad(s * (2 + 2 * sin(t * 2.3) + 16 * P.maul)))
	elseif key == "Neck2" then
		return CFrame.Angles(rad(d.kopfN * 0.2 + 1.5 * sin(t * 1.3)), rad(d.kopfG * 0.25), 0)
	elseif key:sub(1, 7) == "Flipper" or key == "FlosseL" or key == "FlosseR" then
		return CFrame.Angles(rad((P.b[key] or 0) * 0.5), 0, rad(s * (5 * sin(t * 1.6) + 26 * P.schlag * sin(self.fluegel) + 0.7 * d.flug)))
	elseif key == "Hat" or key == "Cap" or key == "Pad" or key == "Reeds" or key == "Quills" or key == "Mane" or key == "Maehne" or key == "Saddle" or key == "Laub" or key == "Seerose" or key == "Krone" or key == "Cape" or key == "Stacheln" or key == "Korallen" then -- lose Teile wackeln nach
		return CFrame.new(0, -d.lose * self.H * 0.0011, 0) * CFrame.Angles(rad(d.lose * 0.22), 0, rad(d.schwG * 0.12))
	end
	return nil
end

-- Ein Bild. wurzel = Bodenmitte des Tiers in der Welt (Blick -Z), s = Groesse als Anteil der wirklichen Groesse, P = Haltung
function A:bild(wurzel, s, P, dt)
	local H = self.H
	self.u += dt
	-- was die nachschwingenden Teile spueren: Beschleunigung der Wurzel, in Koerperhoehen
	local h = max(0.2, H * self.voll)
	local pos = wurzel.Position / h + V(0, P.y, 0)
	local v = if self.pos and dt > 0 then (pos - self.pos) / dt else V(0, 0, 0)
	local _, gier = wurzel:ToOrientation()
	local dg = if self.gier then (gier - self.gier + math.pi) % (2 * math.pi) - math.pi else 0
	self.pos, self.gier = pos, gier
	local alt = self.v or v
	self.v = alt:Lerp(v, 1 - math.exp(-dt * 30))
	local by = math.clamp(self.v.Y - alt.Y, -1.6, 1.6)
	local bg = math.clamp(math.deg(dg) + (P.gier - (self.pg or P.gier)), -14, 14)
	self.pg = P.gier
	self.schwanz += dt * (2.6 + 11 * P.schw)
	self.fluegel += dt * (3 + 15 * min(1, P.schlag))
	local d = self.d or {}
	self.d = d
	d.ohr = feder(self, "ohr", 0, 210, 11, -by * 330, dt)
	d.schwN = feder(self, "schwN", 0, 120, 8, by * 260, dt)
	d.schwG = feder(self, "schwG", 0, 95, 8, -bg * 11, dt)
	d.flug = feder(self, "flug", 0, 110, 9, -by * 260, dt)
	d.lose = feder(self, "lose", 0, 260, 12, by * 300, dt)
	d.bein = feder(self, "bein", 0, 200, 16, 0, dt)
	d.kopfN = feder(self, "kopfN", P.kn, 190, 19, -by * 85, dt)
	d.kopfG = feder(self, "kopfG", P.kg, 170, 20, -bg * 3, dt)
	-- Blinzeln in unregelmaessigen Abstaenden, manchmal doppelt
	self.blinz -= dt
	if self.blinz <= 0 then
		self.blinzAb = self.u
		self.blinz = if math.random() < 0.22 then 0.26 else 1.3 + math.random() * 2.6
	end
	local bl = self.u - self.blinzAb
	local lid = max(math.clamp(P.lid, 0, 1), if bl < 0.17 and not self.schatten then sin(math.pi * bl / 0.17) ^ 0.6 else 0)

	-- Stauchen und Strecken um den Boden herum, Volumen bleibt
	local sq = math.clamp(P.sq, -0.42, 0.4)
	local hoch = 1 + sq
	local quer = 1 / math.sqrt(hoch)
	local sk = self.voll * s
	local q = V(quer, hoch, quer) * sk
	local gross = self.q == nil or (self.q - q).Magnitude > 0.0025 * sk
	if gross then self.q = q else q = self.q end
	-- Neigen: hebt es sich vorn, dreht es um die Hinterbeine, sonst um die Vorderbeine
	local ab = CFrame.new(0, 0, if P.nick > 0 then self.L * 0.27 * sk elseif P.nick < 0 then -self.L * 0.22 * sk else 0)
	local basis = wurzel * CFrame.new(P.seit * h * s, P.y * h * s, -P.vor * h * s) * CFrame.Angles(0, rad(P.gier), 0) * ab * CFrame.Angles(rad(P.nick), 0, rad(P.roll)) * ab:Inverse() * CFrame.new(0, -self.lo.Y * q.Y, 0)
	self.basis = basis
	local g, welt = self.g, {}
	local function gelenk(key)
		local w = welt[key]
		if w then return w end
		local j = g[key]
		if not j then return CFrame.identity end
		w = if j.eltern and g[j.eltern] then gelenk(j.eltern) else CFrame.identity
		local r = drehung(self, key, j, P, d)
		if r then
			local dp = j.dp * q
			w = w * CFrame.new(dp) * CFrame.new(r.Position * q) * r.Rotation * CFrame.new(-dp)
		end
		welt[key] = w
		return w
	end
	local ps, cs = self.ps or {}, self.cs or {}
	self.ps, self.cs = ps, cs
	for i, e in self.teile do
		local o = e.o
		ps[i], cs[i] = e.p, basis * gelenk(e.glied) * CFrame.new(o.Position * q) * o.Rotation
		if gross then e.p.Size = V(e.z.X * e.mx:Dot(q), e.z.Y * e.my:Dot(q), e.z.Z * e.mz:Dot(q)) end
	end
	workspace:BulkMoveTo(ps, cs, Enum.BulkMoveMode.FireCFrameChanged)
	-- Augen
	for _, a in self.augen do
		local cf = basis * gelenk(a.glied) * CFrame.new(a.cf.Position * q) * a.cf.Rotation
		local b, ho, ti = a.b * q.X, a.h * q.Y, a.tief * q.X
		local gl = P.glut * (1 - lid)
		a.glut.Transparency = 1 - min(1, gl)
		if gl > 0.01 then a.glut.Size, a.glut.CFrame = V(b * 0.8, ho * 0.62 * (0.35 + 0.65 * min(1, gl)), ti), cf * CFrame.new(0, 0, -ti * 0.7) end
		if a.lid and not self.schatten then
			local an = lid > 0.04
			a.lid.Transparency, a.strich.Transparency = if an then 0 else 1, if an then 0 else 1
			if an then
				local hh = max(0.05, ho * lid)
				a.lid.Size, a.lid.CFrame = V(b, hh, ti), cf * CFrame.new(0, (ho - hh) / 2, -ti * 0.5)
				a.strich.Size, a.strich.CFrame = V(b, max(0.03, ho * 0.12), ti * 1.25), cf * CFrame.new(0, ho / 2 - hh, -ti * 0.5)
			end
		elseif a.lid then a.lid.Transparency, a.strich.Transparency = 1, 1 end
	end
	local kj = if g.Head then "Head" elseif g.Face then "Face" else nil
	self.kopf = if #self.augen >= 2 then (basis * gelenk(self.augen[1].glied) * CFrame.new((self.augen[1].cf.Position + self.augen[#self.augen].cf.Position) / 2 * q)).Position
		elseif kj then (basis * gelenk(kj) * CFrame.new(g[kj].dp * q)).Position else (basis * CFrame.new(0, self.H * q.Y * 0.75, -self.L * q.Z * 0.3)).Position
	self.scheitel = basis * CFrame.new(0, self.hi.Y * q.Y, 0)
end

-- Beine laufen lassen: weg = zurueckgelegter Weg in Koerperhoehen, staerke 0..1. Der Fuss am Boden wandert genau so weit nach hinten, wie der Koerper nach vorn geht (kein Rutschen).
function A:gehen(P, weg, staerke, schritt)
	if #self.beine == 0 then return end
	schritt = schritt or 0.42 -- Laenge eines Doppelschritts in Koerperhoehen
	for _, key in self.beine do
		local j = self.g[key]
		local ph = (weg / schritt + j.phase) % 1
		local aus, heb
		if ph < 0.6 then aus, heb = 0.5 - ph / 0.6, 0 -- steht
		else
			local x = (ph - 0.6) / 0.4
			aus, heb = -0.5 + x * x * (3 - 2 * x), sin(math.pi * x) end
		local w = math.deg(math.asin(math.clamp(aus * schritt * 0.6 * self.H / j.lang, -0.6, 0.6)))
		P.b[key] = (P.b[key] or 0) + w * staerke
		P.h[key] = (P.h[key] or 0) + heb * 0.2 * staerke
	end
end
function A:beineSetzen(P, vorn, hinten) -- anwinkeln im Sprung
	for _, key in self.beine do P.b[key] = (P.b[key] or 0) + (if self.g[key].vorn then vorn else hinten) end
end
function A:weg()
	self.halter:Destroy()
	self.m:Destroy()
end

A.LID = LID -- auch fuer PetIdle.client.lua
return A
