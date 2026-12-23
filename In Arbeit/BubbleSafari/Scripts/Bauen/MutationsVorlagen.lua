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
-- Fertig ist eine Vorlage erst, wenn Roblox ihr ein Texturpaket gegeben hat (steht nur in der gespeicherten Form).
local function fertig(s)
	local b = buffer.tostring(game:GetService("SerializationService"):SerializeInstancesAsync({ s }))
	return b:find("rbxassetid", b:find("TexturePackContent", 1, true) or 1, true) ~= nil
end
task.spawn(function()
	local pause = 30
	local i = 1
	o:SetAttribute("Log", "0/" .. #arten)
	while i <= #arten and not o:GetAttribute("Stopp") do -- Attribut "Stopp" bricht ab
		local art = arten[i]
		local alt = o:FindFirstChild(art)
		if alt then alt:Destroy() end
		local s = Instance.new("SurfaceAppearance")
		s.Name, s.AlphaMode = art, Enum.AlphaMode.Overlay
		s.ColorMap = "rbxassetid://" .. ids[art].Regenbogen
		s.Parent = o
		task.wait(10)
		if fertig(s) then
			i += 1
			pause = 30
		else -- gesperrt (429): die genannte Uhrzeit ist immer "jetzt", schnelles Wiederholen haelt die Sperre am Leben -> immer laenger warten
			o:SetAttribute("Log", (i - 1) .. "/" .. #arten .. " wartet " .. pause .. " s")
			task.wait(pause)
			pause = math.min(pause * 2, 480)
		end
		if i <= #arten then o:SetAttribute("Log", (i - 1) .. "/" .. #arten) end
	end
	o:SetAttribute("Stopp", nil)
	o:SetAttribute("Log", nil)
end)
return #arten
