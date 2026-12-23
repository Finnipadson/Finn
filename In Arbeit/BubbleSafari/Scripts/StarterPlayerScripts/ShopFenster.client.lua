-- Bubble Safari: Shop, Chancen-Anzeige, taegliche Belohnung und Boost-Uhren (LocalScript in StarterPlayerScripts)
local MPS = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")

local D = require(RS:WaitForChild("Daten"))
local S = require(RS:WaitForChild("ShopDaten"))
local TM = require(RS:WaitForChild("TierModelle"))
local U = require(RS:WaitForChild("UIStil"))
local N = require(RS:WaitForChild("NeuUI"))
local Remotes = RS:WaitForChild("Remotes")
local KaufStarten, TagHolen, TagErhalten = Remotes:WaitForChild("KaufStarten"), Remotes:WaitForChild("TagHolen"), Remotes:WaitForChild("TagErhalten")
local PusterSchalten = Remotes:WaitForChild("PusterSchalten")

local p = Players.LocalPlayer
local neu, text, F = N.neu, N.text, N.FARBE
local LINKS = Enum.TextXAlignment.Left
local WEISS = Color3.fromRGB(255, 255, 255)
local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end
local function attr(name, sonst) local v = p:GetAttribute(name) if v == nil then return sonst end return v end
local function bei(namen, f) for _, n in namen do p:GetAttributeChangedSignal(n):Connect(f) end end

local haupt = p:WaitForChild("PlayerGui"):WaitForChild("BubbleUI")
local gui = neu("ScreenGui", { Name = "ShopUI", ResetOnSpawn = false, IgnoreGuiInset = true, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, DisplayOrder = 1, Parent = p.PlayerGui })

local function leeren(o)
	for _, c in o:GetChildren() do
		if c:IsA("GuiObject") then c:Destroy() end
	end
end

