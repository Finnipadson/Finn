-- Bubble Safari: Welten 7-12 ein- oder ausbauen (Edit-Modus): loadstring(quelltext)("aus") oder ("an"). Unbenutztes liegt in ServerStorage, nichts geht verloren.
local an = (...) ~= "aus"
local SS, Map = game:GetService("ServerStorage"), workspace.Map
local lager = SS.WeltenEndeAlt
if an then
	if SS:FindFirstChild("NeueWelten") then SS.NeueWelten.Parent = Map end
	for _, ort in { Map.Gelaende, Map:FindFirstChild("Seiten_Gemalt") } do
		for _, p in ort:GetChildren() do if p:GetAttribute("Heim") then p.Parent = lager end end
	end
else
	if Map:FindFirstChild("NeueWelten") then Map.NeueWelten.Parent = SS end
	for _, p in lager:GetChildren() do p.Parent = Map[p:GetAttribute("Heim")] end
end
return (if an then "an" else "aus") .. ", im Lager: " .. #lager:GetChildren()
