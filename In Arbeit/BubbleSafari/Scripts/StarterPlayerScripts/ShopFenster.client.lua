-- Bubble Safari: Shop, Chancen-Anzeige, taegliche Belohnung und Boost-Uhren (LocalScript in StarterPlayerScripts)
local MPS = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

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
		if attr("SuperPuster", 0) < 1 then -- gibt es nicht mehr zu kaufen: nur zeigen, wer noch welche hat
			SP = { { 0.31, SP[1][2], SP[1][3] }, { 0.54, SP[2][2], SP[2][3] }, { 0.77, SP[3][2], SP[3][3] } }
		end
		text({ Size = UDim2.new(0.27, 0, 0, 24), Position = UDim2.fromOffset(12, 75), Text = b.name, TextXAlignment = LINKS, Parent = chancenInhalt })
		for _, x in SP do text({ Size = UDim2.new(0.17, 0, 0, 22), Position = UDim2.new(x[1], 0, 0, 76), Text = x[2], TextColor3 = x[3], Parent = chancenInhalt }) end
		for i, e in a do
			local t = D.Tiere[e.id]
			local z = N.zeile({ Size = UDim2.new(1, 0, 0, 40), Position = UDim2.fromOffset(0, 106 + (i - 1) * 46), Parent = chancenInhalt }, nil, 10)
			text({ Size = UDim2.new(0.27, 0, 0, 24), Position = UDim2.fromOffset(14, 8), Text = t.name, TextColor3 = D.Seltenheit[t.selten].farbe, TextXAlignment = LINKS, Parent = z })
			for k, w in { e.p, c[i].p, g[e.id], s[e.id] or 0 } do
				if not SP[k] then break end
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

-- ===== Shop (Look nach Finns Bildern in Konzepte/shop-design) =====
local LILA, NAVY, GELB = rgb(134, 24, 240), rgb(24, 38, 104), rgb(255, 214, 20)
local shopFenster, shopInhalt = N.fenster({ gui = gui, name = "Shop", titel = "SHOP", icon = "Tasche2", farbe = LILA, B = 1000, H = 610 })
local shopKopf = shopFenster.Kopf
shopFenster.Koerper.UIGradient.Color = ColorSequence.new(rgb(20, 16, 62), rgb(10, 8, 36))
for _, x in shopFenster.Koerper:GetDescendants() do
	if x:IsA("ImageLabel") then x.ImageTransparency = 0.86 elseif x:IsA("UIStroke") and x.Parent ~= shopFenster.Koerper then x.Color = rgb(84, 52, 190) end
end
neu("ImageLabel", { Name = "Noppen", Size = UDim2.new(1, -10, 1, -14), Position = UDim2.fromOffset(5, 5), BackgroundTransparency = 1, Image = N.KACHEL, ScaleType = Enum.ScaleType.Tile, TileSize = UDim2.fromOffset(38, 38), ImageTransparency = 0.5, ZIndex = 2, Parent = shopKopf }, { N.ecke(14) })
shopKopf.Titel.Size, shopKopf.Titel.Position = UDim2.fromOffset(260, 60), UDim2.fromOffset(88, 4)
local shopSeite = neu("ScrollingFrame", { Name = "Seite", Size = UDim2.fromOffset(980, 470), Position = UDim2.fromOffset(-8, 66), BackgroundTransparency = 1, BorderSizePixel = 0, ScrollBarThickness = 11, ScrollBarImageColor3 = rgb(170, 110, 255), ScrollingDirection = Enum.ScrollingDirection.Y, CanvasSize = UDim2.new(), Parent = shopInhalt })
local preise = {} -- [key] = Preis laut Roblox (kann je Spieler abweichen)
local STRAHLEN = "rbxassetid://71061019935447" -- UI/strahlen.py
local BAND_FARBE = { Gut = rgb(40, 150, 255), Super = rgb(255, 150, 30), Best = WEISS }
local REGENBOGEN = ColorSequence.new({ ColorSequenceKeypoint.new(0, rgb(255, 70, 170)), ColorSequenceKeypoint.new(0.25, rgb(255, 170, 40)), ColorSequenceKeypoint.new(0.5, rgb(80, 220, 70)), ColorSequenceKeypoint.new(0.75, rgb(40, 160, 255)), ColorSequenceKeypoint.new(1, rgb(180, 80, 255)) })
local beschenkt = nil -- Player, fuer den gerade eingekauft wird (nil = fuer mich)
local waehlerZeigen, shopOeffnen

