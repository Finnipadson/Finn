-- Bubble Safari: Oberflaeche im neuen Look (ModuleScript in ReplicatedStorage, nur Client)
-- Dunkle Fenster mit Noppen-Raster, bunte glaenzende Kopfzeile, grosses Icon oben links, dicke dunkle Kontur, Blasen + Pfoten als Deko.
-- N.fenster{...} -> Rahmen, Inhalt | N.knopf(props, farbe) | N.flaeche(props, farbe, ecke, kontur) | N.zeile | N.liste | N.tabs | N.hudKnopf
-- Immer nur ein Fenster offen: wird eins sichtbar, gehen alle anderen zu.
local TweenService = game:GetService("TweenService")
local U = require(script.Parent:WaitForChild("UIStil"))
local N = {}

local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end
local WEISS, SCHWARZ = rgb(255, 255, 255), rgb(0, 0, 0)
N.FONT = Enum.Font.FredokaOne
N.DUNKEL = rgb(20, 20, 38) -- Konturen, Textrand
N.KOERPER = rgb(58, 70, 106)
N.ZEILE = rgb(78, 94, 138)
N.MATT = rgb(188, 202, 232) -- Nebentext
N.KACHEL = "rbxassetid://106328352262655"
N.ROBUX = utf8.char(0xE002)
N.FARBE = {
	Rot = rgb(238, 58, 70), Orange = rgb(255, 146, 36), Lila = rgb(156, 82, 238), Gruen = rgb(86, 204, 54), Blau = rgb(46, 144, 244),
	Tuerkis = rgb(26, 188, 196), Grau = rgb(128, 138, 166), Gold = rgb(255, 190, 40), Rosa = rgb(244, 92, 170),
}
N.SELTEN = { -- Kartenfarben je Seltenheit
	Gewoehnlich = rgb(122, 136, 168), Ungewoehnlich = rgb(72, 176, 74), Selten = rgb(48, 132, 236),
	Episch = rgb(150, 76, 230), Legendaer = rgb(246, 166, 30), Mythisch = rgb(240, 74, 156),
	Kosmisch = rgb(70, 52, 190), Geheim = rgb(44, 46, 58), Ewig = rgb(18, 186, 176), Goettlich = rgb(255, 214, 90),
}
N.SELTEN_VERLAUF = { -- laufender Farbverlauf der Pille bei der Enthuellung (Anfang = Ende, damit er endlos wirkt)
	Mythisch = { rgb(255, 90, 170), rgb(150, 110, 255), rgb(80, 200, 255), rgb(255, 90, 170) },
	Kosmisch = { rgb(60, 40, 180), rgb(130, 80, 255), rgb(40, 90, 220), rgb(60, 40, 180) },
	Geheim = { rgb(24, 25, 34), rgb(92, 96, 116), rgb(40, 42, 54), rgb(24, 25, 34) },
	Ewig = { rgb(16, 170, 170), rgb(90, 245, 215), rgb(40, 150, 230), rgb(16, 170, 170) },
	Goettlich = { rgb(255, 196, 60), rgb(255, 246, 205), rgb(255, 222, 120), rgb(255, 196, 60) },
}

function N.neu(klasse, props, kinder)
	local o = Instance.new(klasse)
	for k, v in props or {} do
		if k ~= "Parent" then o[k] = v end
	end
	for _, k in kinder or {} do k.Parent = o end
	if props and props.Parent then o.Parent = props.Parent end
	return o
end
local neu = N.neu
function N.ecke(r) return neu("UICorner", { CornerRadius = UDim.new(0, r or 12) }) end
function N.rand(dicke, farbe) return neu("UIStroke", { Thickness = dicke or 3, Color = farbe or N.DUNKEL, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }) end
function N.text(props)
	props.BackgroundTransparency = props.BackgroundTransparency or 1
	props.Font = N.FONT
	props.TextScaled = if props.TextScaled == nil then true else props.TextScaled
	props.TextColor3 = props.TextColor3 or WEISS
	local rd = props.RandDicke
	props.RandDicke = nil
	local t = neu("TextLabel", props)
	if rd ~= 0 then neu("UIStroke", { Thickness = rd or 2.5, Color = N.DUNKEL, Parent = t }) end
	return t
