-- Bubble Safari: Wurfdeck ohne vorderen Zaun, dafuer goldene Pustlinie (Edit-Modus, einmalig; ein Neubau mit Map.lua macht dasselbe).
-- Alte Teile (Zaun am Stueck, Blasenring, Wurfkreis) liegen danach in ServerStorage.WurfplatzAlt.
local SS, wurf = game:GetService("ServerStorage"), workspace.Map.Wurfplatz
local vorlage = SS.BS_Deko.Wurfdeck
assert(not wurf:FindFirstChild("PustLinie"), "schon umgebaut")
local neu = game:GetService("InsertService"):LoadAsset(77007283857695) -- Blender/_Skripte/voxel_wurfdeck.py
local alt = Instance.new("Folder")
alt.Name, alt.Parent = "WurfplatzAlt", SS
local va = Instance.new("Folder")
va.Name, va.Parent = "Vorlage", alt
local lage = vorlage.Deck_Haupt.CFrame:ToObjectSpace(wurf.Deck_Haupt.CFrame) -- Versatz Vorlage -> Karte (ohne Drehung)
local muster = vorlage.Deck_Haupt
for _, n in { "Deck_Haupt", "Deck_Seite" } do
	local p = neu:FindFirstChild(n, true)
	for _, e in { "Anchored", "CanCollide", "CanQuery", "CanTouch", "CastShadow", "Material", "Color", "TextureID" } do p[e] = muster[e] end
end
for _, n in { "Deck_Haupt", "Deck_Ring" } do vorlage[n].Parent = va; wurf[n].Parent = alt end
wurf.Wurfkreis.Parent = alt
for _, n in { "Deck_Haupt", "Deck_Seite" } do
	local p = neu:FindFirstChild(n, true)
	p.Parent = vorlage
	local k = p:Clone()
	k.CFrame += lage.Position
	k.Parent = wurf
end
neu:Destroy()
local l = Instance.new("Part")
l.Name, l.Anchored, l.CanCollide, l.CanQuery, l.CanTouch, l.CastShadow, l.Transparency = "PustLinie", true, false, false, false, false, 1
local platte = wurf.Platte
l.Size = Vector3.new(22, 0.05, 4.5)
l.Position = Vector3.new(platte.Position.X, platte.Position.Y + platte.Size.Y / 2 + 0.03, platte.Position.Z + 8.9)
local d = Instance.new("Decal")
d.Name, d.Texture, d.Face, d.Parent = "Linie", "rbxassetid://113720754856340", Enum.NormalId.Top, l
local b = alt.Wurfkreis.Blasen:Clone()
b.Parent = l
l.Parent = wurf
wurf.HinweisAnker.Position = Vector3.new(l.Position.X, wurf.HinweisAnker.Position.Y, l.Position.Z)
return "Wurfdeck umgebaut, Linie bei " .. tostring(l.Position)
