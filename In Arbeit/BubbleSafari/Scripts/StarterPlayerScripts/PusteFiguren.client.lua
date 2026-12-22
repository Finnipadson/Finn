-- Bubble Safari: Mitspieler beim Pusten zeigen (LocalScript). Bewegung, Stab und eine einfache Blase; Kamera, Texte und grosse Effekte gibt es nur beim Spieler selbst.
-- Server setzt das Attribut "PustKreis" an der Figur und meldet jedes Pusten ueber Remotes.PusteZeigen(spieler, zone, seife, schnell).
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local D = require(RS:WaitForChild("Daten"))
local PusteFigur = require(RS:WaitForChild("PusteFigur"))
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

zeigen.OnClientEvent:Connect(function(p, zone, seife, schnell)
	abgleichen()
	local f = figuren[p]
	if not f then return end
	local lauf = f:spielen(zone, schnell)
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