end
function N.druckEffekt(b)
	local sc = neu("UIScale", { Name = "Druck", Parent = b })
	local function zu(z, zeit, stil) TweenService:Create(sc, TweenInfo.new(zeit, stil or Enum.EasingStyle.Quad), { Scale = z }):Play() end
	b.MouseEnter:Connect(function() zu(1.04, 0.1) end)
	-- Druecken: Flaeche rutscht nach unten. Nie kleiner als 1, sonst liegt der Zeiger am Rand daneben und der Klick geht verloren.
	local function tief(y)
		local innen = b:FindFirstChild("Innen")
		if innen then innen.Position = UDim2.fromOffset(0, y) end
	end
	b.MouseButton1Down:Connect(function() zu(1, 0.06) tief(4) end)
	b.MouseButton1Up:Connect(function() zu(1, 0.14, Enum.EasingStyle.Back) tief(0) end)
	b.MouseLeave:Connect(function() zu(1, 0.12) tief(0) end)
end

local function hell(f, a) return f:Lerp(WEISS, a) end
local function dunkel(f, a) return f:Lerp(SCHWARZ, a) end
local function verlauf(f) return ColorSequence.new(hell(f, 0.22), dunkel(f, 0.1)) end

-- Glaenzende Flaeche: dunkle Kontur, dunklere Unterkante, Verlauf, Glanzstreifen oben
function N.flaeche(props, farbe, r, kontur)
	r = r or 12
	props.BackgroundColor3 = dunkel(farbe, 0.34)
	props.BorderSizePixel = 0
	local f = neu("Frame", props, { N.ecke(r), N.rand(kontur or 3) })
	local innen = neu("Frame", { Name = "Innen", Size = UDim2.new(1, 0, 1, -5), BackgroundColor3 = WEISS, BorderSizePixel = 0, ZIndex = 0, Parent = f }, { N.ecke(r), neu("UIGradient", { Rotation = 90, Color = verlauf(farbe) }) })
	neu("Frame", { Name = "Glanz", Size = UDim2.new(1, -10, 0.42, 0), Position = UDim2.fromOffset(5, 4), BackgroundColor3 = WEISS, BackgroundTransparency = 0.8, BorderSizePixel = 0, Parent = innen }, { N.ecke(math.max(3, r - 4)) })
	return f
end
-- Tierkarte in der Farbe ihrer Seltenheit; Kosmisch, Geheim und Goettlich bekommen dazu ein eigenes Muster
function N.seltenKarte(props, selten, r, kontur)
	local f = N.flaeche(props, N.SELTEN[selten], r, kontur)
	if selten == "Kosmisch" then
		f.Innen.UIGradient.Color = ColorSequence.new(rgb(104, 74, 236), rgb(30, 18, 96))
		for i = 1, 9 do -- kleine Sterne
			neu("Frame", { Name = "Stern", Size = UDim2.fromOffset(2 + i % 3, 2 + i % 3), Position = UDim2.fromScale(0.08 + (i * 0.618) % 0.84, 0.1 + (i * 0.377) % 0.62), BackgroundColor3 = WEISS, BackgroundTransparency = 0.15 + 0.12 * (i % 4), BorderSizePixel = 0, Parent = f.Innen }, { N.ecke(3) })
		end
	elseif selten == "Geheim" then
		f.Innen.UIGradient.Color = ColorSequence.new(rgb(66, 69, 86), rgb(14, 14, 20))
		f:FindFirstChildOfClass("UIStroke").Color = rgb(235, 238, 250)
	elseif selten == "Goettlich" then
		f.Innen.UIGradient.Color = ColorSequence.new(rgb(255, 249, 218), rgb(255, 196, 62))
	end
	return f
end
function N.faerben(f, farbe)
	f.BackgroundColor3 = dunkel(farbe, 0.34)
	f.Innen.UIGradient.Color = verlauf(farbe)
end
-- Matte Zeile/Karte im Fenster
function N.zeile(props, farbe, r)
	farbe = farbe or N.ZEILE
	props.BackgroundColor3 = WEISS
	props.BorderSizePixel = 0
	return neu("Frame", props, { N.ecke(r or 14), N.rand(3), neu("UIGradient", { Rotation = 90, Color = ColorSequence.new(hell(farbe, 0.06), dunkel(farbe, 0.16)) }) })
end

