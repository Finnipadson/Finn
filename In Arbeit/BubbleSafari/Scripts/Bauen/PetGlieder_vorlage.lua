-- Bubble Safari: Blender-Pets MIT GLIEDERN (Idle-Animation, 08.12.2026) in ReplicatedStorage.TierMeshes einbauen.
-- ERZEUGT von Blender/_Skripte/pet_glieder_lua.py aus PetGlieder_vorlage.lua - nicht von Hand aendern.
-- Im Edit-Modus ausfuehren (execute_luau). Alte Eintraege gleichen Namens -> ServerStorage.TierMeshes_Backup (erste Sicherung bleibt).
-- Teile heissen <Glied>, <Glied>_Glow (-> Neon), <Glied>_2 ...; Attribut "Glied" an jedem Teil.
-- Am Model: J_<Glied> = Drehpunkt relativ zur Bounding-Box-Mitte / Hoehe (Roblox-Achsen), E_<Glied> = Eltern-Glied.
local STAND = 3 -- erhoehen, wenn die Modelle unter GLEICHER AssetId neu hochgeladen wurden (PATCH)
local PETS = {
--@DATEN@
}
local IS = game:GetService("InsertService")
local tm = game.ReplicatedStorage:FindFirstChild("TierMeshes") or Instance.new("Folder")
tm.Name = "TierMeshes"; tm.Parent = game.ReplicatedStorage
local bak = game.ServerStorage:FindFirstChild("TierMeshes_Backup") or Instance.new("Folder")
bak.Name = "TierMeshes_Backup"; bak.Parent = game.ServerStorage
local log = {}
for art, e in PETS do
	local alt = tm:FindFirstChild(art)
	if alt and alt:GetAttribute("AssetId") == e.id and (alt:GetAttribute("Stand") or 1) == STAND then log[art] = "schon da"; continue end
	local ok, res = pcall(function() return IS:LoadAsset(e.id) end)
	if not ok then log[art] = "FEHLER " .. tostring(res); continue end
	local neu = Instance.new("Model"); neu.Name = art; neu:SetAttribute("AssetId", e.id) neu:SetAttribute("Stand", STAND)
	for _, d in res:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch = true, false, false, false
			d.CFrame = CFrame.new(d.Position)
			local glied = d.Name:gsub("_Glow$", ""):gsub("_%d+$", "")
			d:SetAttribute("Glied", glied)
			if d.Name:match("_Glow$") then d.Material = Enum.Material.Neon end
			d.Parent = neu
		end
	end
	res:Destroy()
	neu.WorldPivot = CFrame.new(neu:GetBoundingBox().Position)
	for k, j in e.j do
		neu:SetAttribute("J_" .. k, Vector3.new(j[2], j[3], j[4]))
		neu:SetAttribute("E_" .. k, j[1])
	end
	if alt then
		if bak:FindFirstChild(art) then alt:Destroy() else alt.Parent = bak end
	end
	neu.Parent = tm
	log[art] = "neu" .. (alt and " (alt gesichert)" or "")
	task.wait()
end
game:GetService("ChangeHistoryService"):SetWaypoint("Pet-Meshes mit Gliedern in TierMeshes")
return log
