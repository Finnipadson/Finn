-- Bubble Safari: PetRevealUI (ModuleScript). Anzeige der Enthuellung: erst Seltenheit, dann Name, dann Groesse und Verdienst. Zeigt nur Werte, die das Spiel kennt (res vom Server, D.Groessen, D.Seltenheit).
-- Dazu der Hinweis zum Ueberspringen und der Seifenblasen-Vorhang fuer den Rueckweg ins Spiel.
local RS = script.Parent
local D, N, Z = require(RS:WaitForChild("Daten")), require(RS:WaitForChild("NeuUI")), require(RS:WaitForChild("FlugTeile"))
local K = require(RS:WaitForChild("PetRevealConfig"))
local T = require(RS:WaitForChild("Sprache")).T -- hier selbst uebersetzt, weil Breite und Buchstabenzahl vom Text abhaengen
local neu, text = N.neu, N.text
local WEISS = Color3.new(1, 1, 1)
local M = {}
M.__index = M
local function gross(t) return (string.upper(t):gsub("ä", "Ä"):gsub("ö", "Ö"):gsub("ü", "Ü")) end
local function feder(y) return if y <= 0 then 0 else 1 - math.exp(-y * 8.5) * math.cos(y * 15) end -- schnappt elastisch auf
local function komma(x) return (string.format("%.2f", x):gsub("%.", ",")) end