local function kaufKnopf(e, k, props)
	props.Name, props.ZIndex, props.Parent = "Kaufen", 6, k
	local pass = table.find(S.PAESSE, e) ~= nil
	if pass and not beschenkt and S.hat(p, e.key) then
		props.Text = "Gehört dir"
		N.knopfIcon(N.knopf(props, F.Grau), "Haken", math.min(36, props.Size.Y.Offset - 18))
		return
	end
	local a = if pass and beschenkt then S.nachKey["Geschenk" .. e.key] else e
	local gesperrt = e.zufall and (attr("ZufallGesperrt", true) or beschenkt and beschenkt:GetAttribute("ZufallGesperrt") ~= false)
	local zu = gesperrt or a.id == 0
	props.Text = if gesperrt then "Nicht verfügbar" elseif zu then "Bald!" else N.ROBUX .. " " .. (preise[a.key] or a.preis)
	local b = N.knopf(props, if zu then F.Grau elseif beschenkt then F.Orange else rgb(84, 214, 20))
	if beschenkt and not zu then N.knopfIcon(b, "Geschenk2", props.Size.Y.Offset - 12) end
	b.Activated:Connect(function() KaufStarten:FireServer(e.key, if beschenkt then beschenkt.UserId else nil) end)
	return b, zu
end
local function chancenKnopf(k, props)
	props.Name, props.Text, props.ZIndex, props.Parent = "Chancen", "Chancen", 7, k
	N.knopf(props, rgb(20, 130, 255)).Activated:Connect(function() chancenOeffnen(shopFenster) end)
end
-- Karte mit Strahlen, die vom Icon (cx, cy) ausgehen, Icon und Funken
local function grund(e, x, y, w, h, cx, cy, g)
	local k = N.flaeche({ Name = e.key, Size = UDim2.fromOffset(w, h), Position = UDim2.fromOffset(x, y), Parent = shopSeite }, e.farbe, 18, 4)
	k.Innen.Glanz.Visible = false; k.Innen.UIGradient.Color = ColorSequence.new(e.farbe:Lerp(WEISS, 0.05), e.farbe:Lerp(rgb(0, 0, 0), 0.2))
	-- Bildausschnitt so waehlen, dass die Mitte der Strahlen unter dem Icon liegt und die Karte ganz gefuellt ist
	local s = math.max(cx, w - cx, cy, h - cy) / 250
	neu("ImageLabel", { Name = "Strahlen", Size = UDim2.new(1, 0, 1, -5), BackgroundTransparency = 1, Image = STRAHLEN, ImageRectOffset = Vector2.new(256 - cx / s, 256 - cy / s), ImageRectSize = Vector2.new(w / s, h / s), ImageTransparency = 0.7, ZIndex = 1, Parent = k }, { N.ecke(18) })
	neu("Frame", { Name = "Licht", Size = UDim2.new(1, -8, 1, -13), Position = UDim2.fromOffset(4, 4), BackgroundTransparency = 1, ZIndex = 1, Parent = k }, { N.ecke(15), N.rand(2, e.farbe:Lerp(WEISS, 0.35)) })
	U.icon(e.icon, { Name = "Icon", Size = UDim2.fromOffset(g, g), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(cx, cy), ZIndex = 3, Parent = k })
	for i, q in { { -0.47, -0.3, 0.17 }, { 0.46, -0.36, 0.13 }, { 0.44, 0.34, 0.16 } } do
		local f = U.icon("Funke", { Size = UDim2.fromOffset(g * q[3], g * q[3]), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(cx + g * q[1], cy + g * q[2]), ZIndex = 4, Parent = k })
		TweenService:Create(f, TweenInfo.new(0.7 + i * 0.2, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Size = UDim2.fromOffset(g * q[3] * 0.6, g * q[3] * 0.6), ImageTransparency = 0.25 }):Play()
	end
	return k
