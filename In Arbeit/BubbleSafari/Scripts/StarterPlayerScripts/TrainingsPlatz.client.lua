-- Bubble Safari: Trainingsplatz (LocalScript). Zeigt an den 4 Plaetzen das passende Trainingsgeraet und laesst die Figuren ins Horn pusten.
-- Frei: Geraet in der eigenen Stufe. Besetzt (Attribut Nutzer): Geraet in der Stufe des Nutzers (Attribut Stufe).
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local G = require(RS:WaitForChild("TrainingsGeraet"))
local ich = Players.LocalPlayer
local platz = workspace:WaitForChild("Map"):WaitForChild("Hub"):WaitForChild("Training")
local ordner = Instance.new("Folder")
ordner.Name = "TrainingsGeraete"
ordner.Parent = workspace
local WEITE = 260 -- weiter weg steht alles still (Handy)
local rad, sin = math.rad, math.sin
local geraete = {} -- [Platz-Model] = { g = Geraet, stufe, nutzer }

local function abgleichen()
	for m, e in geraete do
		if not m.Parent then e.g:weg_() geraete[m] = nil end
	end
	for _, m in platz:GetChildren() do
		local kreis = m:IsA("Model") and m:FindFirstChild("TrainKreis")
		if not kreis then continue end
		local nutzer = m:GetAttribute("Nutzer") or 0
		local stufe = math.clamp(if nutzer ~= 0 then m:GetAttribute("Stufe") or 1 else ich:GetAttribute("Blasebalg") or 1, 1, 10)
		local e = geraete[m]
		if not e or e.stufe ~= stufe then
			local cf = m:GetPivot()
			if e then e.g:weg_() end
			local g = G.neu(stufe, cf, ordner)
			if e and stufe > e.stufe and nutzer == e.nutzer then g:erscheinen() end
			e = { g = g, stufe = stufe, cf = cf }
			geraete[m] = e
		end
		if e.nutzer ~= nutzer then e.nutzer, e.level = nutzer, nil end
	end
end
abgleichen()
ich:GetAttributeChangedSignal("Blasebalg"):Connect(abgleichen)
task.spawn(function()
	while true do
		task.wait(0.2)
		abgleichen()
	end
end)

-- ---------- Figur pustet ----------
local GELENKE = { Waist = "UpperTorso", Neck = "Head", RightShoulder = "RightUpperArm", LeftShoulder = "LeftUpperArm", RightElbow = "RightLowerArm", LeftElbow = "LeftLowerArm" }
local figuren = {} -- [char] = { gelenke, w }
local function figur(char)
	local f = figuren[char]
	if f then return f end
	f = { g = {}, w = 0 }
	for name, t in GELENKE do
		local p = char:FindFirstChild(t)
		local j = p and p:FindFirstChild(name)
		if j and (j:IsA("Motor6D") or j:IsA("AnimationConstraint")) then f.g[name] = j end
	end
	figuren[char] = f
	return f
end
local function pose(char, ph, dt, an)
	local f = figur(char)
	f.w = math.clamp(f.w + (if an then dt else -dt) * 6, 0, 1)
	if f.w <= 0 then figuren[char] = nil return end
	-- Luft holen (zurueck, Schultern hoch) -> pusten (vor, Arme nach hinten)
	local ein = math.sin(math.clamp(ph / 0.3, 0, 1) * math.pi / 2) * (1 - math.clamp((ph - 0.3) / 0.1, 0, 1))
	local aus = math.clamp((ph - 0.28) / 0.1, 0, 1) * (1 - math.clamp((ph - 0.7) / 0.3, 0, 1))
	local function setz(name, cf)
		local j = f.g[name]
		if j then j.Transform = j.Transform:Lerp(cf, f.w) end
	end
	setz("Waist", CFrame.Angles(rad(9 * ein - 15 * aus), 0, 0))
	setz("Neck", CFrame.Angles(rad(6 * ein + 5 * aus), 0, 0))
	for s, v in { Right = 1, Left = -1 } do
		setz(s .. "Shoulder", CFrame.Angles(rad(6 + 10 * ein - 34 * aus), 0, rad(v * (10 + 10 * ein + 6 * aus))))
		setz(s .. "Elbow", CFrame.Angles(rad(22 + 24 * ein + 10 * aus), 0, 0))
	end
end

-- Stufe auf (eigene, ueber Attribut Stufe des Nutzers): Glocke
RunService.PreSimulation:Connect(function(dt)
	local kam = workspace.CurrentCamera.CFrame.Position
	local aktivChar = {}
	for m, e in geraete do
		if (e.cf.Position - kam).Magnitude > WEITE then continue end
		local p = e.nutzer ~= 0 and Players:GetPlayerByUserId(e.nutzer)
		local aktiv = p and p:GetAttribute("Trainiert") == true
		local anteil = 0
		if p then
			anteil = math.clamp((p:GetAttribute("XP") or 0) / math.max(1, p:GetAttribute("XPBedarf") or 1), 0, 1)
			local l = p:GetAttribute("Stufe") or 1
			if e.level and l > e.level and aktiv and not e.g.schlag then e.g:laeuten() end
			e.level = l
		end
		e.g:schritt(dt, { aktiv = aktiv, anteil = anteil, eigen = p == ich })
		local char = aktiv and p.Character
		if char then
			aktivChar[char] = true
			pose(char, e.g.phase, dt, true)
			-- eigene Figur stellt sich vors Horn, solange niemand laeuft
			local hrp, hum = char:FindFirstChild("HumanoidRootPart"), char:FindFirstChildOfClass("Humanoid")
			if p == ich and hrp and hum and hum.MoveDirection.Magnitude < 0.05 and hum:GetState() == Enum.HumanoidStateType.Running then
				local horn = e.cf * e.g.d.horn
				local ziel = e.cf * Vector3.new(0.35, 0, -0.35)
				local pos = hrp.Position
				local soll = CFrame.lookAt(Vector3.new(ziel.X, pos.Y, ziel.Z), Vector3.new(horn.X, pos.Y, horn.Z))
				if (soll.Position - pos).Magnitude > 0.08 or soll.LookVector:Dot(hrp.CFrame.LookVector) < 0.998 then hrp.CFrame = hrp.CFrame:Lerp(soll, math.min(1, dt * 8)) end
			end
		end
	end
	for char in figuren do
		if not char.Parent then figuren[char] = nil elseif not aktivChar[char] then pose(char, 0, dt, false) end
	end
end)