-- ===== Chancen (Pflicht vor jedem Kauf, der Glueck veraendert) =====
local chancenFenster, chancenInhalt = N.fenster({ gui = gui, name = "Chancen", titel = "Chancen", icon = "Chancen", farbe = F.Blau, B = 820, H = 610 })
local chancenZurueck -- Fenster, das nach dem Schliessen wieder aufgeht
local chancenZeichnen
do
	local ZONEN = { { "SCHWACH", 1 }, { "GUT", 2 }, { "PERFEKT", 3 }, { "MAX", 5 } }
	local biom, zone = nil, 2
	local function prozent(x) return (string.gsub(string.format("%.4f", x * 100), "%.", ",")) .. " %" end
	chancenZeichnen = function()
		leeren(chancenInhalt)
		local hier, g0 = D.biomBei(D.landeWeite(D.kraftGenutzt(attr("Stufe", 1), attr("KraftWahl", -1)), attr("Seife", 1)))
		biom = biom or hier.id
		local b = hier
		for _, x in D.Biome do if x.id == biom then b = x end end
		if b ~= hier then g0 = b.gVon end
		for i, x in D.Biome do
			local schritt = 432 / #D.Biome
			local k = N.knopf({ Size = UDim2.fromOffset(schritt - 4, 58), Position = UDim2.fromOffset((i - 1) * schritt, 0), Parent = chancenInhalt }, if x.id == biom then F.Gruen else F.Grau)
			U.icon(U.BIOM_ICON[x.id], { Size = UDim2.fromOffset(38, 38), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.5, -2), ZIndex = 4, Parent = k })
			k.Activated:Connect(function() biom = x.id; chancenZeichnen() end)
		end
		for i, z in ZONEN do
			N.knopf({ Size = UDim2.fromOffset(80, 58), Position = UDim2.new(1, (i - 5) * 84 + 4, 0, 0), Text = z[1], Parent = chancenInhalt }, if i == zone then F.Orange else F.Grau).Activated:Connect(function() zone = i; chancenZeichnen() end)
		end
		-- gleiche Rechnung wie der Server beim Pusten
		local basis = g0 * (1 + D.Seifen[attr("Seife", 1)].glueck + attr("Serie", 0) * 0.1) * ZONEN[zone][2]
		local jetzt = S.glueckFaktor(p)
		local mehr = jetzt + (if attr("BoostGlueck", 0) > 0 then 0 else 1)
		local a, c = D.chancen(b.id, basis * jetzt), D.chancen(b.id, basis * mehr)
		local s, g = {}, {}
		for _, e in S.nurEpisch(a) do s[e.id] = e.p end
		for _, e in S.glueckPuster(a) do g[e.id] = e.p end
		local SP = { { 0.29, "Jetzt (x" .. jetzt .. ")", rgb(255, 255, 255) }, { 0.465, "Mit Glück (x" .. mehr .. ")", rgb(150, 255, 120) }, { 0.64, "Glücks-Puster", rgb(120, 235, 255) }, { 0.815, "Super-Puster", rgb(255, 214, 90) } }
		text({ Size = UDim2.new(0.27, 0, 0, 24), Position = UDim2.fromOffset(12, 75), Text = b.name, TextXAlignment = LINKS, Parent = chancenInhalt })
		for _, x in SP do text({ Size = UDim2.new(0.17, 0, 0, 22), Position = UDim2.new(x[1], 0, 0, 76), Text = x[2], TextColor3 = x[3], Parent = chancenInhalt }) end
		for i, e in a do
			local t = D.Tiere[e.id]
			local z = N.zeile({ Size = UDim2.new(1, 0, 0, 40), Position = UDim2.fromOffset(0, 106 + (i - 1) * 46), Parent = chancenInhalt }, nil, 10)
			text({ Size = UDim2.new(0.27, 0, 0, 24), Position = UDim2.fromOffset(14, 8), Text = t.name, TextColor3 = D.Seltenheit[t.selten].farbe, TextXAlignment = LINKS, Parent = z })
			for k, w in { e.p, c[i].p, g[e.id], s[e.id] or 0 } do
				text({ Size = UDim2.new(0.17, 0, 0, 22), Position = UDim2.new(SP[k][1], 0, 0, 9), Text = prozent(w), TextColor3 = SP[k][3], Parent = z })
			end
		end
		local function groessen(g) local q = D.groessenChancen(g) return "Normal " .. prozent(q[1]) .. "  ·  GROSS " .. prozent(q[2]) .. "  ·  RIESIG " .. prozent(q[3]) end
		text({ Size = UDim2.new(1, -20, 0, 20), Position = UDim2.fromOffset(10, 434), Text = "Größe jetzt:  " .. groessen(basis * jetzt), Parent = chancenInhalt })
		text({ Size = UDim2.new(1, -20, 0, 20), Position = UDim2.fromOffset(10, 460), Text = "Größe mit Glück:  " .. groessen(basis * mehr), TextColor3 = rgb(150, 255, 120), Parent = chancenInhalt })
		text({ Size = UDim2.new(1, -20, 0, 18), Position = UDim2.fromOffset(10, 494), Text = "Gilt für deine Seife und Serie. Werte sind gerundet, die Summe kann leicht von 100 % abweichen.", TextColor3 = N.MATT, RandDicke = 0, Parent = chancenInhalt })
	end
	chancenFenster:GetPropertyChangedSignal("Visible"):Connect(function()
		if chancenFenster.Visible then
			biom = nil
			chancenZeichnen()
		elseif chancenZurueck then
			local z = chancenZurueck
			chancenZurueck = nil
			task.defer(function() -- nur wenn der Spieler nicht gerade ein anderes Fenster geoeffnet hat
				if not N.istOffen() then z.Visible = true end
			end)
		end
	end)
	bei({ "BoostGlueck", "Pass_Glueck", "Seife", "Stufe", "Serie" }, function()
		if chancenFenster.Visible and (attr("BoostGlueck", 0) % 10 == 0) then chancenZeichnen() end
	end)
end
local function chancenOeffnen(von)
	chancenFenster.Visible = true
	chancenZurueck = von
end
-- Der Seifenladen (Client.client.lua) hat auch einen Chancen-Knopf
local signal = neu("BindableEvent", { Name = "ChancenOeffnen", Parent = gui })
signal.Event:Connect(chancenOeffnen)

