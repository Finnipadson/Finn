-- NUR fuer Videoaufnahmen: bremst alle Client-Skripte. workspace-Attribut ZF = Tempo (1, 0.25, 0.0005 = Pause), ZDauer = Spielsekunden bis zur Pause
local rt, ro = task, os
local Run = game:GetService("RunService")
local Z = { f = 1 }
if Run:IsServer() then
	Z.env = function(e) return e end
	return Z
end
local basis, real = 0, ro.clock()
local st0 = workspace:GetServerTimeNow()
local ende
local function uhr() return basis + (ro.clock() - real) * Z.f end
local start = uhr()
local function setzen(f) basis, real = uhr(), ro.clock() Z.f = f end
local emitter, frisch = setmetatable({}, { __mode = "k" }), setmetatable({}, { __mode = "k" })
local function neu(x, spaeter)
	if x:IsA("ParticleEmitter") then
		emitter[x] = true
		if spaeter then frisch[x] = true x.TimeScale = Z.f end
	elseif spaeter and Z.f < 1 then
		if x:IsA("Beam") then rt.defer(function() x.TextureSpeed *= Z.f end) elseif x:IsA("Trail") then rt.defer(function() x.Lifetime = math.min(20, x.Lifetime / math.max(Z.f, 0.05)) end) end
	end
end
rt.defer(function()
	for i, x in workspace:GetDescendants() do neu(x, false) if i % 20000 == 0 then rt.wait() end end
	workspace.DescendantAdded:Connect(function(x) neu(x, true) end)
end)
workspace:GetAttributeChangedSignal("ZF"):Connect(function()
	setzen(workspace:GetAttribute("ZF"))
	local d = workspace:GetAttribute("ZDauer")
	ende = if d and d > 0 and Z.f > 0.01 then uhr() + d else nil
	for x in emitter do x.TimeScale = Z.f end
end)
local spieler = game:GetService("Players").LocalPlayer
local g = Instance.new("ScreenGui") g.Name = "ZStreifen" g.IgnoreGuiInset = true g.ScreenInsets = Enum.ScreenInsets.None g.ResetOnSpawn = false g.DisplayOrder = 2000000 g.Parent = spieler:WaitForChild("PlayerGui")
local bits = {}
for i = 1, 20 do
	local f = Instance.new("Frame") f.BorderSizePixel = 0 f.Size = UDim2.new(1 / 20, 1, 0, 24) f.AnchorPoint = Vector2.new(0, 1) f.Position = UDim2.fromScale((i - 1) / 20, 1) f.Parent = g bits[i] = f
end
Run:BindToRenderStep("ZZeit", 1, function()
	if ende and uhr() >= ende then ende = nil workspace:SetAttribute("ZDauer", 0) workspace:SetAttribute("ZF", 0.0005) end
	local n = math.floor((uhr() - start) * 2000) -- halbe Millisekunden, als Streifen am unteren Bildrand lesbar
	for i = 1, 20 do bits[i].Visible = true bits[i].BackgroundColor3 = if bit32.band(n, bit32.lshift(1, 20 - i)) ~= 0 then Color3.new(1, 1, 1) else Color3.new() end
	workspace:SetAttribute("ZUhr", uhr() - start)
end)
Run:BindToRenderStep("ZZeit3", 20001, function() -- nach allem anderen: Streifen nie versteckt, Halme der Meteor-Szene weg
	g.Enabled = true
	for i = 1, 20 do bits[i].Visible = true end
	local e = workspace:FindFirstChild("Enthuellung")
	if e then for _, x in e:GetDescendants() do if x.Name == "Halm" and x:IsA("BasePart") then x.LocalTransparencyModifier = 1 end end end
end)
g:GetPropertyChangedSignal("Enabled"):Connect(function() if not g.Enabled then g.Enabled = true end end)
Run:BindToRenderStep("ZZeit2", 9000, function()
	if Z.f == 1 then return end
	for x in frisch do if x.Parent then x.TimeScale = Z.f end end
	local h = spieler.Character and spieler.Character:FindFirstChildOfClass("Humanoid")
	local a = h and h:FindFirstChildOfClass("Animator")
	if a then for _, t in a:GetPlayingAnimationTracks() do t:AdjustSpeed(Z.f) end end
end)
local function warte(x)
	if not x or x <= 0 then return rt.wait() end
	local ab = uhr()
	repeat rt.wait() until uhr() >= ab + x
	return uhr() - ab
end
local T = setmetatable({ wait = warte, delay = function(x, fn, ...)
	local p = table.pack(...)
	return rt.spawn(function() warte(x) rt.spawn(fn, table.unpack(p, 1, p.n)) end)
end }, { __index = rt })
local O = setmetatable({ clock = uhr }, { __index = ro })
local TI = { new = function(t, stil, r, w, rueck, warten)
	local k = 1 / math.clamp(Z.f, 0.25, 1)
	return TweenInfo.new((t or 1) * k, stil or Enum.EasingStyle.Quad, r or Enum.EasingDirection.Out, w or 0, rueck or false, (warten or 0) * k)
end }
local function zf() return Z.f end
local function serverzeit() return st0 + uhr() - start end
Z.env = function(e) return setmetatable({ os = O, task = T, TweenInfo = TI, ZF = zf, ZSERVER = serverzeit }, { __index = e }) end
return Z
