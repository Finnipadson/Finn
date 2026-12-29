-- Zeitlupe wieder aus (Edit-Modus), danach Pruefsummen mit den Dateien in Scripts/ vergleichen
local KOPF = 'setfenv(1, require(game:GetService("ReplicatedStorage"):WaitForChild("ZZeit")).env(getfenv())) '
local n = 0
for _, ort in { game.ReplicatedStorage, game.StarterPlayer.StarterPlayerScripts } do
	for _, s in ort:GetDescendants() do
		if s:IsA("LuaSourceContainer") and s.Source:sub(1, #KOPF) == KOPF then
			s.Source = s.Source:sub(#KOPF + 1):gsub(" %w+ %*= ZF%(%)", ""):gsub("zeigerZeit = ZSERVER%(%)", "zeigerZeit = workspace:GetServerTimeNow()")
			n += 1
		end
	end
end
if game.ReplicatedStorage:FindFirstChild("ZZeit") then game.ReplicatedStorage.ZZeit:Destroy() end
return n