-- ===== Shop =====
local shopFenster, shopInhalt = N.fenster({ gui = gui, name = "Shop", titel = "Shop", icon = "Korb", farbe = F.Rot, B = 1000, H = 610 })
local shopSeite = neu("ScrollingFrame", { Name = "Seite", Size = UDim2.new(1, 8, 1, -72), Position = UDim2.fromOffset(-4, 70), BackgroundTransparency = 1, BorderSizePixel = 0, ScrollBarThickness = 12, ScrollBarImageColor3 = N.MATT, ScrollingDirection = Enum.ScrollingDirection.Y, CanvasSize = UDim2.new(), Parent = shopInhalt })
local preise = {} -- [key] = Preis laut Roblox (kann je Spieler abweichen)
local STRAHLEN = "rbxassetid://71061019935447" -- UI/strahlen.py
local BAND_FARBE = { Gut = F.Blau, Super = F.Orange, Best = WEISS }
local REGENBOGEN = ColorSequence.new({ ColorSequenceKeypoint.new(0, rgb(255, 84, 84)), ColorSequenceKeypoint.new(0.25, rgb(255, 190, 50)), ColorSequenceKeypoint.new(0.5, rgb(90, 215, 90)), ColorSequenceKeypoint.new(0.75, rgb(60, 160, 255)), ColorSequenceKeypoint.new(1, rgb(200, 90, 255)) })

local function kaufKnopf(e, k, props)
	props.Name, props.ZIndex, props.Parent = "Kaufen", 4, k
	if table.find(S.PAESSE, e) and S.hat(p, e.key) then
		props.Text = "Gehört dir"
		N.knopfIcon(N.knopf(props, F.Grau), "Haken", 36)
		return
	end
	local gesperrt = e.zufall and attr("ZufallGesperrt", true)
	props.Text = if gesperrt then "Hier nicht verfügbar" elseif e.id == 0 then "Bald!" else N.ROBUX .. " " .. (preise[e.key] or e.preis)
	N.knopf(props, if gesperrt or e.id == 0 then F.Grau else F.Gruen).Activated:Connect(function() KaufStarten:FireServer(e.key) end)
end
local function chancenKnopf(k, props)
	props.Name, props.Text, props.ZIndex, props.Parent = "Chancen", "Chancen", 5, k
	N.knopf(props, F.Blau).Activated:Connect(function() chancenOeffnen(shopFenster) end)
end
local function grund(e, x, y, w, h)
	local k = N.flaeche({ Name = e.key, Size = UDim2.fromOffset(w, h), Position = UDim2.fromOffset(x, y), Parent = shopSeite }, e.farbe, 18, 4)
	k.Innen.Glanz.Size = UDim2.new(1, -10, 0.24, 0)
	neu("ImageLabel", { Size = UDim2.new(1, -6, 1, -8), Position = UDim2.fromOffset(3, 3), BackgroundTransparency = 1, Image = N.KACHEL, ScaleType = Enum.ScaleType.Tile, TileSize = UDim2.fromOffset(38, 38), ImageTransparency = 0.45, ZIndex = 1, Parent = k }, { N.ecke(16) })
	return k