-- Knopf: Text und BackgroundColor3 lassen sich spaeter einfach setzen
function N.knopf(props, farbe)
	local txt, tf = props.Text or "", props.TextColor3
	props.Text, props.TextColor3 = "", nil
	props.BackgroundTransparency = 1
	props.BackgroundColor3 = farbe or N.FARBE.Blau
	props.AutoButtonColor = false
	local b = neu("TextButton", props)
	local bild = N.flaeche({ Name = "Bild", Size = UDim2.fromScale(1, 1), ZIndex = 1, Parent = b }, b.BackgroundColor3, 12)
	local l = N.text({ Name = "Beschriftung", Size = UDim2.new(1, -18, 0.58, 0), Position = UDim2.new(0, 9, 0.17, 0), Text = txt, TextColor3 = tf, ZIndex = 3, Parent = b })
	b:GetPropertyChangedSignal("Text"):Connect(function()
		if b.Text ~= "" then l.Text = b.Text; b.Text = "" end
	end)
	b:GetPropertyChangedSignal("BackgroundColor3"):Connect(function() N.faerben(bild, b.BackgroundColor3) end)
	N.druckEffekt(b)
	return b
end
-- Icon links in den Knopf setzen, Beschriftung rueckt nach rechts
function N.knopfIcon(b, icon, g, links)
	links = links or 12
	local l = b:FindFirstChild("Beschriftung")
	l.Position = UDim2.new(0, links + g + 6, 0.17, 0)
	l.Size = UDim2.new(1, -(links + g + 18), 0.58, 0)
	return U.icon(icon, { Size = UDim2.fromOffset(g, g), AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, links, 0.5, -2), ZIndex = 4, Parent = b })
end
function N.schliessKnopf(parent, props)
	props.Parent = parent
	local b = N.knopf(props, N.FARBE.Rot)
	U.icon("Schliessen", { Size = UDim2.fromScale(0.62, 0.62), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.5, -2), ZIndex = 4, Parent = b })
	return b
end
-- Rotes Abzeichen oben rechts ("!" oder Zahl); text = nil blendet aus
function N.abzeichen(b, t)
	local a = b:FindFirstChild("Abzeichen")
	if not t then
		if a then a:Destroy() end
		return
	end
	if not a then
		a = neu("Frame", { Name = "Abzeichen", Size = UDim2.fromOffset(32, 32), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(1, -4, 0, 3), BackgroundColor3 = N.FARBE.Rot, ZIndex = 8, Parent = b }, { N.ecke(16), N.rand(3) })
		N.text({ Name = "T", Size = UDim2.fromScale(1, 0.76), Position = UDim2.fromScale(0, 0.12), RandDicke = 2, Parent = a })
		TweenService:Create(a, TweenInfo.new(0.5, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Size = UDim2.fromOffset(36, 36) }):Play()
	end
	a.T.Text = t
end

-- Quadratischer oder breiter HUD-Knopf mit Icon + Beschriftung
function N.hudKnopf(props, farbe, icon, t)
	props.Text, props.BackgroundTransparency, props.AutoButtonColor = "", 1, false
	local b = neu("TextButton", props)
	N.flaeche({ Name = "Bild", Size = UDim2.fromScale(1, 1), ZIndex = 1, Parent = b }, farbe, 16, 4)
	local g = props.Size
	if g.X.Offset > g.Y.Offset * 1.4 then
		U.icon(icon, { Size = UDim2.fromOffset(g.Y.Offset + 14, g.Y.Offset + 14), AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, -4, 0.5, -5), ZIndex = 3, Parent = b })
		N.text({ Size = UDim2.new(1, -g.Y.Offset - 24, 0.56, 0), Position = UDim2.new(0, g.Y.Offset + 12, 0.18, 0), Text = t, RandDicke = 3, ZIndex = 4, Parent = b })
	else
		U.icon(icon, { Size = UDim2.fromScale(0.8, 0.8), AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, -1), ZIndex = 3, Parent = b })
		N.text({ Size = UDim2.new(1, 0, 0.3, 0), Position = UDim2.fromScale(0, 0.64), Text = t, RandDicke = 3, ZIndex = 4, Parent = b })
	end
	N.druckEffekt(b)
	return b
end

-- ===== Fenster =====
local offen = {} -- alle Fenster
function N.alleZu(ausser)
	for f in offen do
		if f ~= ausser then f.Visible = false end
	end
