-- Zeitlupe an (Edit-Modus, execute_luau): vorher ZZeit als ModuleScript in ReplicatedStorage anlegen (Quelltext: ZZeit.lua). NICHT speichern, solange sie an ist! Zurueck: aus.lua
local KOPF = 'setfenv(1, require(game:GetService("ReplicatedStorage"):WaitForChild("ZZeit")).env(getfenv())) '
local n, fehler = 0, {}
for _, ort in { game.ReplicatedStorage, game.StarterPlayer.StarterPlayerScripts } do
	for _, s in ort:GetDescendants() do
		if s:IsA("LuaSourceContainer") and s.Name ~= "ZZeit" and s.Name ~= "Daten" then
			local q = s.Source
			if q:sub(1, #KOPF) ~= KOPF and (q:find("os%.clock") or q:find("task%.") or q:find("TweenInfo") or q:find("RunService")) then
				q = q:gsub("(%.RenderStepped:Connect%(function%((%w+)%))", "%1 %2 *= ZF()"):gsub("(%.Heartbeat:Connect%(function%((%w+)%))", "%1 %2 *= ZF()"):gsub("(%.PreSimulation:Connect%(function%((%w+)%))", "%1 %2 *= ZF()")
				q = q:gsub("local function alleSchritt%(dt%)", "local function alleSchritt(dt) dt *= ZF()"):gsub("zeigerZeit = workspace:GetServerTimeNow%(%)", "zeigerZeit = ZSERVER()")
				q = KOPF .. q
				local f, e = loadstring(q)
				if f then s.Source = q n += 1 else table.insert(fehler, s.Name .. ": " .. tostring(e)) end
			end
		end
	end
end
return n, table.concat(fehler, "\n")