end
-- Breite Karte (Paesse, Boosts): Bild links, Text und Knopf rechts
local function karte(e, x, y, w, h)
	local k = grund(e, x, y, w, h)
	local g = math.min(h - 74, math.floor(w * 0.4))
	text({ Size = UDim2.new(1, if e.chancen then -140 else -28, 0, 40), Position = UDim2.fromOffset(14, 10), Text = e.name, RandDicke = 3.5, TextXAlignment = LINKS, ZIndex = 4, Parent = k })
	neu("ImageLabel", { Size = UDim2.fromOffset(g * 1.1, g * 1.1), Position = UDim2.fromOffset(8 - g * 0.05, 58 - g * 0.05), BackgroundTransparency = 1, Image = STRAHLEN, ImageTransparency = 0.55, ZIndex = 2, Parent = k })
	U.icon(e.icon, { Size = UDim2.fromOffset(g, g), Position = UDim2.fromOffset(8, 58), Rotation = -4, ZIndex = 3, Parent = k })
	local tx = g + 20
	text({ Name = "Text", Size = UDim2.new(1, -tx - 14, 0, h - 142), Position = UDim2.fromOffset(tx, 56), Text = e.text, TextWrapped = true, TextScaled = false, TextSize = if w > 400 then 28 else 22, ZIndex = 4, Parent = k })
	kaufKnopf(e, k, { Size = UDim2.new(1, -tx - 14, 0, 58), Position = UDim2.new(0, tx, 1, -76) })
	if e.chancen then chancenKnopf(k, { Size = UDim2.fromOffset(112, 40), Position = UDim2.new(1, -122, 0, 10) }) end
	if e.super and attr("SuperPuster", 0) > 0 then
		text({ Size = UDim2.fromOffset(g, 30), Position = UDim2.new(0, 8, 1, -44), Text = "Bereit: " .. attr("SuperPuster", 0), TextColor3 = rgb(255, 240, 130), ZIndex = 5, Parent = k })
	end