end
-- Breite Karte (Paesse, Boosts): Bild links, Name, Text und Knopf rechts
local function karte(e, x, y, w, h)
	local klein = w < 400
	local tx = if klein then 140 else 216
	local k = grund(e, x, y, w, h, if klein then 72 else 110, h / 2, if klein then 126 else 184)
	local r = -tx - 14
	text({ Size = UDim2.new(1, r, 0, if klein then 58 else 46), Position = UDim2.fromOffset(tx, if klein then 12 else 24), Text = e.name, TextWrapped = klein, RandDicke = 4, ZIndex = 5, Parent = k })
	text({ Name = "Text", Size = UDim2.new(1, r, 0, if klein then 60 else 56), Position = UDim2.fromOffset(tx, if klein then 74 else 80), Text = e.text, TextWrapped = true, TextScaled = false, TextSize = if klein then 18 else 23, ZIndex = 5, Parent = k })
	kaufKnopf(e, k, { Size = UDim2.new(1, r, 0, if klein then 54 else 60), Position = UDim2.new(0, tx, 1, if klein then -70 else -80) })
	if e.chancen then chancenKnopf(k, { Size = UDim2.fromOffset(112, 38), Position = UDim2.fromOffset(8, 10), Rotation = -7 }) end
end
-- Hohe Karte (Mengen): Band, Bild, Menge, Knopf
local function hoheKarte(e, x, y, w, h)
	local my = h - (if e.chancen then 172 else 136)
	local k = grund(e, x, y, w, h, w / 2, (62 + my) / 2, math.min(w - 26, my - 44))
	if e.band then
		local bw = math.min(w - 8, 236)
		local b = U.icon("Band", { Name = "Band", Size = UDim2.fromOffset(bw, bw * 0.3125), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 4), ImageColor3 = BAND_FARBE[e.band], ZIndex = 5, Parent = k })
		if e.band == "Best" then neu("UIGradient", { Color = REGENBOGEN, Parent = b }) end
		text({ Size = UDim2.fromScale(0.68, 0.38), Position = UDim2.fromScale(0.16, 0.12), Text = S.BAND[e.band], RandDicke = 3, ZIndex = 6, Parent = b })
	end
	local z = beschenkt or p -- Menge richtet sich nach dem, der es bekommt
	local menge = if e.puster then "+" .. e.name elseif e.min then "+$" .. D.format(S.geldMenge(e, z:GetAttribute("Einkommen") or 0)) else "+" .. D.format(select(2, S.staerkePaket(e, z:GetAttribute("Stufe") or 1))) .. " Kraft"
	text({ Name = "Text", Size = UDim2.new(1, -20, 0, 44), Position = UDim2.fromOffset(10, my), Text = menge, TextColor3 = if e.min then rgb(255, 232, 30) else WEISS, RandDicke = 4.5, ZIndex = 5, Parent = k })
	if e.chancen then chancenKnopf(k, { Size = UDim2.fromOffset(130, 34), Position = UDim2.new(0.5, -65, 1, -120) }) end
	kaufKnopf(e, k, { Size = UDim2.new(1, -28, 0, 62), Position = UDim2.new(0, 14, 1, -80) })
end

