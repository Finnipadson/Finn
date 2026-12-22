-- Bubble Safari: Geraeteladen bauen (ersetzt den alten Verkaufsstand). Im Edit-Modus NACH Map.lua ausfuehren (execute_luau).
-- 1) Vorlage ServerStorage.BS_Deko.GeraeteLaden aus dem Blender-Modell (voxelladen_geraete.py); 2) Hub.GeraeteStand aufstellen.
-- Bewegung + Ausstellungsstueck: LadenAnimation.client.lua, Kauffenster: GeraeteLaden.client.lua
local MODELL, PALETTE = 131926832443996, "rbxassetid://128098073799435"
local V, CF = Vector3.new, CFrame.new
local Hub, deko = workspace.Map.Hub, game:GetService("ServerStorage").BS_Deko
local alt = deko:FindFirstChild("GeraeteLaden")
if alt then alt:Destroy() end
local vorlage = Instance.new("Model")
vorlage.Name = "GeraeteLaden"
local res = game:GetService("InsertService"):LoadAsset(MODELL)
for _, d in res:GetDescendants() do
	if d:IsA("MeshPart") then
		d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch = true, false, false, false
		d.CFrame = CF(d.Position)
		d.Material, d.Color, d.TextureID = Enum.Material.SmoothPlastic, Color3.new(1, 1, 1), PALETTE
		d.Parent = vorlage
	end
end
res:Destroy()
vorlage.Parent = deko

for _, n in { "VerkaufStand", "GeraeteStand" } do
	local x = Hub:FindFirstChild(n)
	if x then x:Destroy() end
end
local m = vorlage:Clone()
m.Name = "GeraeteStand"
local function teil(name, gr, pos, durch, werte)
	local p = Instance.new("Part")
	p.Name, p.Size, p.CFrame, p.Transparency = name, gr, CF(pos), durch
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for k, v in werte or {} do p[k] = v end
	p.Parent = m
	return p
end
-- Positionen in Blender-Studs, X gespiegelt, Front -Z
teil("Theke", V(6, 4.5, 3), V(0.5, 2.25, -3), 1, { CanCollide = true, CanQuery = true })
teil("Kollision", V(20.5, 10, 9.5), V(0, 5, 0.5), 1, { CanCollide = true })
local st = teil("SchildText", V(8, 2.3, 0.1), V(0.75, 11.75, -6.56), 1)
local sg = Instance.new("SurfaceGui")
sg.Face, sg.SizingMode, sg.PixelsPerStud = Enum.NormalId.Front, Enum.SurfaceGuiSizingMode.PixelsPerStud, 30
sg.Parent = st
local t = Instance.new("TextLabel")
t.Size, t.BackgroundTransparency, t.Text, t.TextScaled = UDim2.fromScale(1, 1), 1, "GERÄTE", true
t.Font, t.TextColor3 = Enum.Font.FredokaOne, Color3.new(1, 1, 1)
local str = Instance.new("UIStroke")
str.Thickness, str.Color = 3, Color3.fromRGB(20, 20, 38)
str.Parent = t
t.Parent = sg
for _, p in { V(4.25, 6.2, -5.75), V(-3.25, 6.2, -5.75) } do -- kein Licht am Podest: ueberstrahlt helle Geraete
	local pl = Instance.new("PointLight")
	pl.Color, pl.Range, pl.Brightness = Color3.fromRGB(255, 210, 120), 8, 0.5
	pl.Parent = teil("Laternenlicht", V(0.5, 0.5, 0.5), p, 1)
end
teil("HornAchse", V(0.4, 0.4, 0.4), V(2.75, 17.25, 1.5), 1)
teil("GlockenAchse", V(0.4, 0.4, 0.4), V(0.5, 8.5, -4.5), 1)
teil("PodestOben", V(0.4, 0.4, 0.4), V(-6.25, 2.5, 0), 1)
teil("HornBlase", V(4.8, 4.8, 4.8), V(-3.4, 22.2, -4.65), 0.35, { Shape = Enum.PartType.Ball, Color = Color3.fromHex("C9A0FF"), Material = Enum.Material.SmoothPlastic, Reflectance = 0.12 })
m.WorldPivot = CFrame.new()
m:ScaleTo(1.3)
local pos = V(-34, 0, -78)
m:PivotTo(CFrame.lookAt(pos, pos + V(1, 0, 0.1)))
m.Parent = Hub
game:GetService("ChangeHistoryService"):SetWaypoint("Geraeteladen")
local o = {}
for _, c in vorlage:GetChildren() do table.insert(o, c.Name .. " " .. tostring(c.Position) .. " gr " .. tostring(c.Size)) end
return table.concat(o, "\n")
