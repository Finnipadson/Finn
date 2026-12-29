-- Bubble Safari: UI-Stil (Atlas-Bilder aus Konzepte/ui-icons, ui-rahmen, seifen-flaschen; gebaut mit UI/atlas_bauen.py)
-- U.icon(name, props)      -> ImageLabel mit Icon (I_Muenze, I_Rucksack, ... / Seife1..15)
-- U.rahmen(name, props)    -> ImageLabel als 9-Slice-Rahmen (R_Panel, R_KnopfGruen, R_KarteGold, ...)
-- U.KARTE[selten]          -> Rahmenname je Seltenheit, U.knopfBild(farbe) -> Rahmenname + Toenung
local U = {}
U.ATLAS = { "rbxassetid://100951168135305", "rbxassetid://94713894914950", "rbxassetid://79257929390763", "rbxassetid://96427065727140", "rbxassetid://106416398518845", "rbxassetid://77476786070878" } -- 3 = UI/neu, 4 = UI/biom_icons.py
local A = {
	I_Muenze = { 1, 0, 0, 128, 128 },
	I_Rucksack = { 1, 128, 0, 128, 128 },
	I_Pfote = { 1, 256, 0, 128, 128 },
	I_Tasche = { 1, 384, 0, 128, 128 },
	I_Zaun = { 1, 512, 0, 128, 128 },
	I_Seife = { 1, 640, 0, 128, 128 },
	I_Weite = { 1, 0, 128, 128, 128 },
	I_Klee = { 1, 128, 128, 128, 128 },
	I_Schloss = { 1, 256, 128, 128, 128 },
	I_Haken = { 1, 384, 128, 128, 128 },
	I_Kreuz = { 1, 512, 128, 128, 128 },
	I_Truhe = { 1, 640, 128, 128, 128 },
	I_Krone = { 1, 0, 256, 128, 128 },
	I_Uhr = { 1, 128, 256, 128, 128 },
	I_Geldsack = { 1, 256, 256, 128, 128 },
	I_Buch = { 1, 384, 256, 128, 128 },
	I_PfeilKurve = { 1, 512, 256, 128, 128 },
	I_PfeilHoch = { 1, 640, 256, 128, 128 },
	I_Wiese = { 1, 0, 384, 128, 128 },
	I_Pilzwald = { 1, 128, 384, 128, 128 },
	I_Sumpf = { 1, 256, 384, 128, 128 },
	I_Wueste = { 1, 384, 384, 128, 128 },
	I_Schnee = { 1, 512, 384, 128, 128 },
	I_Kristall = { 1, 640, 384, 128, 128 },
	I_Blase = { 1, 0, 512, 128, 128 },
	I_Stab = { 1, 128, 512, 128, 128 },
	I_Blasebalg = { 1, 256, 512, 128, 128 },
	I_Stern = { 1, 384, 512, 128, 128 },
	I_Boost = { 1, 512, 512, 128, 128 },
	I_Tuer = { 1, 640, 512, 128, 128 },
	Seife1 = { 1, 768, 0, 128, 160 },
	Seife2 = { 1, 896, 0, 128, 160 },
	Seife3 = { 1, 768, 160, 128, 160 },
	Seife4 = { 1, 896, 160, 128, 160 },
	Seife5 = { 1, 768, 320, 128, 160 },
	Seife6 = { 1, 896, 320, 128, 160 },
	Seife7 = { 1, 768, 480, 128, 160 },
	Seife8 = { 1, 896, 480, 128, 160 },
	Seife9 = { 1, 0, 640, 128, 160 },
	Seife10 = { 1, 128, 640, 128, 160 },
	Seife11 = { 1, 256, 640, 128, 160 },
	Seife12 = { 1, 384, 640, 128, 160 },
	Seife13 = { 1, 512, 640, 128, 160 },
	Seife14 = { 1, 640, 640, 128, 160 },
	Seife15 = { 1, 768, 640, 128, 160 },
	R_Panel = { 2, 0, 0, 363, 206, {28, 66, 28, 30} },
	R_KnopfGruen = { 2, 367, 0, 181, 83, {26, 24, 26, 24} },
	R_KnopfRot = { 2, 552, 0, 169, 83, {26, 24, 26, 24} },
	R_KnopfOrange = { 2, 725, 0, 181, 82, {26, 24, 26, 24} },
	R_KnopfGrau = { 2, 0, 210, 169, 82, {26, 24, 26, 24} },
	R_BlaseRund = { 2, 173, 210, 113, 109 },
	R_PilleHolz = { 2, 290, 210, 226, 50, {25, 20, 25, 20} },
	R_Balken = { 2, 520, 210, 359, 60, {30, 24, 30, 24} },
	R_PilleBlase = { 2, 0, 323, 233, 55, {28, 22, 28, 22} },
	R_KarteGrau = { 2, 237, 323, 109, 143, {24, 26, 24, 26} },
	R_KarteBlau = { 2, 350, 323, 109, 143, {24, 26, 24, 26} },
	R_KarteLila = { 2, 463, 323, 107, 143, {24, 26, 24, 26} },
	R_KarteGold = { 2, 574, 323, 108, 143, {24, 26, 24, 26} },
	R_KarteRegenbogen = { 2, 686, 323, 109, 143, {24, 26, 24, 26} },
	R_Abzeichen = { 2, 799, 323, 79, 78 },
	R_Band = { 2, 0, 470, 165, 62 },
}
-- Atlas 3: Icons der neuen Oberflaeche (4 x 4 Zellen a 256 px, gezeichnet mit UI/neu_icons.py)
for i, n in { "Geschenk", "Korb", "Zahnrad", "Glueckstrank", "Glueckstrank3", "Trainingstrank", "Geld1", "Geld2", "Geld3", "Staerke", "AutoTraining", "RucksackPlus", "SuperBlase", "Klee4", "Chancen", "Schliessen" } do
	A["I_" .. n] = { 3, (i - 1) % 4 * 256, (i - 1) // 4 * 256, 256, 256 }
end
for i, n in { "Vulkan", "Gruselwald", "Gewitterberge", "Tiefsee", "Ruinen", "Void", "Note" } do A["I_" .. n] = { 4, (i - 1) % 4 * 256, (i - 1) // 4 * 256, 256, 256 } end -- Atlas 4: UI/biom_icons.py
-- Atlas 5 und 6: Shop-Icons aus Finns Bildern (UI/shop_icons.py)
for i, n in { "PGeld", "PGlueck", "PStaerke", "PRucksack", "PAuto", "Trank", "Trank3", "TrankBlau", "SuperBall", "Puster1", "Puster3", "Puster10", "Puster25", "Geld1x", "Geld2x", "Geld3x", "Geld4x", "Hantel1", "Hantel2", "Hantel3", "Tasche2", "Geschenk2", "Funke" } do
	local k = (i - 1) % 16
	A["I_" .. n] = { 5 + (i - 1) // 16, k % 4 * 256, k // 4 * 256, 256, 256 }
end
A.I_Band = { 6, 0, 768, 512, 160 }
U.A = A

local function setzen(o, props)
	for k, v in props or {} do
		if k ~= "Parent" then o[k] = v end
	end
	if props and props.Parent then o.Parent = props.Parent end
	return o
end

function U.bild(name, props, klasse)
	local e = A[name]
	local o = Instance.new(klasse or "ImageLabel")
	o.BackgroundTransparency = 1
	o.Image = U.ATLAS[e[1]]
	o.ImageRectOffset = Vector2.new(e[2], e[3])
	o.ImageRectSize = Vector2.new(e[4], e[5])
	if e[6] then
		local s = e[6]
		o.ScaleType = Enum.ScaleType.Slice
		o.SliceCenter = Rect.new(s[1], s[2], e[4] - s[3], e[5] - s[4])
	else
		o.ScaleType = Enum.ScaleType.Fit
	end
	return setzen(o, props)
end
function U.icon(name, props) return U.bild(if A[name] then name else "I_" .. name, props) end
function U.rahmen(name, props) return U.bild("R_" .. name, props) end
function U.setzeBild(o, name) -- vorhandenes ImageLabel auf anderes Atlas-Bild umstellen
	local e = A[name]
	o.Image = U.ATLAS[e[1]]
	o.ImageRectOffset = Vector2.new(e[2], e[3])
	o.ImageRectSize = Vector2.new(e[4], e[5])
	if e[6] then
		local s = e[6]
		o.ScaleType = Enum.ScaleType.Slice
		o.SliceCenter = Rect.new(s[1], s[2], e[4] - s[3], e[5] - s[4])
	end
end

U.KARTE = { Gewoehnlich = "R_KarteGrau", Ungewoehnlich = "R_KarteGrau", Selten = "R_KarteBlau", Episch = "R_KarteLila", Legendaer = "R_KarteGold", Mythisch = "R_KarteRegenbogen", Kosmisch = "R_KarteLila", Geheim = "R_KarteGrau", Ewig = "R_KarteBlau", Goettlich = "R_KarteGold" }
U.KARTE_TON = { Ungewoehnlich = Color3.fromRGB(170, 255, 170) } -- grauer Rahmen gruen getoent

local KNOEPFE = {
	{ "R_KnopfGruen", Color3.fromRGB(90, 200, 110) },
	{ "R_KnopfRot", Color3.fromRGB(240, 80, 80) },
	{ "R_KnopfOrange", Color3.fromRGB(240, 150, 60) },
}
function U.knopfBild(farbe) -- gibt Rahmenname + ImageColor3
	local best, bd = nil, 1e9
	for _, k in KNOEPFE do
		local c = k[2]
		local d = math.abs(c.R - farbe.R) + math.abs(c.G - farbe.G) + math.abs(c.B - farbe.B)
		if d < bd then best, bd = k[1], d end
	end
	if bd < 0.35 then return best, Color3.new(1, 1, 1) end
	-- sonst grauer Knopf, eingefaerbt (aufgehellt, damit der Glanz bleibt)
	local h, s, v = farbe:ToHSV()
	if s < 0.15 then return "R_KnopfGrau", Color3.new(1, 1, 1) end
	return "R_KnopfGrau", Color3.fromHSV(h, math.min(1, s * 1.1), 1)
end

U.BIOM_ICON = { Wiese = "Wiese", Pilzwald = "Pilzwald", Sumpf = "Sumpf", Wueste = "Wueste", Schnee = "Schnee", Kristall = "Kristall", Vulkan = "Vulkan", Gruselwald = "Gruselwald", Gewitterberge = "Gewitterberge", Tiefsee = "Tiefsee", Ruinen = "Ruinen", Void = "Void" }
U.HOLZ = Color3.fromRGB(90, 50, 20)   -- Textrand dunkelbraun
U.CREME = Color3.fromRGB(255, 244, 226)
U.BRAUN = Color3.fromRGB(110, 62, 28)

return U
