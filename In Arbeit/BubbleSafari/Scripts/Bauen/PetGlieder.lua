-- Bubble Safari: Blender-Pets MIT GLIEDERN (Idle-Animation, 08.12.2026) in ReplicatedStorage.TierMeshes einbauen.
-- ERZEUGT von Blender/_Skripte/pet_glieder_lua.py aus PetGlieder_vorlage.lua - nicht von Hand aendern.
-- Im Edit-Modus ausfuehren (execute_luau). Alte Eintraege gleichen Namens -> ServerStorage.TierMeshes_Backup (erste Sicherung bleibt).
-- Teile heissen <Glied>, <Glied>_Glow (-> Neon), <Glied>_2 ...; Attribut "Glied" an jedem Teil.
-- Am Model: J_<Glied> = Drehpunkt relativ zur Bounding-Box-Mitte / Hoehe (Roblox-Achsen), E_<Glied> = Eltern-Glied.
local PETS = {
	Bluetenlamm = { id = 132901726769041, j = { Body = { "", -0.0, -0.1588, 0.0488 }, EarL = { "Head", -0.2425, 0.2005, -0.1938 }, EarR = { "Head", 0.2425, 0.2005, -0.1938 }, Head = { "Body", -0.0, -0.006, -0.1757 }, LegBL = { "Body", -0.1348, -0.2665, 0.2555 }, LegBR = { "Body", 0.1348, -0.2665, 0.2555 }, LegFL = { "Body", -0.1348, -0.2665, -0.1487 }, LegFR = { "Body", 0.1348, -0.2665, -0.1487 } } },
	Blumenigel = { id = 93631814310935, j = { Body = { "", -0.0022, -0.1965, 0.099 }, EarL = { "Head", -0.223, 0.0243, -0.3225 }, EarR = { "Head", 0.2185, 0.0243, -0.3225 }, Head = { "Body", -0.0022, -0.1965, -0.3528 }, Quills = { "Body", -0.0022, 0.0043, 0.099 } } },
	Chamaeleon = { id = 105464412037267, j = { Body = { "", -0.0, -0.0413, -0.0008 }, Head = { "Body", -0.0, 0.0498, -0.5477 }, LegBL = { "Body", -0.2392, -0.1325, 0.25 }, LegBR = { "Body", 0.2392, -0.1325, 0.25 }, LegFL = { "Body", -0.228, -0.1325, -0.2627 }, LegFR = { "Body", 0.228, -0.1325, -0.2627 }, Tail = { "Body", -0.0, -0.1552, 0.3412 } } },
	Edelsteinschildkroete = { id = 75364701700262, j = { Body = { "", -0.0, -0.2612, 0.1065 }, Head = { "Body", 0.0, -0.139, -0.4675 }, LegBL = { "Body", -0.367, -0.3083, 0.4358 }, LegBR = { "Body", 0.367, -0.3083, 0.4358 }, LegFL = { "Body", -0.3575, -0.3083, -0.2605 }, LegFR = { "Body", 0.3575, -0.3083, -0.2605 }, Shell = { "Body", -0.0, -0.026, 0.1065 } } },
	Fennek = { id = 92835057575810, j = { Body = { "", -0.0008, -0.1893, -0.039 }, EarL = { "Head", -0.1155, 0.1545, -0.233 }, EarR = { "Head", 0.1138, 0.1545, -0.233 }, Head = { "Body", -0.0008, 0.031, -0.3035 }, LegBL = { "Body", -0.133, -0.207, 0.1373 }, LegBR = { "Body", 0.1315, -0.207, 0.1373 }, LegFL = { "Body", -0.1155, -0.2335, -0.2507 }, LegFR = { "Body", 0.1138, -0.2335, -0.2507 }, Tail = { "Body", -0.0008, -0.1452, 0.2253 } } },
	Leuchtfledermaus = { id = 74585340455522, j = { Body = { "", -0.0, -0.0362, -0.006 }, EarL = { "Head", -0.1308, 0.2075, -0.2412 }, EarR = { "Head", 0.1308, 0.2075, -0.2412 }, FootL = { "Body", -0.0698, -0.2105, 0.177 }, FootR = { "Body", 0.0698, -0.2105, 0.177 }, Head = { "Body", -0.0, 0.077, -0.2848 }, WingL = { "Body", -0.1133, 0.0858, 0.0462 }, WingR = { "Body", 0.1133, 0.0858, 0.0462 } } },
	Kamel = { id = 137441651036838, j = { Body = { "", -0.0, -0.056, 0.1437 }, Head = { "Neck", 0.0, 0.2895, -0.3302 }, LegBL = { "Body", -0.1285, -0.1123, 0.433 }, LegBR = { "Body", 0.1285, -0.1123, 0.433 }, LegFL = { "Body", -0.1205, -0.1123, -0.0973 }, LegFR = { "Body", 0.1205, -0.1123, -0.0973 }, Neck = { "Body", 0.0, 0.0805, -0.1855 }, Saddle = { "Body", -0.0, 0.1045, 0.2 }, Tail = { "Body", -0.0, 0.0163, 0.5375 } } },
	Kristalldrache = { id = 108603755647569, j = { Body = { "", -0.0, -0.1683, -0.0762 }, Head = { "Neck", 0.0, 0.2818, -0.4175 }, Jaw = { "Head", 0.0, 0.1948, -0.374 }, LegBL = { "Body", -0.1308, -0.1465, 0.0107 }, LegBR = { "Body", 0.1308, -0.1465, -0.0473 }, LegFL = { "Body", -0.2032, -0.1175, -0.345 }, LegFR = { "Body", 0.2032, -0.1175, -0.265 }, Neck = { "Body", 0.0, -0.0232, -0.3305 }, Tail = { "Body", -0.0, -0.212, 0.2868 }, WingL = { "Body", -0.1452, -0.0377, -0.0545 }, WingR = { "Body", 0.1452, -0.0377, -0.0545 } } },
	Kristallechse = { id = 135637229993549, j = { Body = { "", -0.0, -0.2545, -0.0465 }, Head = { "Body", 0.0, 0.0123, -0.459 }, LegBL = { "Body", -0.178, -0.2545, 0.1555 }, LegBR = { "Body", 0.178, -0.2545, 0.1555 }, LegFL = { "Body", -0.2023, -0.2545, -0.184 }, LegFR = { "Body", 0.2023, -0.2545, -0.184 }, Tail = { "Body", -0.0, -0.2382, 0.1555 } } },
	Kristallmaus = { id = 77869356557249, j = { Body = { "", 0.0032, -0.2387, 0.0115 }, EarL = { "Head", -0.2385, 0.2102, -0.1613 }, EarR = { "Head", 0.245, 0.2102, -0.1613 }, Head = { "Body", 0.0032, 0.0203, -0.334 }, LegBL = { "Body", -0.1953, -0.2993, 0.1928 }, LegBR = { "Body", 0.2018, -0.2993, 0.1928 }, LegFL = { "Body", -0.1695, -0.3252, -0.239 }, LegFR = { "Body", 0.176, -0.3252, -0.239 }, Tail = { "Body", -0.0312, -0.3425, 0.2963 } } },
	Kristallmotte = { id = 129260408811912, j = { AntenneL = { "Head", -0.0385, 0.3295, -0.1263 }, AntenneR = { "Head", 0.0385, 0.3295, -0.1263 }, Body = { "", -0.0, -0.0462, -0.0105 }, Head = { "Body", -0.0, 0.2333, -0.0877 }, WingDL = { "Body", -0.106, -0.104, 0.0375 }, WingDR = { "Body", 0.106, -0.104, 0.0375 }, WingUL = { "Body", -0.1155, 0.0887, 0.0375 }, WingUR = { "Body", 0.1155, 0.0887, 0.0375 } } },
	Kristallwolf = { id = 89142874108295, j = { Body = { "", 0.003, -0.1098, 0.015 }, EarL = { "Head", -0.1412, 0.2315, -0.4703 }, EarR = { "Head", 0.147, 0.2315, -0.4703 }, Head = { "Body", 0.003, 0.0798, -0.44 }, Jaw = { "Head", 0.003, -0.0945, -0.5158 }, LegBL = { "Body", -0.1715, -0.0717, 0.3635 }, LegBR = { "Body", 0.1772, -0.0717, 0.1968 }, LegFL = { "Body", -0.2018, -0.0945, -0.3415 }, LegFR = { "Body", 0.2075, -0.0945, -0.1973 }, Mane = { "Body", 0.003, 0.1103, -0.3643 }, Tail = { "Body", 0.003, -0.0415, 0.4395 } } },
	Pusteblumenfuchs = { id = 137232412150132, j = { Body = { "", -0.0003, -0.1675, -0.0315 }, EarL = { "Head", -0.1405, 0.287, -0.2218 }, EarR = { "Head", 0.1403, 0.287, -0.2218 }, Head = { "Body", -0.0003, -0.0022, -0.2382 }, LegBL = { "Body", -0.1158, -0.2087, 0.2205 }, LegBR = { "Body", 0.1155, -0.2087, 0.146 }, LegFL = { "Body", -0.0993, -0.2253, -0.267 }, LegFR = { "Body", 0.099, -0.2253, -0.1928 }, Tail = { "Body", -0.0003, -0.126, 0.241 } } },
	Moosdachs = { id = 71052206472679, j = { Body = { "", 0.0013, -0.0882, 0.1465 }, EarL = { "Head", -0.2275, 0.3417, -0.2377 }, EarR = { "Head", 0.23, 0.3417, -0.2377 }, Head = { "Body", 0.0013, 0.0032, -0.3568 }, LegBL = { "Body", -0.2823, -0.2712, 0.4482 }, LegBR = { "Body", 0.285, -0.2712, 0.4482 }, LegFL = { "Body", -0.264, -0.2712, -0.1923 }, LegFR = { "Body", 0.2665, -0.2712, -0.1923 } } },
	Moosmaus = { id = 133776721061231, j = { Body = { "", -0.003, -0.239, 0.0478 }, EarL = { "Head", -0.2707, 0.2963, -0.1163 }, EarR = { "Head", 0.2645, 0.2963, -0.1163 }, Head = { "Body", -0.003, -0.1095, -0.1938 }, LegBL = { "Body", -0.2018, -0.2993, 0.2377 }, LegBR = { "Body", 0.1955, -0.2993, 0.2377 }, LegFL = { "Body", -0.1757, -0.3252, -0.1765 }, LegFR = { "Body", 0.1695, -0.3252, -0.1765 }, Tail = { "Body", -0.055, -0.3252, 0.324 } } },
	Moosschildkroete = { id = 92001324003401, j = { Body = { "", 0.01, -0.2527, 0.1045 }, Head = { "Body", 0.01, -0.1057, -0.434 }, LegBL = { "Body", -0.421, -0.3018, 0.457 }, LegBR = { "Body", 0.4407, -0.3018, 0.457 }, LegFL = { "Body", -0.4012, -0.3018, -0.2775 }, LegFR = { "Body", 0.4213, -0.3018, -0.2775 }, Shell = { "Body", 0.01, -0.008, 0.1143 } } },
	Nebelotter = { id = 109615545787770, j = { Body = { "", -0.0027, -0.2387, -0.1293 }, EarL = { "Head", -0.1495, 0.374, -0.3538 }, EarR = { "Head", 0.2305, 0.374, -0.3538 }, Head = { "Body", 0.0405, 0.236, -0.5005 }, LegBL = { "Body", -0.2185, -0.282, 0.147 }, LegBR = { "Body", 0.213, -0.282, 0.147 }, LegFL = { "Body", -0.1752, -0.2387, -0.4745 }, LegFR = { "Body", 0.17, -0.2387, -0.4745 }, Tail = { "Body", -0.0027, -0.3252, 0.311 } } },
	Pilzhutwaschbaer = { id = 77548054022131, j = { Body = { "", 0.0005, -0.2365, -0.0648 }, EarL = { "Head", -0.1913, 0.2343, -0.1955 }, EarR = { "Head", 0.1923, 0.2343, -0.1955 }, Hat = { "Head", 0.0005, 0.1557, -0.2215 }, Head = { "Body", 0.0005, -0.0185, -0.2652 }, LegBL = { "Body", -0.1825, -0.2975, 0.1358 }, LegBR = { "Body", 0.1835, -0.2975, 0.1358 }, LegFL = { "Body", -0.1562, -0.3235, -0.2652 }, LegFR = { "Body", 0.1575, -0.3235, -0.2652 }, Tail = { "Body", 0.0005, -0.3235, 0.2228 } } },
	Fliegenpilzkroete = { id = 117890262798905, j = { Body = { "", -0.0003, -0.1565, -0.005 }, Cap = { "Body", -0.0003, 0.1358, -0.005 }, Head = { "Body", -0.0003, 0.0382, -0.4435 }, LegBL = { "Body", -0.3217, -0.3028, 0.2385 }, LegBR = { "Body", 0.3215, -0.3028, 0.2385 }, LegFL = { "Body", -0.2828, -0.3028, -0.2975 }, LegFR = { "Body", 0.2825, -0.3028, -0.2975 } } },
	Pinguin = { id = 78067833295242, j = { Body = { "", 0.0, -0.114, 0.0205 }, FootL = { "Body", -0.1005, -0.4615, -0.0335 }, FootR = { "Body", 0.1005, -0.4615, -0.0335 }, Head = { "Body", 0.0, 0.1333, -0.134 }, WingL = { "Body", -0.2318, -0.0135, 0.005 }, WingR = { "Body", 0.2318, -0.0135, 0.005 } } },
	Polarfuchs = { id = 123377038570747, j = { Body = { "", 0.0047, -0.1363, -0.1037 }, EarL = { "Head", -0.1425, 0.34, -0.3635 }, EarR = { "Head", 0.152, 0.34, -0.3635 }, Head = { "Body", 0.0047, 0.106, -0.3463 }, LegBL = { "Body", -0.1425, -0.223, 0.182 }, LegBR = { "Body", 0.152, -0.223, 0.182 }, LegFL = { "Body", -0.125, -0.223, -0.3635 }, LegFR = { "Body", 0.1348, -0.223, -0.3635 }, Tail = { "Body", 0.0047, -0.1103, 0.234 } } },
	Schilfente = { id = 137321137350521, j = { Body = { "", 0.001, -0.2132, 0.0457 }, Head = { "Neck", 0.0338, 0.1552, -0.069 }, LegL = { "Body", -0.1217, -0.377, 0.0047 }, LegR = { "Body", 0.124, -0.377, 0.0047 }, Neck = { "Body", 0.0338, 0.008, -0.11 }, Reeds = { "Body", -0.1465, -0.0495, 0.185 }, WingL = { "Body", -0.2652, -0.156, 0.0867 }, WingR = { "Body", 0.2672, -0.156, 0.0867 } } },
	Schneeeule = { id = 137920164956551, j = { Body = { "", 0.0, -0.089, -0.0617 }, FootL = { "Body", -0.1077, -0.4452, -0.1447 }, FootR = { "Body", 0.1077, -0.4452, -0.1447 }, Head = { "Body", 0.0, 0.2258, -0.2607 }, WingL = { "Body", -0.3232, -0.0063, 0.021 }, WingR = { "Body", 0.3232, -0.0063, 0.021 } } },
	Robbe = { id = 105556551835251, j = { Body = { "", -0.0, -0.1303, -0.042 }, FlipperL = { "Body", -0.2655, -0.3483, -0.3265 }, FlipperR = { "Body", 0.2655, -0.3483, -0.3265 }, Head = { "Body", 0.0475, 0.2018, -0.4973 }, TailFin = { "Body", -0.0, -0.3673, 0.47 } } },
	Seerosenfrosch = { id = 89569725184950, j = { Body = { "", -0.0, -0.1515, 0.0927 }, Face = { "Body", -0.0, 0.0465, -0.4017 }, LegBL = { "Body", -0.3857, -0.2502, 0.241 }, LegBR = { "Body", 0.3857, -0.2502, 0.241 }, LegFL = { "Body", -0.277, -0.2008, -0.303 }, LegFR = { "Body", 0.277, -0.2008, -0.303 }, Pad = { "Body", -0.0, 0.2442, 0.1323 } } },
	Wiesenhase = { id = 116680499417398, j = { Body = { "", 0.0005, -0.3053, -0.0403 }, EarL = { "Head", -0.0843, 0.1435, -0.1247 }, EarR = { "Head", 0.085, 0.1435, -0.1247 }, Head = { "Body", 0.0005, -0.0175, -0.1333 }, LegBL = { "Body", -0.169, -0.3645, 0.053 }, LegBR = { "Body", 0.1698, -0.3645, 0.053 }, LegFL = { "Body", -0.1013, -0.3222, -0.218 }, LegFR = { "Body", 0.102, -0.3222, -0.218 }, Tail = { "Body", 0.0005, -0.2375, 0.2562 } } },
	Wuestenschildkroete = { id = 95751360580157, j = { Body = { "", -0.0, -0.2577, 0.1303 }, Head = { "Body", -0.0, -0.066, -0.4452 }, LegBL = { "Body", -0.4125, -0.3058, 0.4853 }, LegBR = { "Body", 0.4125, -0.3058, 0.4853 }, LegFL = { "Body", -0.3932, -0.3058, -0.263 }, LegFR = { "Body", 0.3932, -0.3058, -0.263 }, Shell = { "Body", -0.0, -0.018, 0.14 } } },
}
local IS = game:GetService("InsertService")
local tm = game.ReplicatedStorage:FindFirstChild("TierMeshes") or Instance.new("Folder")
tm.Name = "TierMeshes"; tm.Parent = game.ReplicatedStorage
local bak = game.ServerStorage:FindFirstChild("TierMeshes_Backup") or Instance.new("Folder")
bak.Name = "TierMeshes_Backup"; bak.Parent = game.ServerStorage
local log = {}
for art, e in PETS do
	local alt = tm:FindFirstChild(art)
	if alt and alt:GetAttribute("AssetId") == e.id then log[art] = "schon da"; continue end
	local ok, res = pcall(function() return IS:LoadAsset(e.id) end)
	if not ok then log[art] = "FEHLER " .. tostring(res); continue end
	local neu = Instance.new("Model"); neu.Name = art; neu:SetAttribute("AssetId", e.id)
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
