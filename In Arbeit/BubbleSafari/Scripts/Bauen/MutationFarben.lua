-- Bubble Safari: Paletten der Tiere fuer die 6 Mutationen umfaerben (Edit-Modus, execute_luau).
-- Jede Palettenfarbe wird nach ihrer Helligkeit auf einen Farbverlauf gelegt -> das Muster des Tiers bleibt erhalten.
local F = {}
local AS = game:GetService("AssetService")
local hex = Color3.fromHex
-- Verlauf: { Helligkeits-Rang 0..1, Farbe }; anteil = wie viel von der alten Farbe bleibt
F.VERLAUF = {
	Gold = { { 0, hex("3A1C00") }, { 0.18, hex("8A5200") }, { 0.45, hex("E09A00") }, { 0.75, hex("FFC81E") }, { 1, hex("FFF3A8") } },
	Frost = { { 0, hex("0C2A55") }, { 0.2, hex("1E6FC0") }, { 0.5, hex("4DB8F2") }, { 0.8, hex("A9E8FF") }, { 1, hex("FFFFFF") } },
	Blitz = { { 0, hex("100C2E") }, { 0.3, hex("2A2080") }, { 0.5, hex("4A3AD0") }, { 0.56, hex("FFD800") }, { 0.8, hex("FFEE20") }, { 1, hex("FFFFC8") } },
	Lava = { { 0, hex("0E0607") }, { 0.4, hex("2C1210") }, { 0.58, hex("5C1A10") }, { 0.66, hex("E03408") }, { 0.84, hex("FF7A10") }, { 1, hex("FFD640") } },
	Galaxie = { { 0, hex("080420") }, { 0.3, hex("2C1070") }, { 0.55, hex("6A28D8") }, { 0.75, hex("C048F0") }, { 0.9, hex("50C8FF") }, { 1, hex("FFFFFF") } },
}
local function hell(r, g, b) return (0.299 * r + 0.587 * g + 0.114 * b) / 255 end
local function auf(v, x)
	for i = 2, #v do
		if x <= v[i][1] then return v[i - 1][2]:Lerp(v[i][2], (x - v[i - 1][1]) / (v[i][1] - v[i - 1][1])) end
	end
	return v[#v][2]
end
-- quelle = TextureID; gibt { Name = EditableImage } zurueck.
function F.bilder(quelle)
	local img = AS:CreateEditableImageAsync(Content.fromUri(quelle))
	local gr = img.Size
	local alt = img:ReadPixelsBuffer(Vector2.zero, gr)
	local n = gr.X * gr.Y
	-- Rang: halb Helligkeit gestreckt auf dunkelste..hellste, halb Platz in der Reihenfolge der Farben
	local farben, liste = {}, {}
	for i = 0, n - 1 do
		local w = buffer.readu32(alt, i * 4)
		if not farben[w] then
			farben[w] = true
			table.insert(liste, { w = w, h = hell(buffer.readu8(alt, i * 4), buffer.readu8(alt, i * 4 + 1), buffer.readu8(alt, i * 4 + 2)) })
		end
	end
	table.sort(liste, function(a, b) return a.h < b.h end)
	local unten, oben = liste[1].h, liste[#liste].h
	for i, e in liste do
		e.platz = (i - 1) / math.max(1, #liste - 1)
		e.rang = 0.6 * (e.h - unten) / math.max(0.01, oben - unten) + 0.4 * (i - 1) / math.max(1, #liste - 1)
	end
	local aus = {}
	for _, name in { "Gold", "Frost", "Blitz", "Lava", "Galaxie", "Regenbogen" } do
		local karte = {}
		for _, e in liste do
			local b = buffer.create(4)
			if name == "Regenbogen" then
				-- fuer SurfaceAppearance (Overlay): deckend = Grau, wird mit SurfaceAppearance.Color getoent (Hauptfarbe);
				-- helle Stellen (Muster) fast durchsichtig -> MeshPart.Color (Zweitfarbe) scheint durch; Augen/Nase bleiben dunkel
				local v, al = 0.45 + 0.55 * math.min(1, e.rang * 1.7), 1
				if e.h < 0.14 then v = e.h elseif e.rang > 0.62 then v, al = 1, 0.12 end
				buffer.writeu8(b, 0, v * 255) buffer.writeu8(b, 1, v * 255) buffer.writeu8(b, 2, v * 255) buffer.writeu8(b, 3, al * 255)
			else
				local c = auf(F.VERLAUF[name], e.rang)
				buffer.writeu8(b, 0, c.R * 255) buffer.writeu8(b, 1, c.G * 255) buffer.writeu8(b, 2, c.B * 255) buffer.writeu8(b, 3, 255)
			end
			karte[e.w] = buffer.readu32(b, 0)
		end
		local neu = buffer.create(n * 4)
		for i = 0, n - 1 do buffer.writeu32(neu, i * 4, karte[buffer.readu32(alt, i * 4)]) end
		local e = AS:CreateEditableImage({ Size = gr })
		e:WritePixelsBuffer(Vector2.zero, gr, neu)
		aus[name] = e
	end
	img:Destroy()
	return aus
end
return F
