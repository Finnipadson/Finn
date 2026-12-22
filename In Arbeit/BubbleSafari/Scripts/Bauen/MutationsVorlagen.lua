-- Edit-Modus: baut unter ReplicatedStorage.MutationsBilder je Tier eine SurfaceAppearance fuer die Regenbogen-Mutation (Bild nur in Studio setzbar).
-- Aufruf: loadstring(quelle)(arten) mit arten = { "NeuesTier" } oder nil = alle. Laeuft im Hintergrund (alle: ~6 bis 10 min), Fortschritt im Attribut "Log".
-- Jede neue SurfaceAppearance laedt ein "TexturePack" hoch; davon erlaubt Roblox nur etwa 15 auf einmal, darum einzeln mit Pause.
local arten = ...
local o = game.ReplicatedStorage.MutationsBilder
local ids = require(o:Clone())
if not arten then
	arten = {}
	for art in ids do table.insert(arten, art) end
end
task.spawn(function()
	local fehler, bis = 0, 0
	local con = game:GetService("LogService").MessageOut:Connect(function(m)
		if not m:find("TexturePack") then return end
		fehler += 1
		local z = m:match("reset at (.-Z)")
		if z then bis = DateTime.fromIsoDate((z:gsub(" ", "T"))).UnixTimestamp end
	end)
	local i = 1
	while i <= #arten do
		local art, vorher = arten[i], fehler
		local alt = o:FindFirstChild(art)
		if alt then alt:Destroy() end
		local s = Instance.new("SurfaceAppearance")
		s.Name, s.AlphaMode = art, Enum.AlphaMode.Overlay
		s.ColorMap = "rbxassetid://" .. ids[art].Regenbogen
		s.Parent = o
		task.wait(8)
		if fehler > vorher then task.wait(math.clamp(bis - DateTime.now().UnixTimestamp + 4, 5, 400)) else i += 1 end
		o:SetAttribute("Log", (i - 1) .. "/" .. #arten)
	end
	con:Disconnect()
	o:SetAttribute("Log", nil)
end)
return #arten