-- ===== Event-Banner ganz oben (Look: Konzepte/winterkugel/banner.webp). Bild und Tiere werden nur einmal gebaut, Knoepfe und Zaehler bei jedem Zeichnen =====
local events = {} -- { ev, box, unten, uhr, gratis }
local function eventDauer(r)
	if r >= 172800 then return "Endet in " .. r // 86400 .. " Tagen" end
	if r >= 86400 then return "Endet in 1 Tag" end
	return string.format("Endet in %d:%02d:%02d", r // 3600, r % 3600 // 60, r % 60)
end
local function eventBauen(ev)
	local box = neu("Frame", { Name = ev.id, Size = UDim2.fromOffset(948, 474), BackgroundTransparency = 1 })
	neu("ImageLabel", { Name = "Banner", Size = UDim2.fromOffset(948, 310), BackgroundTransparency = 1, Image = ev.bild.Banner, Parent = box })
	local kugel = neu("ImageLabel", { Name = "Kugel", Size = UDim2.fromOffset(220, 202), AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromOffset(130, 292), BackgroundTransparency = 1, Image = ev.bild.Kugel, ZIndex = 3, Rotation = -2, Parent = box })
	TweenService:Create(kugel, TweenInfo.new(1.4, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Rotation = 2 }):Play()
	local titel = text({ Name = "Titel", Size = UDim2.fromOffset(330, 60), Position = UDim2.fromOffset(244, 48), Text = ev.name, RandDicke = 5, ZIndex = 4, Parent = box })
	neu("UIGradient", { Rotation = 90, Color = ColorSequence.new(rgb(255, 226, 70), rgb(255, 146, 20)), Parent = titel })
	neu("ImageLabel", { Size = UDim2.fromOffset(44, 44), Position = UDim2.fromOffset(588, 44), BackgroundTransparency = 1, Image = ev.bild.Wecker, ZIndex = 4, Parent = box })
	local uhr = text({ Name = "Uhr", Size = UDim2.fromOffset(152, 28), Position = UDim2.fromOffset(638, 53), Text = "", TextXAlignment = LINKS, RandDicke = 3, ZIndex = 4, Parent = box })
	local breiten, x = { 90, 97, 105, 114, 124, 142 }, 250
	for i, t in S.eventTiere(ev) do
		local w, bunt = breiten[i], i == #breiten
		local h = math.floor(w * (if bunt then 280 / 244 else 280 / 231))
		local r = neu("ImageLabel", { Name = t.id, Size = UDim2.fromOffset(w, h), Position = UDim2.fromOffset(x, 274 - h), BackgroundTransparency = 1, Image = if bunt then ev.bild.RahmenBunt else ev.bild.Rahmen, ZIndex = 3, Parent = box })
		x += w + 2
		local vp = neu("ViewportFrame", { Size = UDim2.new(1, -10, 1, -20), Position = UDim2.fromOffset(5, 8), BackgroundTransparency = 1, Ambient = rgb(200, 200, 205), LightColor = WEISS, ZIndex = 2, Parent = r })
		local m = TM.bauen(t.id, 1, 1)
		if m then
			m:PivotTo(CFrame.Angles(0, math.rad(-32), 0))
			m.Parent = vp
			local e = m:GetExtentsSize()
			local c = neu("Camera", { FieldOfView = 30, Parent = vp })
			local dist = math.max(e.X, e.Y, e.Z) * 1.95
			c.CFrame = CFrame.lookAt(Vector3.new(0, e.Y * 0.75, -dist), Vector3.new(0, e.Y * 0.46, 0))
			vp.CurrentCamera = c
		end
		local pille = neu("Frame", { Name = "Verdienst", Size = UDim2.fromOffset(w - 8, 28), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, 0), BackgroundColor3 = if bunt then WEISS else rgb(20, 16, 40), ZIndex = 4, Parent = r }, { N.ecke(12), N.rand(3) })
		if bunt then neu("UIGradient", { Color = REGENBOGEN, Parent = pille }) end
		U.icon("Geld1x", { Size = UDim2.fromOffset(34, 34), Position = UDim2.fromOffset(0, -4), ZIndex = 5, Parent = pille })
		text({ Size = UDim2.new(1, -38, 0, 22), Position = UDim2.fromOffset(33, 3), Text = math.floor(t.anteil * 100 + 0.5) .. "%", ZIndex = 5, Parent = pille })
		text({ Name = "Chance", Size = UDim2.new(1, -14, 0, 28), Position = UDim2.new(0, 7, 1, -36), Text = math.floor(t.chance * 100 + 0.5) .. "%", TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = if i >= 5 then rgb(255, 206, 40) else WEISS, RandDicke = 3.5, ZIndex = 5, Parent = r })
	end
	text({ Size = UDim2.fromOffset(676, 20), Position = UDim2.fromOffset(250, 279), Text = "Oben: Verdienst, gemessen an deinem besten normalen Tier  ·  Unten: Chance je Kugel", ZIndex = 4, RandDicke = 2, Parent = box })
	return { ev = ev, box = box, uhr = uhr, unten = neu("Frame", { Name = "Unten", Size = UDim2.fromOffset(948, 156), Position = UDim2.fromOffset(0, 318), BackgroundTransparency = 1, Parent = box }) }
