-- Bubble Safari: Mitspieler beim Pusten zeigen (LocalScript). Bewegung, Stab und eine einfache Blase; Kamera, Texte und grosse Effekte gibt es nur beim Spieler selbst.
-- Server setzt das Attribut "PustKreis" an der Figur und meldet jedes Pusten ueber Remotes.PusteZeigen(spieler, zone, seife, schnell, spezial); spezial = nil, "overcharge", "cosmic", "tornado" oder "divine".
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local D = require(RS:WaitForChild("Daten"))
local PusteFigur = require(RS:WaitForChild("PusteFigur"))
local SPEZIAL = { overcharge = require(RS:WaitForChild("Overcharge")), cosmic = require(RS:WaitForChild("Cosmic")), tornado = require(RS:WaitForChild("Tornado")), divine = require(RS:WaitForChild("Divine")) }
local zeigen = RS:WaitForChild("Remotes"):WaitForChild("PusteZeigen")
local ich = Players.LocalPlayer
local WEITE = 220 -- weiter weg nichts animieren (Handy)

local figuren = {} -- [player] = PusteFigur
local function nah(char)
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	return hrp and (hrp.Position - workspace.CurrentCamera.CFrame.Position).Magnitude < WEITE
end
local function abgleichen()
	for _, p in Players:GetPlayers() do
		if p ~= ich then
			local c = p.Character
			local soll = c and c:GetAttribute("PustKreis") and nah(c)
			local f = figuren[p]
			if f and (f.tot or f.char ~= c) then f:weg() f = nil end
			if soll and not f then f = PusteFigur.neu(c)
			elseif f and not soll then f:loslassen() f = nil end
			figuren[p] = f
		end
	end
end
Players.PlayerRemoving:Connect(function(p)
	if figuren[p] then figuren[p]:weg() end
	figuren[p] = nil
end)
task.spawn(function()
	while true do
		abgleichen()
		task.wait(0.25)
	end
end)

zeigen.OnClientEvent:Connect(function(p, zone, seife, schnell, spezial)
	abgleichen()
	local f = figuren[p]
	if not f then return end
	local lauf = f:spielen(if SPEZIAL[spezial] then spezial else zone, schnell)
	local s = D.Seifen[seife] or D.Seifen[1]
	local b = Instance.new("Part")
	b.Name, b.Shape, b.Size, b.Material = "BlaseMitspieler", Enum.PartType.Ball, Vector3.one * 0.1, Enum.Material.ForceField
	b.Color = if zone == "max" then Color3.fromRGB(255, 235, 150) else s.farbe
	b.Anchored, b.CanCollide, b.CanQuery, b.CanTouch, b.CastShadow = true, false, false, false, false
	b.Transparency = 1
	b.Parent = workspace
	local gross = if zone == "max" then 6 elseif zone == "schwach" then 3 else 4.5
	local vorne = f.hrp.CFrame.LookVector
	local start
	if SPEZIAL[spezial] then -- seltene Spezialanimation: gleiche Effekte, weniger Teilchen, keine Kamera
		local innen = b:Clone()
		innen.Name, innen.Material, innen.Parent = "Innen", Enum.Material.Glass, b
		local ov = SPEZIAL[spezial].neu({ figur = f, blase = b, innen = innen })
		local ok, err = pcall(function()
			while not f.tot and f.hrp.Parent do
				local t = os.clock() - lauf.start
				if t >= lauf.ende then break end
				if not ov.galaxie then b.Transparency = if t < lauf.pust then 1 else 0 end
				ov:schritt(t)
				RunService.RenderStepped:Wait()
			end
		end)
		ov:weg()
		innen:Destroy()
		if not ok then warn("Spezialanimation Mitspieler:", err) end
		local t0, von = os.clock(), b.Position
		while ok and not f.tot and os.clock() - t0 < 1.4 do -- davonfliegen
			local a = os.clock() - t0
			b.Position = von + vorne * 22 * a * a + Vector3.yAxis * 3 * a
			if ov.galaxie then b:SetAttribute("Sicht", if a > 0.5 then 0 else 1) else b.Transparency = math.clamp((a - 0.6) / 0.8, 0, 1) end
			RunService.RenderStepped:Wait()
		end
		b:Destroy()
		return
	end
	while not f.tot do
		local t = os.clock() - lauf.start
		if t > lauf.ende + 1.6 then break end
		if t > lauf.pust then
			b.Transparency = 0
			if t < lauf.loesen then
				local d = 0.4 + (gross - 0.4) * ((t - lauf.pust) / (lauf.loesen - lauf.pust)) ^ 1.3
				b.Size = Vector3.one * d
				b.Position = f.ringMitte.Position + vorne * (d / 2)
			else -- loesen, kurz schweben, dann davonfliegen
				start = start or b.Position
				local a, w = t - lauf.loesen, math.max(0, t - lauf.flug)
				b.Position = start + vorne * (2.5 * a + 22 * w * w) + Vector3.yAxis * (1.6 * a + 3 * w)
				b.Transparency = math.clamp((t - lauf.ende - 0.6) / 1, 0, 1)
			end
		end
		RunService.RenderStepped:Wait()
	end
	b:Destroy()
end)