end
-- Hohe Karte (Mengen): Band, Bild auf Strahlen, Menge, Knopf
local HAUFEN = { [1] = { { 0, 0, 1 } }, [3] = { { 0, -0.24, 0.62 }, { -0.26, 0.18, 0.62 }, { 0.26, 0.18, 0.62 } } }
for n, spalten in { [10] = { 3, 4, 3 }, [25] = { 4, 5, 5, 4 } } do
	HAUFEN[n] = {}
	for z, anzahl in spalten do
		for i = 1, anzahl do table.insert(HAUFEN[n], { (i - (anzahl + 1) / 2) * 0.88 / 4, (z - (#spalten + 1) / 2) * 0.7 / #spalten, if n == 10 then 0.42 else 0.34 }) end
	end
end
local function hoheKarte(e, x, y, w, h)
	local k = grund(e, x, y, w, h)
	if e.band then
		local b = N.flaeche({ Name = "Band", Size = UDim2.new(1, -16, 0, 40), Position = UDim2.fromOffset(8, 8), ZIndex = 5, Parent = k }, BAND_FARBE[e.band], 20, 3)
		if e.band == "Best" then
			b.Innen.UIGradient.Color, b.Innen.UIGradient.Rotation = REGENBOGEN, 0
		end
		text({ Size = UDim2.new(1, -20, 0, 26), Position = UDim2.fromOffset(10, 5), Text = S.BAND[e.band], RandDicke = 3, ZIndex = 3, Parent = b })
	end
	local g = 150
	local my = 128
	neu("ImageLabel", { Size = UDim2.fromOffset(w - 10, w - 10), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, my + 4), BackgroundTransparency = 1, Image = STRAHLEN, ImageTransparency = 0.45, ZIndex = 2, Parent = k })
	for i, q in HAUFEN[e.puster or 1] do
		U.icon(e.icon, { Size = UDim2.fromOffset(g * q[3], g * q[3]), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, g * q[1] * 1.15, 0, my + g * q[2]), Rotation = -4, ZIndex = 3, Parent = k })
	end
	if e.chancen then chancenKnopf(k, { Size = UDim2.fromOffset(104, 34), Position = UDim2.fromOffset(8, 54) }) end
	local menge = if e.puster then "+" .. e.name elseif e.min then "+$" .. D.format(S.geldMenge(e, attr("Einkommen", 0))) else "+" .. D.format(select(2, S.staerkePaket(e, attr("Stufe", 1)))) .. " Kraft"
	neu("Frame", { Size = UDim2.new(1, -24, 0, 38), Position = UDim2.new(0, 12, 1, -116), BackgroundColor3 = rgb(0, 0, 0), BackgroundTransparency = 0.62, BorderSizePixel = 0, ZIndex = 3, Parent = k }, { N.ecke(19) })
	text({ Name = "Text", Size = UDim2.new(1, -44, 0, 28), Position = UDim2.new(0, 22, 1, -111), Text = menge, TextColor3 = rgb(255, 240, 130), RandDicke = 3, ZIndex = 4, Parent = k })
	kaufKnopf(e, k, { Size = UDim2.new(1, -24, 0, 56), Position = UDim2.new(0, 12, 1, -70) })
end

local SEITEN = { "Pässe", "Boosts", "Glück", "Geld", "Stärke" }
local ABSCHNITT = { "Pässe", "Boosts", "Glücks-Puster", "Geld", "Stärke" }
local abschnittY = {}
local function shopZeichnen() -- alles untereinander; die Reiter springen zum Abschnitt
	leeren(shopSeite)
	local B, L, hB, hH = 944, 14, 226, 330
	local y = 4
	for s, seite in SEITEN do
		abschnittY[s] = y - 4
		for _, sx in { 0, 1 } do
			neu("Frame", { Size = UDim2.fromOffset(B / 2 - 170, 3), AnchorPoint = Vector2.new(sx, 0.5), Position = UDim2.fromOffset(4 + sx * B, y + 22), BackgroundColor3 = N.MATT, BorderSizePixel = 0, Parent = shopSeite }, { neu("UIGradient", { Rotation = sx * 180, Transparency = NumberSequence.new(1, 0) }) })
		end
		local titel = N.zeile({ Size = UDim2.fromOffset(300, 42), Position = UDim2.fromOffset(4 + B / 2 - 150, y), Parent = shopSeite }, N.ZEILE, 21)
		text({ Size = UDim2.new(1, -30, 0, 28), Position = UDim2.fromOffset(15, 6), Text = ABSCHNITT[s], RandDicke = 3, Parent = titel })
		y += 54
		if s == 3 then
			text({ Name = "Hinweis", Size = UDim2.fromOffset(B - 20, 24), Position = UDim2.fromOffset(14, y - 4), Text = "Für den nächsten Wurf: x" .. S.PUSTER_FAKTOR .. " Chance auf Legendär und Mythisch!" .. (if attr("GlueckPuster", 0) > 0 then "  ·  Du hast noch " .. attr("GlueckPuster", 0) else ""), TextColor3 = rgb(150, 255, 120), Parent = shopSeite })
			y += 30
		elseif s == 5 then -- passt sich der eigenen Staerke an
			local kraft = D.pustkraft(attr("Stufe", 1))
			local amEnde = D.weiteBei(kraft, attr("Seife", 1)) >= D.TAL_ENDE - 30
			text({ Name = "Hinweis", Size = UDim2.fromOffset(B - 20, 24), Position = UDim2.fromOffset(14, y - 4), Text = "Deine Pustkraft: " .. D.format(kraft) .. "  ·  " .. (if amEnde then "Du kommst schon bis in die letzte Welt!" else "Ein Rebirth setzt sie zurück."), TextColor3 = if amEnde then rgb(255, 214, 90) else nil, Parent = shopSeite })
			y += 30
		end
		local liste = {}
		for _, e in if s == 1 then S.PAESSE else S.ARTIKEL do if s == 1 or e.seite == seite then table.insert(liste, e) end end
		if s <= 2 then
			local gw, kw = (B - L) / 2, (B - 2 * L) / 3
			for i, e in liste do -- zwei je Zeile; Paesse ab dem dritten drei je Zeile
				if s == 1 and i > 2 then karte(e, 4 + (i - 3) * (kw + L), y + hB + L, kw, hB) else karte(e, 4 + (i - 1) % 2 * (gw + L), y + (i - 1) // 2 * (hB + L), gw, hB) end
			end
			y += 2 * hB + L
		else
			local w = (B - 3 * L) / 4
			local x0 = 4 + (B - #liste * w - (#liste - 1) * L) / 2
			for i, e in liste do hoheKarte(e, x0 + (i - 1) * (w + L), y, w, hH) end
			y += hH
		end
		y += 24
	end
	shopSeite.CanvasSize = UDim2.fromOffset(0, y - 10)
end
local aktSeite = 1
local function springen() shopSeite.CanvasPosition = Vector2.new(0, abschnittY[aktSeite] or 0) end
local shopTab = N.tabs(shopInhalt, SEITEN, F.Orange, function(i)
	aktSeite = i
	if shopFenster.Visible then springen() end
end)
local function shopAuffrischen() if shopFenster.Visible then shopZeichnen() end end
shopFenster:GetPropertyChangedSignal("Visible"):Connect(function()
	shopAuffrischen()
	if shopFenster.Visible then springen() end
end)
do
	local a = { "ZufallGesperrt", "SuperPuster", "GlueckPuster", "Einkommen", "Stufe", "Seife" }
	for _, e in S.PAESSE do table.insert(a, "Pass_" .. e.key) end
	bei(a, shopAuffrischen)
end
task.spawn(function() -- echte Preise holen
	for _, e in S.nachKey do
		if e.id > 0 then
			local art = if table.find(S.PAESSE, e) then Enum.InfoType.GamePass else Enum.InfoType.Product
			local ok, info = pcall(MPS.GetProductInfoAsync, MPS, e.id, art)
			if ok and info and info.PriceInRobux then preise[e.key] = info.PriceInRobux end
		end
	end
	shopAuffrischen()
end)
local function shopOeffnen(seite)
	shopTab(seite)
	shopFenster.Visible = true
end

-- ===== Taegliche Belohnung =====
local tagFenster, tagInhalt = N.fenster({ gui = gui, name = "Belohnung", titel = "Tägliche Belohnung", icon = "Geschenk", farbe = F.Orange, B = 860, H = 540 })
local tagUhr
local function tagZeichnen()
	leeren(tagInhalt)
	tagUhr = nil
	local bereit = attr("TagBereit", false)
	local nr = attr("TagNr", 0)
	local geholt = if nr == 7 and bereit then 0 else nr -- nach Tag 7 beginnt eine neue Woche
	local dran = geholt + 1
	local W, H, L = 186, 222, 12
	for i = 1, 6 do
		local t = S.TAGE[i]
		local weg, an = i <= geholt, i == dran and bereit
		local farbe = if an then F.Orange elseif weg then rgb(48, 58, 88) else N.ZEILE
		local x, y = (i - 1) % 3 * (W + L), (i - 1) // 3 * (H + L)
		local props = { Name = "Tag" .. i, Size = UDim2.fromOffset(W, H), Position = UDim2.fromOffset(x, y), Parent = tagInhalt }
		local k = if an then N.flaeche(props, farbe, 16, 4) else N.zeile(props, farbe, 16)
		text({ Size = UDim2.new(1, -16, 0, 34), Position = UDim2.fromOffset(8, 10), Text = "Tag " .. i, TextTransparency = if weg then 0.45 else 0, ZIndex = 3, Parent = k })
		U.icon(t.icon, { Size = UDim2.fromOffset(112, 112), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 50), ImageTransparency = if weg then 0.65 else 0, ZIndex = 3, Parent = k })
		if weg then U.icon("Haken", { Size = UDim2.fromOffset(92, 92), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 62), ZIndex = 5, Parent = k }) end
		text({ Size = UDim2.new(1, -16, 0, 34), Position = UDim2.new(0, 8, 1, -48), Text = if t.glueck then "Glück " .. t.glueck // 60 .. " Min" else "$" .. D.format(S.geldMenge(t, attr("Einkommen", 0))), TextColor3 = rgb(150, 255, 110), TextTransparency = if weg then 0.45 else 0, ZIndex = 3, Parent = k })
	end
	-- Tag 7: Regenbogen-Karte mit dem Tier
	local x = 3 * (W + L)
	local k = neu("Frame", { Name = "Tag7", Size = UDim2.fromOffset(820 - x, 2 * H + L - 76), Position = UDim2.fromOffset(x, 0), BackgroundColor3 = rgb(255, 255, 255), BorderSizePixel = 0, Parent = tagInhalt }, {
		N.ecke(16), N.rand(4),
		neu("UIGradient", { Rotation = 55, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, rgb(255, 104, 104)), ColorSequenceKeypoint.new(0.3, rgb(255, 196, 64)), ColorSequenceKeypoint.new(0.6, rgb(96, 214, 92)), ColorSequenceKeypoint.new(1, rgb(64, 156, 250)) }) }),
	})
	local art = S.tag7Tier(attr("Stufe", 1), attr("Seife", 1))
	text({ Size = UDim2.new(1, -16, 0, 40), Position = UDim2.fromOffset(8, 10), Text = "Tag 7", RandDicke = 3.5, ZIndex = 3, Parent = k })
	local vp = neu("ViewportFrame", { Size = UDim2.new(1, -8, 1, -144), Position = UDim2.fromOffset(4, 52), BackgroundTransparency = 1, Ambient = rgb(210, 210, 210), LightColor = rgb(255, 255, 255), ZIndex = 2, Parent = k })
	local m = TM.bauen(art.id, 1, 1)
	if m then
		m:PivotTo(CFrame.Angles(0, math.rad(-28), 0))
		m.Parent = vp
		local e = m:GetExtentsSize()
		local c = neu("Camera", { FieldOfView = 34, Parent = vp })
		local dist = math.max(e.X, e.Y, e.Z) * 1.75
		c.CFrame = CFrame.lookAt(Vector3.new(dist * 0.32, e.Y * 0.7, -dist), Vector3.new(0, e.Y * 0.48, 0))
		vp.CurrentCamera = c
	end
	text({ Size = UDim2.new(1, -16, 0, 34), Position = UDim2.new(0, 8, 1, -88), Text = art.name, RandDicke = 3, ZIndex = 3, Parent = k })
	text({ Size = UDim2.new(1, -16, 0, 28), Position = UDim2.new(0, 8, 1, -48), Text = "Episch · GROSS", TextColor3 = rgb(255, 240, 130), RandDicke = 3, ZIndex = 3, Parent = k })
	local b = N.knopf({ Name = "Holen", Size = UDim2.fromOffset(820 - x, 64), Position = UDim2.fromOffset(x, 2 * H + L - 64), Text = if bereit then "Tag " .. dran .. " holen" else "", Parent = tagInhalt }, if bereit then F.Gruen else F.Grau)
	if bereit then b.Activated:Connect(function() TagHolen:FireServer() end) else tagUhr = b.Beschriftung end
end
local function tagAuffrischen() if tagFenster.Visible then tagZeichnen() end end
tagFenster:GetPropertyChangedSignal("Visible"):Connect(tagAuffrischen)
bei({ "TagBereit", "TagNr", "Stufe", "Seife", "Einkommen" }, tagAuffrischen)

-- ===== Knoepfe im HUD =====
local leiste = haupt:WaitForChild("SeitenLeiste")
local tagKnopf = N.hudKnopf({ Name = "Belohnung", Size = UDim2.fromOffset(188, 62), Position = UDim2.fromOffset(4, 6), Parent = leiste }, F.Orange, "Geschenk", "Täglich")
tagKnopf.Activated:Connect(function() tagFenster.Visible = not tagFenster.Visible end)
local shopKnopf = N.hudKnopf({ Name = "Shop", Size = UDim2.fromOffset(88, 88), Position = UDim2.fromOffset(4, 82), Parent = leiste }, F.Rot, "Korb", "Shop")
shopKnopf.Activated:Connect(function()
	if shopFenster.Visible then shopFenster.Visible = false else shopOeffnen(1) end
end)
haupt:WaitForChild("HudLinks"):WaitForChild("GeldPlus").Activated:Connect(function() shopOeffnen(4) end)
local function abzeichen() N.abzeichen(tagKnopf, if attr("TagBereit", false) then "!" else nil) end
bei({ "TagBereit" }, abzeichen)
abzeichen()

TagErhalten.OnClientEvent:Connect(function(nr, was)
	local f = neu("Frame", { Size = UDim2.fromOffset(560, 150), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.42), BackgroundTransparency = 1, ZIndex = 60, Parent = gui }, { neu("UIScale", { Scale = 0.3 }) })
	N.flaeche({ Size = UDim2.fromScale(1, 1), Parent = f }, F.Orange, 22, 5)
	U.icon("Geschenk", { Size = UDim2.fromOffset(150, 150), Position = UDim2.fromOffset(-50, -10), Rotation = -8, ZIndex = 3, Parent = f })
	text({ Size = UDim2.new(1, -130, 0, 46), Position = UDim2.fromOffset(110, 18), Text = "Tag " .. nr .. " geholt!", RandDicke = 4, ZIndex = 3, Parent = f })
	text({ Size = UDim2.new(1, -130, 0, 44), Position = UDim2.fromOffset(110, 78), Text = was, TextColor3 = rgb(255, 246, 150), RandDicke = 3.5, ZIndex = 3, Parent = f })
	game:GetService("TweenService"):Create(f.UIScale, TweenInfo.new(0.35, Enum.EasingStyle.Back), { Scale = 1 }):Play()
	task.wait(2.2)
	f:Destroy()
end)