end
function N.istOffen()
	for f in offen do
		if f.Visible then return true end
	end
	return false
end
-- Groesse der HUD-Knoepfe je nach Bildschirm (hoch und breit)
function N.hudSkala()
	local v = workspace.CurrentCamera.ViewportSize
	local kleinste = math.clamp((v.Y * 0.59 - 14) / 341, 0.4, 0.6) -- flache Handys: Knoepfe links (Mitte bei 0,41) und Pustkraft unten duerfen sich nicht ueberlappen
	return math.clamp(math.min(v.Y / 850, v.X / 1100), kleinste, 1.4)
end
local DEKO = { -- x, y (Anteil), Groesse, Icon, Drehung, vor dem Fenster?
	{ 0, 0.42, 50, "Blase", 0, false }, { 1, 0.3, 64, "Blase", 0, false }, { 0.995, 0.86, 42, "Pfote", 24, false },
	{ 0.01, 0.9, 40, "Pfote", -22, false }, { 0.36, 1.005, 36, "Blase", 0, false }, { 0.72, 1, 46, "Blase", 0, true },
}
-- o = { gui, name, titel, icon, farbe, B, H }
function N.fenster(o)
	local B, H = o.B, o.H
	local cam = workspace.CurrentCamera
	local f = neu("Frame", { Name = o.name, Size = UDim2.fromOffset(B, H), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.49), BackgroundTransparency = 1, Visible = false, ZIndex = 20, Parent = o.gui })
	local skala = neu("UIScale", { Name = "Skala", Parent = f })
	local ziel = 1
	local function skalieren()
		local v = cam.ViewportSize
		ziel = math.clamp(math.min(v.X * 0.7 / (B + 60), v.Y * 0.72 / (H + 60)), 0.3, 1.6)
		skala.Scale = ziel
	end
	cam:GetPropertyChangedSignal("ViewportSize"):Connect(skalieren)
	skalieren()
	for i, d in DEKO do
		local x = U.icon(d[4], { Size = UDim2.fromOffset(d[3], d[3]), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(d[1], d[2]), Rotation = d[5], ZIndex = if d[6] then 6 else 0, Parent = f })
		TweenService:Create(x, TweenInfo.new(1.6 + i * 0.23, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Position = UDim2.new(d[1], 0, d[2], -12), Rotation = d[5] + 12 }):Play()
	end
	-- Koerper mit Noppen-Raster (faengt Klicks ab, damit nichts dahinter reagiert)
	local koerper = neu("Frame", { Name = "Koerper", Size = UDim2.fromScale(1, 1), BackgroundColor3 = WEISS, BorderSizePixel = 0, Active = true, ZIndex = 1, Parent = f }, { N.ecke(20), N.rand(5), neu("UIGradient", { Rotation = 90, Color = ColorSequence.new(hell(N.KOERPER, 0.04), dunkel(N.KOERPER, 0.22)) }) })
	neu("ImageLabel", { Size = UDim2.new(1, -8, 1, -8), Position = UDim2.fromOffset(4, 4), BackgroundTransparency = 1, Image = N.KACHEL, ScaleType = Enum.ScaleType.Tile, TileSize = UDim2.fromOffset(38, 38), ImageTransparency = 0.25, Parent = koerper }, { N.ecke(17) })
	neu("Frame", { Size = UDim2.new(1, -12, 1, -12), Position = UDim2.fromOffset(6, 6), BackgroundTransparency = 1, Parent = koerper }, { N.ecke(15), N.rand(2, hell(N.KOERPER, 0.22)) })
	-- Kopfzeile etwas breiter als der Koerper
	local kopf = N.flaeche({ Name = "Kopf", Size = UDim2.new(1, 20, 0, 74), Position = UDim2.fromOffset(-10, -36), ZIndex = 3, Parent = f }, o.farbe, 18, 5)
	U.icon(o.icon, { Name = "Icon", Size = UDim2.fromOffset(112, 112), Position = UDim2.fromOffset(-30, -38), Rotation = -6, ZIndex = 5, Parent = kopf })
	N.text({ Name = "Titel", Size = UDim2.new(1, -180, 0, 48), Position = UDim2.fromOffset(88, 10), Text = o.titel, TextXAlignment = Enum.TextXAlignment.Left, RandDicke = 4, ZIndex = 4, Parent = kopf })
	N.schliessKnopf(kopf, { Name = "Zu", Size = UDim2.fromOffset(56, 50), Position = UDim2.new(1, -68, 0, 10), ZIndex = 5 }).Activated:Connect(function() f.Visible = false end)
	local inhalt = neu("Frame", { Name = "Inhalt", Size = UDim2.new(1, -40, 1, -76), Position = UDim2.fromOffset(20, 56), BackgroundTransparency = 1, ZIndex = 2, Parent = f })
	offen[f] = true
	f:GetPropertyChangedSignal("Visible"):Connect(function()
		if not f.Visible then return end
		N.alleZu(f)
		skala.Scale = ziel * 0.82
		TweenService:Create(skala, TweenInfo.new(0.24, Enum.EasingStyle.Back), { Scale = ziel }):Play()
	end)
	return f, inhalt
