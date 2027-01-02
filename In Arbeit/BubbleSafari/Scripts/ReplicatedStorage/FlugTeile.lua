-- Bubble Safari: FlugTeile (ModuleScript). Bausteine fuer die Fluganimationen: Leuchtbilder, Baender, Blitze. Bilder kommen aus den vier Spezialmodulen (dort schon vorgeladen).
-- Alle Orte sind relativ zur Mitte der Blase (r.nabe steht dort, ungedreht); so bleibt auch bei 2000 Studs/s alles genau an der Blase.
local RS = script.Parent
local O, W, C, V = require(RS:WaitForChild("Overcharge")), require(RS:WaitForChild("Tornado")), require(RS:WaitForChild("Cosmic")), require(RS:WaitForChild("Divine"))
local H = O.H
local neu, zahlen = H.neu, H.zahlen
local Z = { H = H, FLACH = O.FLACH }
local BILD = {} -- Name -> { Modul, Name dort }
for m, namen in { [O] = "glanz strich linie luft film rand welle ering blitz risse", [W] = "haut1 haut2 glanzlicht mini1 mini2 mini3 band regenring wirbel lichtnetz bodenring", [C] = "arme gasnebel sterne nebel glutring staub1 staub2 karte1 karte2 karte3 saturn tiefe", [V] = "feder portal3 halo umlauf goldmini goldband saeule mitte bluete blatt zier1 portal1 portal2 siegel" } do
	for _, n in string.split(namen, " ") do BILD[n] = { m, n } end
end
BILD.stern, BILD.goldstern = { C, "stern" }, { V, "stern" }
function Z.id(name) return BILD[name][1].BILD[BILD[name][2]] end
function Z.da(name) return BILD[name][1].da[BILD[name][2]] == true end

function Z.rgb(r, g, b) return Color3.fromRGB(r, g, b) end
Z.WEISS = Z.rgb(255, 255, 255)
function Z.farbe(a, b) return ColorSequence.new(a, b or a) end
function Z.kreis(w, r, y) return Vector3.new(math.cos(w) * r, y or 0, -math.sin(w) * r) end
-- Rahmen, dessen Y-Achse in Richtung d zeigt (fuer Ringe quer zum Flug)
function Z.quer(d)
	local h = if math.abs(d.Y) < 0.95 then Vector3.yAxis else Vector3.xAxis
	local x = h:Cross(d).Unit
	return CFrame.fromMatrix(Vector3.zero, x, d, x:Cross(d))
end

-- ---------- Bild ----------
function Z.bild(eltern, name, props)
	local a0, a1 = neu("Attachment", { Parent = eltern }), neu("Attachment", { Parent = eltern })
	local b = neu("Beam", { Attachment0 = a0, Attachment1 = a1, Texture = Z.id(name), TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = true, Segments = 1,
		LightEmission = 0.7, LightInfluence = 0, Brightness = 1.6, Enabled = false })
	for k, v in props or {} do b[k] = v end
	b.Parent = eltern
	return { a0 = a0, a1 = a1, b = b, n = name, s = -1, d = -1, an = false }
end
function Z.scheibe(eltern, name, farbe, hell, emission)
	return Z.bild(eltern, name, { FaceCamera = false, Brightness = hell or 1.6, LightEmission = emission or 0.7, Color = Z.farbe(farbe or Z.WEISS) })
end
local function an(o, sicht) -- Deckkraft 0..1; schreibt nur bei Aenderung
	local soll = sicht > 0.012 and Z.da(o.n)
	if soll ~= o.an then o.an, o.b.Enabled = soll, soll end
	if soll and math.abs(o.s - sicht) > 0.02 then
		o.s = sicht
		o.b.Transparency = NumberSequence.new(1 - math.clamp(sicht, 0, 1))
	end
	return soll
end
Z.an = an
local function breite(o, b)
	if o.d < 0 or math.abs(b - o.d) > 0.01 * o.d then
		o.d = b
		o.b.Width0, o.b.Width1 = b, b
	end
end
function Z.farbig(o, a, b) o.b.Color = ColorSequence.new(a, b or a) end
-- schaut immer zur Kamera; achse = oben im Bild, breit = Breite zu Hoehe
function Z.zeig(o, ort, d, sicht, achse, breit)
	if not an(o, if d > 0.02 then sicht else 0) then return end
	local h = achse * (d / 2)
	o.a0.Position, o.a1.Position = ort + h, ort - h
	breite(o, d * (breit or 1))
end
function Z.linie(o, p, q, b, sicht)
	if not an(o, sicht) then return end
	o.a0.Position, o.a1.Position = p, q
	breite(o, b)
end
-- flach in der XZ-Ebene von cf
function Z.leg(o, cf, d, sicht)
	if not an(o, if d > 0.02 then sicht else 0) then return end
	o.a0.CFrame, o.a1.CFrame = cf * CFrame.new(-d / 2, 0, 0) * O.FLACH, cf * CFrame.new(d / 2, 0, 0) * O.FLACH
	breite(o, d)
end