-- ===== Uhren laufender Boosts oben rechts, unter dem Zahnrad =====
do
	local skala = neu("UIScale")
	local box = neu("Frame", { Name = "Boosts", Size = UDim2.fromOffset(150, 210), AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -16, 0, 0), BackgroundTransparency = 1, Parent = gui }, { skala, neu("UIListLayout", { Padding = UDim.new(0, 8), HorizontalAlignment = Enum.HorizontalAlignment.Right, SortOrder = Enum.SortOrder.LayoutOrder }) })
	local cam = workspace.CurrentCamera
	local function platz()
		skala.Scale = N.hudSkala()
		box.Position = UDim2.new(1, -16, 0, 72 + 92 * skala.Scale)
	end
	cam:GetPropertyChangedSignal("ViewportSize"):Connect(platz)
	platz()
	local uhren = {}
	for i, u in { { "BoostGlueck", "Glueckstrank", F.Gruen }, { "BoostTraining", "Trainingstrank", F.Blau }, { "SuperPuster", "SuperBlase", F.Orange }, { "GlueckPuster", "Klee", F.Tuerkis } } do
		local z = neu("Frame", { Size = UDim2.fromOffset(140, 42), BackgroundTransparency = 1, Visible = false, LayoutOrder = i, Parent = box })
		N.flaeche({ Size = UDim2.fromScale(1, 1), Parent = z }, u[3], 14, 3)
		U.icon(u[2], { Size = UDim2.fromOffset(54, 54), Position = UDim2.fromOffset(-10, -9), ZIndex = 3, Parent = z })
		if u[1] == "GlueckPuster" then -- antippen: pausieren oder weiter
			local b = neu("TextButton", { Name = "Schalter", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "", ZIndex = 5, Parent = z })
			b.Activated:Connect(function() PusterSchalten:FireServer() end)
		end
		uhren[u[1]] = { z, text({ Size = UDim2.new(1, -56, 0, 26), Position = UDim2.fromOffset(46, 7), ZIndex = 3, Parent = z }) }
	end
	local function zeigen()
		for name, u in uhren do
			local v = attr(name, 0)
			u[1].Visible = v > 0
			if name == "GlueckPuster" then N.faerben(u[1].Frame, if attr("GlueckPusterAus", false) then F.Grau else F.Tuerkis) end
			u[2].Text = if name == "SuperPuster" then "bereit" elseif name == "GlueckPuster" then (if attr("GlueckPusterAus", false) then "Pause" else v .. "x an") elseif v >= 3600 then string.format("%d:%02d:%02d", v // 3600, v % 3600 // 60, v % 60) else string.format("%d:%02d", v // 60, v % 60)
		end
	end
	bei({ "BoostGlueck", "BoostTraining", "SuperPuster", "GlueckPuster", "GlueckPusterAus" }, zeigen)
	zeigen()
end
task.spawn(function() -- Countdown bis zur naechsten Belohnung
	while true do
		if tagUhr and tagUhr.Parent and tagFenster.Visible then
			local r = 86400 - workspace:GetServerTimeNow() % 86400
			tagUhr.Text = string.format("in %d:%02d:%02d", r // 3600, r % 3600 // 60, r % 60)
		end
		task.wait(0.5)
	end
end)
print("Bubble Safari Shop-Fenster bereit")
