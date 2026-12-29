-- Bubble Safari: Mitspieler beim Pusten zeigen (LocalScript). Bewegung, Stab, Blase und der echte Flug mit allen Effekten (je nach Entfernung vereinfacht); Kamera und Texte gibt es nur beim Spieler selbst.
-- Server setzt das Attribut "PustKreis" an der Figur und meldet jedes Pusten ueber Remotes.PusteZeigen(spieler, zone, seife, schnell, spezial, weite, drift, dauer); spezial = nil, "overcharge", "cosmic", "tornado" oder "divine".
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local D = require(RS:WaitForChild("Daten"))
local PusteFigur = require(RS:WaitForChild("PusteFigur"))
local PusteTon = require(RS:WaitForChild("PusteTon"))
local SPEZIAL = { overcharge = require(RS:WaitForChild("Overcharge")), cosmic = require(RS:WaitForChild("Cosmic")), tornado = require(RS:WaitForChild("Tornado")), divine = require(RS:WaitForChild("Divine")) }
local FlugRegler, FlugDaten = require(RS:WaitForChild("FlugRegler")), require(RS:WaitForChild("FlugDaten"))
local Buehne = require(RS:WaitForChild("Buehne"))
local zeigen = RS:WaitForChild("Remotes"):WaitForChild("PusteZeigen")
local PusteWucht = require(RS:WaitForChild("PusteWucht"))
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
			if soll and not f then f = PusteFigur.neu(c) PusteTon.bereit(f)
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

-- Blase fliegt die gleiche Bahn wie beim Spieler selbst, landet und zerplatzt
local function fliegen(p, b, innen, regler, groesse, weite, drift, dauer)
	FlugRegler.flug({ regler = regler, blase = b, innen = innen, start = FlugDaten.startVor(p.Character and p.Character:FindFirstChild("HumanoidRootPart")), weite = weite, drift = drift, dauer = dauer, groesse = groesse, jeBild = function()
		if not p.Parent then b:Destroy() end -- Spieler ist gegangen
	end })
	if not b.Parent then return end
	regler:landen()
	task.wait(0.8)
	regler:platzen()
end

zeigen.OnClientEvent:Connect(function(p, zone, seife, schnell, spezial, weite, drift, dauer)
	abgleichen()
	local f = figuren[p]
	if not f then return end
	local modul = SPEZIAL[spezial]
	local lauf = f:spielen(if modul then spezial else zone, schnell)
	if not modul then PusteTon.pusten(f, zone, lauf, false) end
	local s = D.Seifen[seife] or D.Seifen[1]
	local b = Instance.new("Part")
	b.Name, b.Shape, b.Size, b.Material = "BlaseMitspieler", Enum.PartType.Ball, Vector3.one * 0.05, Enum.Material.ForceField
	b.Color = if zone == "max" then Color3.fromRGB(255, 235, 150) else s.farbe
	b.Anchored, b.CanCollide, b.CanQuery, b.CanTouch, b.CastShadow = true, false, false, false, false
	b.Transparency = 1
	local innen = b:Clone()
	innen.Name, innen.Material, innen.Parent = "Innen", Enum.Material.Glass, b
	b.CFrame = CFrame.new(f.ringMitte.Position)
	b.Parent = workspace
	weite, drift, dauer = weite or 400, drift or 0, dauer or 4
	local groesse = if modul then modul.GROESSE else 7
	local vorne = f.hrp.CFrame.LookVector
	local ok, err = pcall(function()
		local ov = modul and modul.neu({ figur = f, blase = b, innen = innen }) -- gleiche Effekte, weniger Teilchen, keine Kamera
		-- Aufbau, Abschuss und Flug wie beim Spieler selbst
		local los = lauf.ende
		local regler = FlugRegler.neu({ art = spezial or "normal", blase = b, innen = innen, figur = f, lauf = lauf, ab = los, los = los, groesse = groesse, gold = zone == "max" })
		local voll = if modul then lauf.flug else lauf.voll -- ab hier wird die Blase zum Stab gezogen
		local gross, start = if zone == "max" then 6.5 elseif zone == "schwach" then 3.5 else 5, nil
		local bewegt, fehler = pcall(function()
			while true do
				local t = os.clock() - lauf.start
				if t >= los then break end
				if f.tot or not f.hrp.Parent or not p.Parent then error("weg", 0) end
				local x = math.clamp((t - voll) / (los - 0.12 - voll), 0, 1)
				if ov then
					if not ov.galaxie and t < los - 0.7 then b.Transparency = if t < lauf.pust then 1 else b.Transparency end
					if t >= voll then
						start = start or ov.mitte or b.Position
						ov.fest = Buehne.anStab(start, f, groesse, x) + regler:versatz()
					end
					ov:schritt(if modul.uhr then modul.uhr(t) else t)
				elseif t > lauf.pust then
					local d, ort = gross, nil
					if t < voll then
						d = 0.4 + (gross - 0.4) * ((t - lauf.pust) / (voll - lauf.pust)) ^ 1.3
						ort = f.ringMitte.Position + vorne * (d / 2)
						start = ort
					else
						start = start or f.ringMitte.Position + vorne * (d / 2)
						ort = Buehne.anStab(start, f, d, x) + regler:versatz()
					end
					b.Size, b.CFrame = Vector3.one * d, CFrame.new(ort)
				end
				RunService.RenderStepped:Wait()
			end
		end)
		if ov then
			ov:weg()
			b.Transparency, innen.Transparency = 1, 1
		end
		if not bewegt then
			regler:platzen()
			if fehler ~= "weg" then error(fehler, 0) end
			return
		end
		if not modul then PusteWucht.fremd(f.hrp, zone) end
		fliegen(p, b, innen, regler, groesse, weite, drift, dauer)
	end)
	if not ok then warn("Mitspieler-Blase:", err) end
	if b.Parent then b:Destroy() end
end)