function M.neu(c, res)
	local st, r = c.st, c.rang
	local s = setmetatable({ c = c, teile = {}, t = 0 }, M)
	local gui = neu("ScreenGui", { Name = "Enthuellung", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 30, Parent = game:GetService("Players").LocalPlayer.PlayerGui })
	s.gui = gui
	s.schatten = neu("Frame", { Size = UDim2.fromScale(1, 0.46), Position = UDim2.fromScale(0, 0.54), BackgroundColor3 = Color3.fromRGB(8, 8, 22):Lerp(st.farbe, 0.08), BackgroundTransparency = 1, BorderSizePixel = 0, Parent = gui }, { neu("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.45, 0.55), NumberSequenceKeypoint.new(1, 0.15) }) }) })
	local feld = neu("Frame", { Name = "Karte", Size = UDim2.fromOffset(860, 236), AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -34), BackgroundTransparency = 1, Parent = gui })
	s.feld, s.skala = feld, neu("UIScale", { Parent = feld })
	local cam = workspace.CurrentCamera
	local function setzen()
		local v = cam.ViewportSize
		s.skala.Scale = math.clamp(math.min(v.Y / 760, v.X / 900), 0.42, 1.25)
	end
	setzen()
	s.folge = cam:GetPropertyChangedSignal("ViewportSize"):Connect(setzen)
	local function element(t0, groesse, ort, dreh)
		local f = neu("Frame", { Size = groesse, AnchorPoint = Vector2.new(0.5, 0.5), Position = ort, Rotation = dreh or 0, BackgroundTransparency = 1, Parent = feld })
		local e = { f = f, t0 = t0, sc = neu("UIScale", { Scale = 0, Parent = f }), a = {} }
		table.insert(s.teile, e)
		return f, e
	end
	-- Seltenheit
	local sn = D.Seltenheit[res.selten]
	local wort = T(gross(sn.name))
	local breit = 90 + 23 * utf8.len(wort)
	local f = element(0, UDim2.fromOffset(breit, 50), UDim2.new(0.5, 0, 0, 26))
	local farbe = N.SELTEN[res.selten]
	local pille = neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = WEISS, ClipsDescendants = true, Parent = f }, { N.ecke(25) })
	s.verlauf = neu("UIGradient", { Color = if r == 6 then ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 90, 170)), ColorSequenceKeypoint.new(0.35, Color3.fromRGB(150, 110, 255)), ColorSequenceKeypoint.new(0.65, Color3.fromRGB(80, 200, 255)), ColorSequenceKeypoint.new(1, Color3.fromRGB(255, 90, 170)) }) else ColorSequence.new({ ColorSequenceKeypoint.new(0, farbe:Lerp(Color3.new(), 0.18)), ColorSequenceKeypoint.new(0.5, farbe:Lerp(WEISS, 0.3)), ColorSequenceKeypoint.new(1, farbe:Lerp(Color3.new(), 0.18)) }), Rotation = 18, Parent = pille })
	neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Parent = f }, { N.ecke(25), N.rand(4) })
	s.glanz = neu("Frame", { Size = UDim2.new(0, 46, 2, 0), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(-0.3, 0.5), Rotation = 20, BackgroundColor3 = WEISS, BorderSizePixel = 0, Parent = pille }, { neu("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0.35), NumberSequenceKeypoint.new(1, 1) }) }) })
	text({ Size = UDim2.new(1, -30, 0.66, 0), Position = UDim2.new(0, 15, 0.17, 0), Text = wort, RandDicke = 3, ZIndex = 3, Parent = f })
	-- Name
	local fn = element(0.36, UDim2.fromOffset(840, 82), UDim2.new(0.5, 0, 0, 98))
	s.name = text({ Size = UDim2.fromScale(1, 1), Text = T(gross(res.name)), RandDicke = 5, Parent = fn })
	s.nameVerlauf = neu("UIGradient", { Rotation = if r >= 5 then 0 else 90, Color = if r >= 5 then ColorSequence.new({ ColorSequenceKeypoint.new(0, st.farbe:Lerp(WEISS, 0.2)), ColorSequenceKeypoint.new(0.5, WEISS), ColorSequenceKeypoint.new(1, st.zweit) }) else ColorSequence.new(WEISS, st.farbe:Lerp(WEISS, 0.35)), Parent = s.name })
	s.zeichen = utf8.len(s.name.Text)
	-- Groesse und Verdienst
	local tg, te = 0.78, 1.02
	local reihe = 0
	local function wert(t0, x, breite, titel, f1)
		local w, e = element(t0, UDim2.fromOffset(breite, 58), UDim2.new(0.5, x, 0, 176))
		neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = N.KOERPER, BackgroundTransparency = 0.1, Parent = w }, { N.ecke(16), N.rand(3) })
		text({ Size = UDim2.new(1, -20, 0, 17), Position = UDim2.fromOffset(10, 5), Text = titel, TextColor3 = N.MATT, RandDicke = 0, ZIndex = 2, Parent = w })
		return text({ Size = UDim2.new(1, -20, 0, 30), Position = UDim2.fromOffset(10, 23), Text = "", TextColor3 = f1, RandDicke = 2.5, ZIndex = 2, Parent = w }), e
	end
	s.faktor = c.faktor
	s.groesse = wert(tg, -205, 190, "Größe", if (res.groesse or 1) >= 2 then Color3.fromRGB(255, 210, 80) else WEISS)
	s.geld = wert(te, 0, 190, "Verdienst", Color3.fromRGB(130, 255, 140))
	s.chance = wert(te + 0.24, 205, 190, "Chance", st.farbe:Lerp(WEISS, 0.3))
	s.verdienst, s.eins = res.einkommen or 0, res.chance or 1
	s.tg, s.te, s.prozent = tg, te, res.prozent
	-- Zusatz: GROSS! / RIESIG! und NEU!
	local gn = D.Groessen[res.groesse or 1].name
	if gn ~= "" then
		local z = element(1.42, UDim2.fromOffset(230, 70), UDim2.new(0.5, 330, 0, 20), 8)
		text({ Size = UDim2.fromScale(1, 1), Text = gn, TextColor3 = Color3.fromRGB(255, 205, 60), RandDicke = 5, Parent = z })
		s.stempel = 1.42
	end
	if res.neu then
		local z = element(1.62, UDim2.fromOffset(110, 44), UDim2.new(0.5, -330, 0, 26), -9)
		N.flaeche({ Size = UDim2.fromScale(1, 1), Parent = z }, N.FARBE.Rot, 14)
		text({ Size = UDim2.fromScale(0.8, 0.64), Position = UDim2.fromScale(0.1, 0.14), Text = "NEU!", RandDicke = 3, ZIndex = 3, Parent = z })
	end
	local mat = D.Materialien[res.material or 1]
	if mat.id ~= "" then -- Mutation: "LAVA x5" ueber der Karte
		s.mutation = 1.85
		local z = element(s.mutation, UDim2.fromOffset(560, 66), UDim2.new(0.5, 0, 0, -36), -2)
		local l = text({ Size = UDim2.fromScale(1, 1), Text = gross(mat.name) .. "  x" .. mat.mult, TextColor3 = if mat.id == "Regenbogen" then WEISS else mat.farbe, RandDicke = 5, Parent = z })
		N.mutFarbe(mat, l)
	end
	-- kleine Lichter um die Karte
	s.funken = {}
	for i = 1, if r >= 3 then math.floor((4 + r) * c.viel) else 0 do
		s.funken[i] = { b = neu("ImageLabel", { Size = UDim2.fromOffset(30, 30), AnchorPoint = Vector2.new(0.5, 0.5), BackgroundTransparency = 1, ImageTransparency = 1, Image = Z.id("stern"), ImageColor3 = st.farbe:Lerp(WEISS, 0.4), ZIndex = 5, Parent = feld }), x = (i * 0.618) % 1, y = (i * 0.377) % 1, p = i * 1.7 }
	end
	for _, e in s.teile do -- Deckkraft jedes Bausteins merken
		for _, o in e.f:GetDescendants() do
			if o:IsA("TextLabel") then table.insert(e.a, { o, "TextTransparency", 0 })
			elseif o:IsA("UIStroke") then table.insert(e.a, { o, "Transparency", o.Transparency })
			elseif o:IsA("Frame") and o.BackgroundTransparency < 1 then table.insert(e.a, { o, "BackgroundTransparency", o.BackgroundTransparency }) end
		end
	end
	s.hinweis = text({ Size = UDim2.fromOffset(330, 22), AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -8), Text = "Tippen zum Überspringen", TextTransparency = 1, RandDicke = 2, Parent = gui })
	s.hinweisRand = s.hinweis:FindFirstChildOfClass("UIStroke")
	s.hinweisRand.Transparency = 1
	return s