-- ---------- Band durch n Punkte ----------
local Band = {}
Band.__index = Band
function Z.band(eltern, n, name, props)
	local s = setmetatable({ a = {}, b = {}, w = {}, l = {}, s = {}, n = n, name = name, sichtbar = false }, Band)
	for i = 1, n do s.a[i] = neu("Attachment", { Parent = eltern }) end
	for i = 1, n - 1 do
		local b = neu("Beam", { Attachment0 = s.a[i], Attachment1 = s.a[i + 1], Texture = Z.id(name), TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = true, Segments = 3, LightEmission = 0.7, LightInfluence = 0, Brightness = 1.6, Enabled = false })
		for k, v in props or {} do b[k] = v end
		b.Parent = eltern
		s.b[i] = b
	end
	return s
end
function Band:aus()
	if not self.sichtbar then return end
	self.sichtbar = false
	for _, b in self.b do b.Enabled = false end
end
-- ort(x), breit(x), sicht(x) mit x = 0..1 entlang des Bands; farbe(x) nur, wenn sie wandert
function Band:setz(ort, breit, sicht, farbe)
	if not Z.da(self.name) then return self:aus() end
	local n = self.n
	local p, w, si = table.create(n), table.create(n), table.create(n)
	for i = 1, n do
		local x = (i - 1) / (n - 1)
		p[i], w[i], si[i] = ort(x), breit(x), math.clamp(sicht(x), 0, 1)
	end
	for i = 1, n do
		local t = p[math.min(i + 1, n)] - p[math.max(i - 1, 1)]
		t = if t.Magnitude > 0.001 then t.Unit else Vector3.zAxis
		local z = t:Cross(if math.abs(t.Y) < 0.95 then Vector3.yAxis else Vector3.xAxis).Unit
		self.a[i].CFrame = CFrame.fromMatrix(p[i], t, z:Cross(t), z)
	end
	self.sichtbar = true
	for i, b in self.b do
		local s1, s2 = si[i], si[i + 1]
		local soll = s1 > 0.012 or s2 > 0.012
		if b.Enabled ~= soll then b.Enabled = soll end
		if not soll then continue end
		local l = (p[i + 1] - p[i]).Magnitude / 3
		if math.abs((self.l[i] or -9) - l) > 0.04 * l then self.l[i], b.CurveSize0, b.CurveSize1 = l, l, l end
		b.Width0, b.Width1 = w[i], w[i + 1]
		local alt = self.s[i]
		if not alt or math.abs(alt[1] - s1) > 0.02 or math.abs(alt[2] - s2) > 0.02 then
			self.s[i] = { s1, s2 }
			b.Transparency = NumberSequence.new(1 - s1, 1 - s2)
		end
		if farbe then b.Color = ColorSequence.new(farbe((i - 1) / (n - 1)), farbe(i / (n - 1))) end
	end
end

-- ---------- Gezackter Blitz ----------
local rng = Random.new()
local Blitz = {}
Blitz.__index = Blitz
function Z.blitz(eltern, n, f1, f2, props)
	local s = setmetatable({ a = {}, b = {}, z = {}, n = n, bis = 0, an = false }, Blitz)
	for i = 0, n do s.a[i] = neu("Attachment", { Parent = eltern }) end
	for i = 1, n do
		local b = neu("Beam", { Attachment0 = s.a[i - 1], Attachment1 = s.a[i], Texture = Z.id("linie"), TextureMode = Enum.TextureMode.Stretch, FaceCamera = true, Segments = 1, LightEmission = 0.4, LightInfluence = 0, Brightness = 2.2, ZOffset = 0.35, Color = ColorSequence.new(f1, f2), Enabled = false })
		for k, v in props or {} do b[k] = v end
		b.Parent = eltern
		s.b[i] = b
	end
	return s
end
function Blitz:aus()
	if not self.an then return end
	self.an = false
	for _, b in self.b do b.Enabled = false end
end
local function schmuck(self, breite, sicht)
	if not Z.da("linie") then return self:aus() end
	self.an = true
	for i, b in self.b do
		b.Width0, b.Width1 = breite * (1 - (i - 1) / self.n * 0.6), breite * (1 - i / self.n * 0.6)
		b.Transparency = NumberSequence.new(1 - sicht * rng:NextNumber(0.75, 1))
		b.Enabled = true
	end
end
-- Zacken neu wuerfeln; danach mit :halten nur die Enden nachfuehren
function Blitz:zucken(von, nach, breite, sicht, zack)
	local l = (nach - von).Magnitude * (zack or 0.14)
	for i = 0, self.n do self.z[i] = if i == 0 or i == self.n then Vector3.zero else rng:NextUnitVector() * l * rng:NextNumber(0.35, 1) end
	self:halten(von, nach)
	schmuck(self, breite, sicht)
end
function Blitz:halten(von, nach)
	for i = 0, self.n do self.a[i].Position = von:Lerp(nach, i / self.n) + (self.z[i] or Vector3.zero) end
end
-- kriecht ueber eine Kugel vom Radius r, von Richtung n1 nach n2
function Blitz:haut(n1, n2, r, breite, sicht)
	for i = 0, self.n do
		local d = n1:Lerp(n2, i / self.n) + (if i == 0 or i == self.n then Vector3.zero else rng:NextUnitVector() * 0.16)
		self.a[i].Position = d.Unit * r
	end
	schmuck(self, breite, sicht)
end

function Z.funken(eltern, name, props)
	local e = H.funken(eltern, { Texture = Z.id(name) })
	for k, v in props do e[k] = v end
	return e
end
Z.zahlen = zahlen

return Z
