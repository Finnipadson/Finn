-- Edit-Modus: Gehege-Meshes (Stein/Silber/Gold) aus dem Modell holen und als Vorlagen nach ServerStorage.BS_Deko legen.
-- Bau: Blender/_Skripte/voxel_gehege_looks.py. MITTE = Ausgabe "TEIL ... mitte" (Versatz der Teil-Mitte vom Fusspunkt).
local MODELL, PALETTE = 98257411438516, "rbxassetid://132692269200146"
local MITTE = {
	Stein_Tor = { 0, 8.6, -0.35 }, Stein_PfostenA = { 0, 3.2, -0.475 }, Stein_PfostenB = { 0, 3.2, 0 }, Stein_Feld = { 0, 2.4, 0 },
	Silber_Tor = { 0, 8.4, 0 }, Silber_PfostenA = { 0, 3.925, 0 }, Silber_PfostenB = { 0, 3.675, 0 }, Silber_Feld = { 0, 2.6, 0 },
	Gold_Tor = { 0, 9.16, 0 }, Gold_PfostenA = { 0, 4.685, 0 }, Gold_PfostenB = { 0, 3.7, 0 }, Gold_Feld = { 0, 2.6, 0 },
}
local deko = game:GetService("ServerStorage").BS_Deko
local m = game:GetService("InsertService"):LoadAsset(MODELL)
local aus = {}
for name, v in MITTE do
	local t = m:FindFirstChild(name, true)
	assert(t and t:IsA("MeshPart"), name)
	if deko:FindFirstChild(name) then deko[name]:Destroy() end
	for _, k in t:GetChildren() do k:Destroy() end
	t.TextureID, t.Anchored, t.Color, t.Material = PALETTE, true, Color3.new(1, 1, 1), Enum.Material.SmoothPlastic
	t.CollisionFidelity = Enum.CollisionFidelity.Box
	t.CanCollide, t.CanQuery, t.CanTouch = not name:find("_Tor"), false, false -- Tor: eigene unsichtbare TorPfosten
	t:SetAttribute("Mitte", Vector3.new(v[1], v[2], v[3]))
	t.CFrame = CFrame.new()
	t.Parent = deko
	table.insert(aus, name .. " " .. tostring(t.Size))
end
m:Destroy()
return table.concat(aus, "\n")