end

function N.liste(props, abstand)
	props.BackgroundTransparency = 1
	props.BorderSizePixel = 0
	props.ScrollBarThickness = 10
	props.ScrollBarImageColor3 = N.MATT
	props.AutomaticCanvasSize = Enum.AutomaticSize.Y
	props.CanvasSize = UDim2.new()
	props.ScrollingDirection = Enum.ScrollingDirection.Y
	return neu("ScrollingFrame", props, {
		neu("UIPadding", { PaddingTop = UDim.new(0, 4), PaddingLeft = UDim.new(0, 4), PaddingRight = UDim.new(0, 18), PaddingBottom = UDim.new(0, 6) }),
		neu("UIListLayout", { Padding = UDim.new(0, abstand or 10), SortOrder = Enum.SortOrder.LayoutOrder }),
	})
end

-- Reiter-Leiste; gibt eine Funktion waehlen(i) zurueck
function N.tabs(parent, namen, farbe, beiWahl)
	local n = #namen
	local ks = {}
	local function waehlen(i)
		for k, b in ks do b.BackgroundColor3 = if k == i then farbe else N.FARBE.Grau end
		beiWahl(i)
	end
	for i, t in namen do
		ks[i] = N.knopf({ Size = UDim2.new(1 / n, -10, 0, 52), Position = UDim2.new((i - 1) / n, 5, 0, 0), Text = t, Parent = parent }, N.FARBE.Grau)
		ks[i].Activated:Connect(function() waehlen(i) end)
	end
	return waehlen
end

function N.balken(props, farbe) -- Fortschritt: gibt Rahmen, Fuellung zurueck
	props.BackgroundColor3 = rgb(34, 40, 64)
	local s = neu("Frame", props, { N.ecke(10), N.rand(3) })
	local x = neu("Frame", { Name = "Fuellung", Size = UDim2.fromScale(0, 1), BackgroundColor3 = WEISS, BorderSizePixel = 0, Parent = s }, { N.ecke(10), neu("UIGradient", { Rotation = 90, Color = verlauf(farbe) }) })
	return s, x
end

-- Zeichen einer Mutation (mat = Eintrag aus D.Materialien), z. B. "x5" in Lava-Orange; Regenbogen als Farbverlauf
function N.mutFarbe(mat, ziel)
	if mat.id ~= "Regenbogen" then return end
	local f = {}
	for i = 0, 6 do f[i + 1] = ColorSequenceKeypoint.new(i / 6, Color3.fromHSV(i / 6 % 1, 0.6, 1)) end
	return neu("UIGradient", { Color = ColorSequence.new(f), Parent = ziel })
end
function N.mutPille(mat, props, aus) -- aus = noch nicht gefangen
	props.BackgroundColor3 = if aus then rgb(44, 50, 78) elseif mat.id == "Regenbogen" then WEISS else mat.farbe
	local p = neu("Frame", props, { N.ecke(7), N.rand(2) })
	if not aus then N.mutFarbe(mat, p) end
	N.text({ Size = UDim2.new(1, -4, 0.84, 0), Position = UDim2.new(0, 2, 0.08, 0), Text = "x" .. mat.mult, TextColor3 = if aus then rgb(110, 120, 156) else WEISS, RandDicke = if aus then 0 else 2, ZIndex = p.ZIndex + 1, Parent = p })
	return p
end

return N