end

-- tk = Sekunden seit dem Moment, in dem die Karte erscheint (negativ = noch nicht), weg = 0..1 ausblenden
function M:bild(dt, tk, tau, weg)
	self.t += dt
	local t, da = self.t, 1 - (weg or 0)
	self.schatten.BackgroundTransparency = 1 - math.clamp(tk / 0.4, 0, 1) * da
	for _, e in self.teile do
		local y = tk - e.t0
		e.sc.Scale = math.max(0, feder(y)) * (0.9 + 0.1 * da)
		local si = math.floor(math.clamp(y / 0.14, 0, 1) * da * 20 + 0.5) / 20
		if e.si ~= si then
			e.si = si
			for _, a in e.a do a[1][a[2]] = 1 - (1 - a[3]) * si end
		end
		e.f.Visible = si > 0
	end
	if tk > 0 then
		local zyk = (tk * 0.42) % 1.6
		self.glanz.Position = UDim2.fromScale(-0.3 + 1.6 * zyk, 0.5)
		if self.c.rang == 6 then self.verlauf.Offset = Vector2.new(math.sin(t * 1.1) * 0.3, 0) end
		if self.c.rang >= 5 then
			self.nameVerlauf.Offset = Vector2.new(math.sin(t * 1.4) * 0.35, 0)
			self.name.MaxVisibleGraphemes = if tk > 1 then -1 else math.floor(math.max(0, tk - 0.36) / 0.5 * self.zeichen) -- Buchstabe fuer Buchstabe
		end
		-- Hochzaehlen, am Ende langsamer
		local function lauf(t0, dauer) return 1 - (1 - math.clamp((tk - t0) / dauer, 0, 1)) ^ 3 end
		local x = lauf(self.tg + 0.08, 0.75)
		local g = T("x" .. komma(1 + (self.faktor - 1) * x))
		if self.groesse.Text ~= g then self.groesse.Text = g end
		local v = self.verdienst * lauf(self.te + 0.08, 0.85)
		local e = T("$" .. D.format(if v < 1 and v > 0 then 1 else v) .. "/s")
		if self.geld.Text ~= e then
			self.geld.Text = e
			if (self.tickAb or 0) < t and tk < self.te + 0.9 then
				self.tickAb = t + 0.055
				self.c.ton:spiel("tick", 0.16, 0.9 + 0.5 * lauf(self.te + 0.08, 0.85))
			end
		end
		local n = math.floor(self.eins ^ lauf(self.te + 0.3, 0.7) + 0.5)
		local ch = T(self.prozent or "1 in " .. D.format(math.max(1, n))) -- Event-Kugeln: feste Prozent
		if self.chance.Text ~= ch then self.chance.Text = ch end
		for _, f in self.funken do
			local z = math.max(0, math.sin(t * 1.6 + f.p)) * math.clamp(tk - 0.3, 0, 1) * da
			f.b.ImageTransparency = 1 - 0.9 * z
			f.b.Position = UDim2.fromScale(f.x, f.y * 0.62 - 0.03 * math.sin(t * 0.8 + f.p))
			f.b.Rotation = t * 20
		end
	end
	local text = T(if tk > 1.6 then "Tippen für weiter" else "Tippen zum Überspringen")
	if self.hinweis.Text ~= text then self.hinweis.Text = text end
	local h = if self.schnell and tk < 1.6 then 0 else (if tk > 1.6 then math.clamp((tk - 1.6) * 2, 0, 1) else math.clamp((tau - 0.6) * 2, 0, 0.6) * math.clamp(1 - (tk + 0.4) * 4, 0, 1)) * da
	self.hinweis.TextTransparency, self.hinweisRand.Transparency = 1 - h, 1 - h * 0.8
