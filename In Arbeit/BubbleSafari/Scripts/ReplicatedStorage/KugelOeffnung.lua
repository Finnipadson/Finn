-- Bubble Safari: Vorspiel beim Oeffnen einer Event-Kugel (ModuleScript in ReplicatedStorage), nur beim eigenen Spieler.
-- Kugel faellt ins Bild, wackelt dreimal, geht auf; danach ist das Bild hell und die Enthuellung (PetRevealController) uebernimmt.
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local Players = game:GetService("Players")
local ContentProvider = game:GetService("ContentProvider")
local N = require(script.Parent:WaitForChild("NeuUI"))
local Ton = require(script.Parent:WaitForChild("PetRevealSound"))
local FlugRegler = require(script.Parent:WaitForChild("FlugRegler"))
local neu = N.neu
local M = {}
M.__index = M
local HELL = Color3.fromRGB(214, 236, 255)
local RUCKE = { 0.55, 1.0, 1.4 } -- Zeitpunkte des Wackelns, jedes staerker
local AUF, ENDE = 1.85, 2.3
local function stufe(t, a, b) return math.clamp((t - a) / (b - a), 0, 1) end

function M.neu(ev)
	local s = setmetatable({}, M)
	s.gui = neu("ScreenGui", { Name = "KugelOeffnung", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 70, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, Parent = Players.LocalPlayer.PlayerGui })
	s.grund = neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 1, BorderSizePixel = 0, Active = true, Parent = s.gui }, { neu("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.fromRGB(14, 26, 104), Color3.fromRGB(48, 134, 244)) }) })
	s.strahlen = neu("ImageLabel", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.48), BackgroundTransparency = 1, Image = "rbxassetid://71061019935447", ImageColor3 = Color3.fromRGB(150, 215, 255), ImageTransparency = 1, Parent = s.gui })
	s.flocken = {}
	for i = 1, 26 do
		local g = 5 + (i * 7) % 9
		s.flocken[i] = { neu("Frame", { Size = UDim2.fromOffset(g, g), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 2, Parent = s.gui }, { N.ecke(9) }), (i * 0.7549) % 1, (i * 0.5698) % 1, 0.1 + g * 0.012 }
	end
	s.kugel = neu("ImageLabel", { AnchorPoint = Vector2.new(0.5, 0.72), Position = UDim2.fromScale(0.5, -0.5), BackgroundTransparency = 1, Image = ev.bild.Kugel, ScaleType = Enum.ScaleType.Fit, ZIndex = 3, Parent = s.gui })
	s.offen = neu("ImageLabel", { AnchorPoint = Vector2.new(0.5, 0.72), Position = UDim2.fromScale(0.5, 0.6), BackgroundTransparency = 1, Image = ev.bild.KugelOffen, ScaleType = Enum.ScaleType.Fit, Visible = false, ZIndex = 3, Parent = s.gui })
	s.hell = neu("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = HELL, BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 5, Parent = s.gui })
	s.ton = Ton.neu({})
	task.spawn(function() pcall(ContentProvider.PreloadAsync, ContentProvider, { s.kugel, s.offen }) end)
	return s
end

-- laeuft bis das Bild ganz hell ist; Tippen spult vor
function M:spielen()
	local t, letzt, schnell, getan = 0, FlugRegler.zeit(), 1, {}
	local taste = UIS.InputBegan:Connect(function(i)
		local a = i.UserInputType
		if t > 0.3 and (a == Enum.UserInputType.MouseButton1 or a == Enum.UserInputType.Touch or i.KeyCode == Enum.KeyCode.Space or i.KeyCode == Enum.KeyCode.ButtonA) then schnell = 3 end
	end)
	local function mal(name, ab, f) if t >= ab and not getan[name] then getan[name] = true f() end end
	while t < ENDE do
		RunService.RenderStepped:Wait()
		local jetzt = FlugRegler.zeit()
		t += math.min(jetzt - letzt, 0.1) * schnell
		letzt = jetzt
		local v = workspace.CurrentCamera.ViewportSize
		local g = math.min(v.Y * 0.62, v.X * 0.7)
		local da = stufe(t, 0, 0.25)
		self.grund.BackgroundTransparency = 1 - da
		self.strahlen.Size = UDim2.fromOffset(v.Magnitude * 1.2, v.Magnitude * 1.2)
		self.strahlen.Rotation = t * 14
		self.strahlen.ImageTransparency = 1 - (0.14 + 0.3 * stufe(t, 0.5, AUF)) * da
		for _, f in self.flocken do
			f[1].Position = UDim2.fromScale(f[2] + 0.02 * math.sin(t * 2 + f[3] * 9), (f[3] + t * f[4]) % 1)
			f[1].BackgroundTransparency = 1 - 0.8 * da
		end
		-- Fall mit einem Nachfedern, dann dreimal Wackeln
		local x = stufe(t, 0.05, 0.4)
		local y = -0.5 + 1.1 * x * x
		local quetsch, dreh, plus = 0, 0, 0
		if t > 0.4 then quetsch = 0.16 * math.exp(-(t - 0.4) * 9) * math.cos((t - 0.4) * 26) end
		for i, ab in RUCKE do
			local a = t - ab
			if a > 0 then
				dreh += (5 + 4 * i) * math.exp(-a * 7) * math.sin(a * 34)
				plus += 0.05 * (1 - math.exp(-a * 10))
			end
			mal("ruck" .. i, ab, function() self.ton:spiel("beule", 0.5 + 0.12 * i, 0.9 + 0.16 * i, true) end)
		end
		mal("fall", 0.4, function() self.ton:spiel("lande_klein", 0.6, 1, true) end)
		plus += 0.08 * stufe(t, AUF - 0.25, AUF) -- zieht sich vor dem Aufgehen gross
		self.kugel.Size = UDim2.fromOffset(g * (1 + quetsch + plus), g * (1 - quetsch + plus))
		self.kugel.Position, self.kugel.Rotation = UDim2.fromScale(0.5, y), dreh
		mal("auf", AUF, function()
			self.kugel.Visible, self.offen.Visible = false, true
			self.ton:spiel("glas", 0.6, 1.25, true)
			self.ton:spiel("wusch", 0.5, 1.1, true)
		end)
		if t > AUF then
			local a = t - AUF
			local k = 1.23 + 0.16 * (1 - math.exp(-a * 14) * math.cos(a * 20))
			self.offen.Size = UDim2.fromOffset(g * k, g * k)
		end
		self.hell.BackgroundTransparency = 1 - stufe(t, AUF + 0.12, ENDE - 0.04) ^ 1.6
	end
	taste:Disconnect()
	self.kugel.Visible, self.offen.Visible, self.strahlen.Visible, self.grund.Visible = false, false, false, false
	for _, f in self.flocken do f[1].Visible = false end
end

-- Helligkeit wieder weg (die Welt dahinter steht schon)
function M:aufblenden()
	self.ton:weg()
	task.spawn(function()
		local ab = FlugRegler.zeit()
		while self.gui.Parent do
			local x = stufe(FlugRegler.zeit() - ab, 0, 0.4)
			self.hell.BackgroundTransparency = x
			if x >= 1 then break end
			RunService.RenderStepped:Wait()
		end
		self:weg()
	end)
end
function M:weg()
	if not self.gui.Parent then return end
	self.gui:Destroy()
	self.ton:weg()
end
return M