end
local function eventZeichnen(z)
	local ev, u = z.ev, z.unten
	leeren(u)
	z.gratis = nil
	local rest, hat = S.eventRest(ev), attr("Kugel_" .. ev.id, 0)
	z.uhr.Text = if rest > 0 then eventDauer(rest) else "Vorbei"
	for i, k in ev.pakete do
		local e = S.nachKey[ev.id .. k[1]]
		local b, zu = kaufKnopf(e, u, { Size = UDim2.fromOffset(228, 80), Position = UDim2.fromOffset((i - 1) * 240, 0) })
		b.Name = e.key
		if rest <= 0 then b.Text, b.BackgroundColor3 = "Vorbei", F.Grau end
		if i == 1 and rest > 0 and not zu then b.Bild.Innen.UIGradient.Color, b.Bild.Innen.UIGradient.Rotation = REGENBOGEN, 0 end
		local l = b.Beschriftung
		l.Size, l.Position = UDim2.new(1, l.Size.X.Offset, 0, 36), UDim2.new(0, l.Position.X.Offset, 0, 5)
		text({ Name = "Menge", Size = UDim2.new(1, l.Size.X.Offset, 0, 26), Position = UDim2.new(0, l.Position.X.Offset, 0, 43), Text = e.name, RandDicke = 3, ZIndex = 5, Parent = b })
	end
	local reihe = N.zeile({ Name = "Meine", Size = UDim2.fromOffset(948, 62), Position = UDim2.fromOffset(0, 92), Parent = u }, rgb(30, 74, 170), 16)
	neu("ImageLabel", { Size = UDim2.fromOffset(58, 54), Position = UDim2.fromOffset(10, 4), BackgroundTransparency = 1, Image = ev.bild.Kugel, ZIndex = 3, Parent = reihe })
	text({ Size = UDim2.fromOffset(290, 34), Position = UDim2.fromOffset(78, 14), Text = "Deine Kugeln: " .. hat, TextXAlignment = LINKS, RandDicke = 3, ZIndex = 3, Parent = reihe })
	local auf = N.knopf({ Name = "Oeffnen", Size = UDim2.fromOffset(250, 52), Position = UDim2.fromOffset(384, 5), Text = "Öffnen!", ZIndex = 4, Parent = reihe }, if hat > 0 then F.Orange else F.Grau)
	auf.Activated:Connect(function()
		if attr("Kugel_" .. ev.id, 0) < 1 or not shopFenster.Visible then return end
		shopFenster.Visible = false
		if haupt.KugelOeffnen:Invoke(ev.id) and attr("Kugel_" .. ev.id, 0) > 0 and not N.istOffen() then shopOeffnen(0) end -- noch welche da: gleich weiter
	end)
	if rest > 0 then
		local bereit = attr("KugelGratis_" .. ev.id, false)
		local g = N.knopf({ Name = "Gratis", Size = UDim2.fromOffset(290, 52), Position = UDim2.fromOffset(648, 5), Text = if bereit then "Gratis-Kugel holen" else "Gratis in …", ZIndex = 4, Parent = reihe }, if bereit then F.Gruen else F.Grau)
		if bereit then g.Activated:Connect(function() Remotes.KugelGratis:FireServer(ev.id) end) else z.gratis = g.Beschriftung end
	end
end