end

-- Vorhang: eine Seifenblase waechst ueber das Bild (x 0..1), danach platzt sie auf (y 0..1)
function M:vorhang(x, y)
	if not self.vh then
		local g = neu("ScreenGui", { Name = "Seifenvorhang", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 60, Parent = self.gui.Parent })
		local r = neu("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), BackgroundColor3 = WEISS, BorderSizePixel = 0, Parent = g }, { N.ecke(100000), neu("UIGradient", { Rotation = 60, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(190, 240, 255)), ColorSequenceKeypoint.new(0.5, Color3.fromRGB(225, 215, 255)), ColorSequenceKeypoint.new(1, Color3.fromRGB(255, 210, 235)) }) }) })
		local h = neu("ImageLabel", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = Z.id("haut1"), ImageTransparency = 0.35, Parent = r })
		self.vh, self.vr, self.vb = g, r, h
	end
	local v = workspace.CurrentCamera.ViewportSize
	local d = v.Magnitude * 1.12
	local g = d * (x * x * (3 - 2 * x)) * (1 + 0.35 * y)
	self.vr.Size = UDim2.fromOffset(g, g)
	self.vr.BackgroundTransparency = math.clamp(1 - math.clamp(x * 1.8, 0, 1) + y * y * (3 - 2 * y), 0, 1)
	self.vb.ImageTransparency = 0.35 + 0.65 * y
	self.vb.Rotation = 40 * x + 15 * y
end
function M:weg()
	self.folge:Disconnect()
	self.gui:Destroy()
end
function M:vorhangWeg() if self.vh then self.vh:Destroy() self.vh = nil end end
return M
