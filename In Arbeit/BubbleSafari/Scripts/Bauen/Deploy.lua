-- Bubble Safari: alle Skripte aus den Dateien nach Studio spielen.
-- Voraussetzung: python -m http.server 8765 --bind 127.0.0.1 im Ordner Scripts/, Domain 127.0.0.1:8765 in der MCP-HTTP-Allowlist.
-- Aufruf per execute_luau: return loadstring(game:GetService("HttpService"):GetAsync("http://127.0.0.1:8765/Bauen/Deploy.lua?t="..os.clock()))()
local H = game:GetService("HttpService")
local BASIS = "http://127.0.0.1:8765/"
local liste = {
	{ "ReplicatedStorage/Daten.lua", "ModuleScript", game.ReplicatedStorage, "Daten" },
	{ "ReplicatedStorage/TierModelle.lua", "ModuleScript", game.ReplicatedStorage, "TierModelle" },
	{ "ReplicatedStorage/UIStil.lua", "ModuleScript", game.ReplicatedStorage, "UIStil" },
	{ "ReplicatedStorage/PusteFigur.lua", "ModuleScript", game.ReplicatedStorage, "PusteFigur" },
	{ "ReplicatedStorage/NeuUI.lua", "ModuleScript", game.ReplicatedStorage, "NeuUI" },
	{ "ReplicatedStorage/PetRevealConfig.lua", "ModuleScript", game.ReplicatedStorage, "PetRevealConfig" },
	{ "ReplicatedStorage/PetAnimationController.lua", "ModuleScript", game.ReplicatedStorage, "PetAnimationController" },
	{ "ReplicatedStorage/PetPersonalityController.lua", "ModuleScript", game.ReplicatedStorage, "PetPersonalityController" },
	{ "ReplicatedStorage/PetRarityEffects.lua", "ModuleScript", game.ReplicatedStorage, "PetRarityEffects" },
	{ "ReplicatedStorage/PetSizeEffects.lua", "ModuleScript", game.ReplicatedStorage, "PetSizeEffects" },
	{ "ReplicatedStorage/PetRevealCamera.lua", "ModuleScript", game.ReplicatedStorage, "PetRevealCamera" },
	{ "ReplicatedStorage/PetRevealSound.lua", "ModuleScript", game.ReplicatedStorage, "PetRevealSound" },
	{ "ReplicatedStorage/PetRevealUI.lua", "ModuleScript", game.ReplicatedStorage, "PetRevealUI" },
	{ "ReplicatedStorage/PetRevealCleanup.lua", "ModuleScript", game.ReplicatedStorage, "PetRevealCleanup" },
	{ "ReplicatedStorage/IntroDimensionBreak.lua", "ModuleScript", game.ReplicatedStorage, "IntroDimensionBreak" },
	{ "ReplicatedStorage/SzenenTeile.lua", "ModuleScript", game.ReplicatedStorage, "SzenenTeile" },
	{ "ReplicatedStorage/IntroGoetter.lua", "ModuleScript", game.ReplicatedStorage, "IntroGoetter" },
	{ "ReplicatedStorage/IntroMeteor.lua", "ModuleScript", game.ReplicatedStorage, "IntroMeteor" }, { "ReplicatedStorage/IntroZeit.lua", "ModuleScript", game.ReplicatedStorage, "IntroZeit" }, { "ReplicatedStorage/IntroKueken.lua", "ModuleScript", game.ReplicatedStorage, "IntroKueken" },
	{ "ReplicatedStorage/PetRevealController.lua", "ModuleScript", game.ReplicatedStorage, "PetRevealController" },
	{ "ReplicatedStorage/ShopDaten.lua", "ModuleScript", game.ReplicatedStorage, "ShopDaten" },
	{ "ServerScriptService/Shop.server.lua", "Script", game.ServerScriptService, "Shop" },
	{ "StarterPlayerScripts/ShopFenster.client.lua", "LocalScript", game.StarterPlayer.StarterPlayerScripts, "ShopFenster" },
	{ "ServerScriptService/Spieldaten.lua", "ModuleScript", game.ServerScriptService, "Spieldaten" },
	{ "ServerScriptService/Server.server.lua", "Script", game.ServerScriptService, "Server" },
	{ "ServerScriptService/Tierschau.server.lua", "Script", game.ServerScriptService, "Tierschau" },
	{ "ServerScriptService/EventPlatz.server.lua", "Script", game.ServerScriptService, "EventPlatz" },
	{ "StarterPlayerScripts/TierSchatten.client.lua", "LocalScript", game.StarterPlayer.StarterPlayerScripts, "TierSchatten" },
	{ "StarterPlayerScripts/Fernsicht.client.lua", "LocalScript", game.StarterPlayer.StarterPlayerScripts, "Fernsicht" },
	{ "StarterPlayerScripts/EventPlatz.client.lua", "LocalScript", game.StarterPlayer.StarterPlayerScripts, "EventPlatz" },
	{ "StarterPlayerScripts/Client.client.lua", "LocalScript", game.StarterPlayer.StarterPlayerScripts, "Client" },
	{ "StarterPlayerScripts/LadenAnimation.client.lua", "LocalScript", game.StarterPlayer.StarterPlayerScripts, "LadenAnimation" },
	{ "StarterPlayerScripts/PetIdle.client.lua", "LocalScript", game.StarterPlayer.StarterPlayerScripts, "PetIdle" },
	{ "StarterPlayerScripts/PusteFiguren.client.lua", "LocalScript", game.StarterPlayer.StarterPlayerScripts, "PusteFiguren" },
}
local out = {}
for _, e in liste do
	local ok, src = pcall(H.GetAsync, H, BASIS .. e[1] .. "?t=" .. os.clock())
	if not ok then
		table.insert(out, e[1] .. ": LADEFEHLER " .. tostring(src))
		continue
	end
	local f, err = loadstring(src)
	if not f then
		table.insert(out, e[1] .. ": SYNTAX " .. tostring(err))
		continue
	end
	local s = e[3]:FindFirstChild(e[4])
	if s and s.ClassName ~= e[2] then
		s:Destroy()
		s = nil
	end
	if not s then
		s = Instance.new(e[2])
		s.Name = e[4]
		s.Parent = e[3]
	end
	s.Source = src
	table.insert(out, e[1] .. ": ok")
end
return table.concat(out, "\n")