local SEITEN = { "Pässe", "Boosts", "Glück", "Geld", "Stärke" }
local TITEL = { "Pässe", "Boosts", "Glücks-Puster", "Geld", "Stärke" }
local reiter, abschnittY = {}, {}
local function shopZeichnen() -- alle Abschnitte untereinander zum Scrollen; die Reiter springen hin
	for _, z in events do z.box.Parent = nil end -- behalten, nicht neu bauen
	leeren(shopSeite)
	local X, B, L, hB, hH = 8, 948, 14, 223, 392
	local y = 0
	for i, ev in S.EVENTS do
		if S.eventRest(ev) <= 0 and attr("Kugel_" .. ev.id, 0) < 1 then continue end
		events[i] = events[i] or eventBauen(ev)
		events[i].box.Position, events[i].box.Parent = UDim2.fromOffset(X, y), shopSeite
		eventZeichnen(events[i])
		y += 474 + 20
	end
	local fuer = if beschenkt then beschenkt.DisplayName else nil
	for s, seite in SEITEN do
		abschnittY[s] = y
		text({ Size = UDim2.fromOffset(B, 44), Position = UDim2.fromOffset(X, y + 2), Text = TITEL[s], RandDicke = 4.5, Parent = shopSeite })
		y += 54
		local hinweis
		if s == 3 then
			local rest = attr("GlueckPuster", 0)
			hinweis = "x" .. S.PUSTER_FAKTOR .. " Chance auf die 2 seltensten Tiere pro Wurf" .. (if rest > 0 and not fuer then "  ·  Du hast noch " .. rest else "")
		elseif s == 5 then -- passt sich der Staerke an
			local z = beschenkt or p
			local kraft = D.pustkraft(z:GetAttribute("Stufe") or 1)
			local amEnde = D.weiteBei(kraft, z:GetAttribute("Seife") or 1) >= D.TAL_ENDE - 30
			hinweis = (if fuer then "Pustkraft von " .. fuer else "Deine Pustkraft") .. ": " .. D.format(kraft) .. "  ·  " .. (if amEnde then "Reicht schon bis in die letzte Welt!" else "Ein Rebirth setzt sie zurück.")
		end
		if hinweis then
			text({ Name = "Hinweis", Size = UDim2.fromOffset(B, 25), Position = UDim2.fromOffset(X, y - 4), Text = hinweis, Parent = shopSeite })
			y += 30
		end
		local liste = {}
		for _, e in if s == 1 then S.PAESSE else S.ARTIKEL do if s == 1 or e.seite == seite then table.insert(liste, e) end end
		if s <= 2 then -- drei je Zeile; bei den Paessen stehen die ersten zwei gross darueber
			local gross = if s == 1 then 2 else 0
			local gw, kw = (B - L) / 2, (B - 2 * L) / 3
			for i = 1, gross do karte(liste[i], X + (i - 1) * (gw + L), y, gw, hB) end
			if gross > 0 then y += hB + L end
			for i = gross + 1, #liste do karte(liste[i], X + (i - gross - 1) * (kw + L), y, kw, hB) end
			y += hB
		else
			local w = (B - (#liste - 1) * L) / #liste
			for i, e in liste do hoheKarte(e, X + (i - 1) * (w + L), y, w, hH) end
			y += hH
		end
		y += 26
	end
	shopSeite.CanvasSize = UDim2.fromOffset(0, y - 14)
end
local function reiterFaerben() -- der Reiter folgt dem Scrollen
	local pos = shopSeite.CanvasPosition.Y / shopFenster.Skala.Scale
	local akt = 1
	for s, y in abschnittY do if y <= pos + 150 then akt = math.max(akt, s) end end
	for k, b in reiter do
		b.BackgroundColor3 = if k == akt then LILA else NAVY
		b.Strich.Visible = k == akt
	end
end
local function shopAuffrischen() if shopFenster.Visible then shopZeichnen() end end
local function shopTab(i, sofort)
	waehlerZeigen(false)
	if i > 0 and not abschnittY[i] then return end -- 0 = ganz oben, beim Event
	local ziel = Vector2.new(0, math.min(abschnittY[i] or 0, shopSeite.CanvasSize.Y.Offset - 470) * shopFenster.Skala.Scale)
	if sofort then shopSeite.CanvasPosition = ziel else TweenService:Create(shopSeite, TweenInfo.new(0.3, Enum.EasingStyle.Quad), { CanvasPosition = ziel }):Play() end
	reiterFaerben()
end
for i, t in SEITEN do
	reiter[i] = N.knopf({ Name = "Reiter" .. i, Size = UDim2.new(1 / #SEITEN, -10, 0, 56), Position = UDim2.new((i - 1) / #SEITEN, 5, 0, 0), Text = t, Parent = shopInhalt }, NAVY)
	neu("Frame", { Name = "Strich", Size = UDim2.new(1, -16, 0, 7), Position = UDim2.new(0, 8, 1, -9), BackgroundColor3 = GELB, BorderSizePixel = 0, Visible = false, ZIndex = 5, Parent = reiter[i] }, { N.ecke(4) })
	reiter[i].Activated:Connect(function() shopTab(i) end)
end

shopSeite:GetPropertyChangedSignal("CanvasPosition"):Connect(reiterFaerben)

-- Verschenken: Spieler auf diesem Server auswaehlen, danach gelten alle Kaufknoepfe fuer ihn
local schenkKnopf = N.knopf({ Name = "Verschenken", Size = UDim2.fromOffset(264, 54), Position = UDim2.new(1, -346, 0, 8), Text = "Verschenken", ZIndex = 5, Parent = shopKopf }, F.Orange)
N.knopfIcon(schenkKnopf, "Geschenk2", 46)
local waehler = neu("Frame", { Name = "Waehler", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false, Parent = shopInhalt })
text({ Size = UDim2.new(1, 0, 0, 44), Position = UDim2.fromOffset(0, 4), Text = "Wen möchtest du beschenken?", RandDicke = 4, Parent = waehler })
local waehlerListe = neu("ScrollingFrame", { Name = "Liste", Size = UDim2.new(1, 0, 1, -140), Position = UDim2.fromOffset(0, 62), BackgroundTransparency = 1, BorderSizePixel = 0, ScrollBarThickness = 10, CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, Parent = waehler }, {
	neu("UIPadding", { PaddingTop = UDim.new(0, 6), PaddingLeft = UDim.new(0, 6), PaddingRight = UDim.new(0, 14) }),
	neu("UIGridLayout", { CellSize = UDim2.fromOffset(302, 100), CellPadding = UDim2.fromOffset(14, 14), HorizontalAlignment = Enum.HorizontalAlignment.Center }),
})
local niemand = text({ Name = "Niemand", Size = UDim2.new(1, -80, 0, 70), Position = UDim2.fromOffset(40, 190), Text = "Gerade ist niemand sonst auf diesem Server.\nLade Freunde ein!", TextWrapped = true, Parent = waehler })
local function schenkenAn(x)
	beschenkt = x
	schenkKnopf.Text = if x then "Für " .. x.DisplayName else "Verschenken"
	N.faerben(schenkKnopf.Bild, if x then rgb(240, 60, 170) else F.Orange)
	waehlerZeigen(false)
	shopAuffrischen()
end
waehlerZeigen = function(an)
	waehler.Visible = an
	shopSeite.Visible = not an
	for _, b in reiter do b.Visible = not an end
	if not an then return end
	leeren(waehlerListe)
	local n = 0
	for _, x in Players:GetPlayers() do
		if x == p and not game:GetService("RunService"):IsStudio() then continue end -- sich selbst nur zum Testen in Studio
		n += 1
		local b = N.knopf({ Name = x.Name, Text = x.DisplayName, Parent = waehlerListe }, if x == beschenkt then rgb(240, 60, 170) else NAVY)
		neu("ImageLabel", { Size = UDim2.fromOffset(78, 78), Position = UDim2.fromOffset(10, 8), BackgroundColor3 = LILA, Image = "rbxthumb://type=AvatarHeadShot&id=" .. x.UserId .. "&w=150&h=150", ZIndex = 4, Parent = b }, { N.ecke(39), N.rand(3) })
		b.Beschriftung:SetAttribute("Roh", true) -- Spielername: nie uebersetzen
		b.Beschriftung.Size, b.Beschriftung.Position = UDim2.new(1, -112, 0, 32), UDim2.fromOffset(100, 31)
		b.Activated:Connect(function() schenkenAn(x) end)
	end
	niemand.Visible = n == 0
end
N.knopf({ Name = "Zurueck", Size = UDim2.fromOffset(300, 58), Position = UDim2.new(0.5, -150, 1, -66), Text = "Für mich kaufen", Parent = waehler }, rgb(84, 214, 20)).Activated:Connect(function() schenkenAn(nil) end)
schenkKnopf.Activated:Connect(function() waehlerZeigen(not waehler.Visible) end)
Players.PlayerRemoving:Connect(function(x) if x == beschenkt then schenkenAn(nil) elseif waehler.Visible then task.defer(waehlerZeigen, true) end end)
Players.PlayerAdded:Connect(function() if waehler.Visible then waehlerZeigen(true) end end)

shopFenster:GetPropertyChangedSignal("Visible"):Connect(shopAuffrischen)
do
	local a = { "ZufallGesperrt", "SuperPuster", "GlueckPuster", "Einkommen", "Stufe", "Seife" }
	for _, e in S.PAESSE do table.insert(a, "Pass_" .. e.key) end
	for _, ev in S.EVENTS do table.insert(a, "Kugel_" .. ev.id) table.insert(a, "KugelGratis_" .. ev.id) end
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
function shopOeffnen(seite)
	schenkenAn(nil) -- immer erst einmal fuer mich
	shopFenster.Visible = true
	task.wait(0.28) -- Fenster springt auf (Skala aendert sich), erst dann ist die Scroll-Position richtig
	shopTab(seite, true)
end
neu("BindableEvent", { Name = "ShopOeffnen", Parent = gui }).Event:Connect(function(seite) shopOeffnen(seite) end) -- Event-Platz: Pfotenfeld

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
	text({ Size = UDim2.new(1, -16, 0, 28), Position = UDim2.new(0, 8, 1, -48), Text = D.Seltenheit[art.selten].name .. " · GROSS", TextColor3 = rgb(255, 240, 130), RandDicke = 3, ZIndex = 3, Parent = k })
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
local shopKnopf = N.hudKnopf({ Name = "Shop", Size = UDim2.fromOffset(88, 88), Position = UDim2.fromOffset(4, 82), Parent = leiste }, F.Rot, "Tasche2", "Shop")
shopKnopf.Activated:Connect(function()
	if shopFenster.Visible then shopFenster.Visible = false else shopOeffnen(0) end
end)
do -- "!" am Shop, solange eine Gratis-Kugel wartet
	local function zeigen()
		local an = false
		for _, ev in S.EVENTS do an = an or attr("KugelGratis_" .. ev.id, false) end
		N.abzeichen(shopKnopf, if an then "!" else nil)
	end
	for _, ev in S.EVENTS do bei({ "KugelGratis_" .. ev.id }, zeigen) end
	zeigen()
end
haupt:WaitForChild("HudLinks"):WaitForChild("GeldPlus").Activated:Connect(function() shopOeffnen(4) end)
local function abzeichen() N.abzeichen(tagKnopf, if attr("TagBereit", false) then "!" else nil) end
bei({ "TagBereit" }, abzeichen)
abzeichen()

local function erhalten(icon, titel, was)
	local f = neu("Frame", { Size = UDim2.fromOffset(560, 150), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.42), BackgroundTransparency = 1, ZIndex = 60, Parent = gui }, { neu("UIScale", { Scale = 0.3 }) })
	N.flaeche({ Size = UDim2.fromScale(1, 1), Parent = f }, F.Orange, 22, 5)
	U.icon(icon, { Size = UDim2.fromOffset(150, 150), Position = UDim2.fromOffset(-50, -10), Rotation = -8, ZIndex = 3, Parent = f })
	text({ Size = UDim2.new(1, -130, 0, 46), Position = UDim2.fromOffset(110, 18), Text = titel, RandDicke = 4, ZIndex = 3, Parent = f })
	text({ Size = UDim2.new(1, -130, 0, 44), Position = UDim2.fromOffset(110, 78), Text = was, TextColor3 = rgb(255, 246, 150), RandDicke = 3.5, ZIndex = 3, Parent = f })
	TweenService:Create(f.UIScale, TweenInfo.new(0.35, Enum.EasingStyle.Back), { Scale = 1 }):Play()
	task.wait(2.6)
	f:Destroy()
end
TagErhalten.OnClientEvent:Connect(function(nr, was) erhalten("Geschenk", "Tag " .. nr .. " geholt!", was) end)
Remotes:WaitForChild("GeschenkErhalten").OnClientEvent:Connect(function(von, was) erhalten("Geschenk2", if von then "Geschenk von " .. von .. "!" else "Du hast ein Geschenk!", was) end)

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
		if shopFenster.Visible then
			for _, z in events do
				local e = S.eventRest(z.ev)
				if e > 0 then z.uhr.Text = eventDauer(e) end
				if z.gratis and z.gratis.Parent then
					local r = 86400 - workspace:GetServerTimeNow() % 86400
					z.gratis.Text = string.format("Gratis in %d:%02d:%02d", r // 3600, r % 3600 // 60, r % 60)
				end
			end
		end
		if tagUhr and tagUhr.Parent and tagFenster.Visible then
			local r = 86400 - workspace:GetServerTimeNow() % 86400
			tagUhr.Text = string.format("in %d:%02d:%02d", r // 3600, r % 3600 // 60, r % 60)
		end
		task.wait(0.5)
	end
end)
print("Bubble Safari Shop-Fenster bereit")
