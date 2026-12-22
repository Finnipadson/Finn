-- Bubble Safari: Trainingsplatz bauen. Im Edit-Modus NACH Map.lua ausfuehren (execute_luau).
-- 1) ReplicatedStorage.TrainingsModelle: Stufe1..10 aus dem Blender-Modell; 2) Hub.Training: 4 Plaetze (Maschine1..4 mit TrainKreis).
-- Aussehen und Bewegung baut der Client (TrainingsGeraet.lua, TrainingsPlatz.client.lua).
local MODELL, PALETTE = 109978100956257, "rbxassetid://126730580086288"
local RS = game:GetService("ReplicatedStorage")
local D = require(RS.TrainingsDaten:Clone())
local alt = RS:FindFirstChild("TrainingsModelle")
if alt then alt:Destroy() end
local ziel = Instance.new("Folder")
ziel.Name = "TrainingsModelle"
local res = game:GetService("InsertService"):LoadAsset(MODELL)
local n = 0
for stufe, d in D do
	local m = Instance.new("Model")
	m.Name = "Stufe" .. stufe
	for name, v in d.teile do
		local p = res:FindFirstChild(string.format("S%02d_%s", stufe, name), true)
		assert(p, "fehlt: " .. stufe .. " " .. name)
		p.Name, p.Size, p.CFrame = name, v.gr, CFrame.new(v.pos)
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
		local glow = name:match("^Glow_(.+)")
		if glow then
			p.Material, p.Color, p.TextureID, p.CastShadow = Enum.Material.Neon, d.glow[glow], "", false
		else
			p.Material, p.Color, p.TextureID = Enum.Material.SmoothPlastic, Color3.new(1, 1, 1), PALETTE
		end
		for _, c in p:GetChildren() do c:Destroy() end
		p.Parent = m
		n += 1
	end
	m.Parent = ziel
end
res:Destroy()
ziel.Parent = RS
local T = workspace.Map.Hub:FindFirstChild("Training")
for _, c in T:GetChildren() do if c.Name:match("^Maschine") then c:Destroy() end end
for i, x in { 62, 78.5, 95, 111.5 } do
	local m = Instance.new("Model")
	m.Name = "Maschine" .. i
	local pos = Vector3.new(x, 0.38, -45.7) -- Mitte der Trittplatte, knapp im Pflaster (0.4)
	local k = Instance.new("Part")
	k.Name, k.Size, k.CFrame, k.Transparency = "TrainKreis", Vector3.new(5, 0.05, 5), CFrame.new(pos + Vector3.new(0, 0.8, 0)), 1
	k.Anchored, k.CanCollide, k.CanQuery, k.CanTouch, k.CastShadow = true, false, false, false, false
	k.Parent = m
	m.WorldPivot = CFrame.lookAt(pos, pos + Vector3.zAxis) -- -Z = vorne = zum Weg
	m:SetAttribute("Nutzer", 0)
	m:SetAttribute("Stufe", 1)
	m.Parent = T
end
game:GetService("ChangeHistoryService"):SetWaypoint("Trainingsgeraete")
return n .. " Teile, " .. #ziel:GetChildren() .. " Stufen"
