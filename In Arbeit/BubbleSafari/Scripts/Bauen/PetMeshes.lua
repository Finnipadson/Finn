-- Bubble Safari: neue Blender-Pets (Blockfiguren, 07.12.2026) in ReplicatedStorage.TierMeshes einbauen.
-- Im Edit-Modus ausfuehren (execute_luau). Alte Eintraege gleichen Namens -> ServerStorage.TierMeshes_Backup (nicht geloescht).
-- Quelle: Blender/BubbleSafari/Pets/<Pet>/roblox/<Pet>.fbx (Blender/_Skripte/pet_roblox_export.py), Open-Cloud-Upload.
-- Teile: Panzer_1..n (Palette-Textur), Glow (-> Neon). TierModelle skaliert auf die Hoehe des Block-Modells; vorne = -Z.
local IDS = {
	Wiesenhase = 124041938302786, Bluetenlamm = 116373132331095, Blumenigel = 109180798993680, Pusteblumenfuchs = 132826665952798,
	Moosmaus = 86048654805804, Fliegenpilzkroete = 129120517718077, Pilzhutwaschbaer = 135664047585585, Moosdachs = 84774318380244,
	Seerosenfrosch = 121026389806094, Schilfente = 104873911162554, Moosschildkroete = 80505340065239, Nebelotter = 121783356999691,
	Fennek = 133211524217596, Kamel = 104095872677474, Chamaeleon = 92401027504033, Wuestenschildkroete = 83235067988921,
	Pinguin = 134268797062038, Schneeeule = 131428352026560, Polarfuchs = 110189199950344, Robbe = 115207424823082,
	Kristallmaus = 87517778542303, Leuchtfledermaus = 84348595585173, Edelsteinschildkroete = 85960815039080, Kristallechse = 74530687856221,
}
local IS = game:GetService("InsertService")
local tm = game.ReplicatedStorage:FindFirstChild("TierMeshes") or Instance.new("Folder")
tm.Name = "TierMeshes"; tm.Parent = game.ReplicatedStorage
local bak = game.ServerStorage:FindFirstChild("TierMeshes_Backup") or Instance.new("Folder")
bak.Name = "TierMeshes_Backup"; bak.Parent = game.ServerStorage
local log = {}
for art, id in IDS do
	local alt = tm:FindFirstChild(art)
	if alt and alt:GetAttribute("AssetId") == id then log[art] = "schon da"; continue end
	local ok, res = pcall(function() return IS:LoadAsset(id) end)
	if not ok then log[art] = "FEHLER " .. tostring(res); continue end
	local neu = Instance.new("Model"); neu.Name = art; neu:SetAttribute("AssetId", id)
	for _, d in res:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch = true, false, false, false
			if d.Name == "Glow" then d.Material = Enum.Material.Neon end
			d.Parent = neu
		end
	end
	res:Destroy()
	neu.WorldPivot = CFrame.new(neu:GetBoundingBox().Position)   -- ohne Drehung (TierModelle braucht das)
	if alt then
		-- schon gesichert -> alt ist ein frueherer Lauf dieses Skripts: wegwerfen, die erste Sicherung bleibt
		if bak:FindFirstChild(art) then alt:Destroy() else alt.Parent = bak end
	end
	neu.Parent = tm
	log[art] = "neu" .. (alt and " (alt gesichert)" or "")
	task.wait()
end
game:GetService("ChangeHistoryService"):SetWaypoint("Neue Pet-Meshes in TierMeshes")
return log
