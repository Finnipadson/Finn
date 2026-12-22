-- Bubble Safari: zwischen alter und neuer Blumenwiese umschalten (Edit-Modus). Aufruf: loadstring(quelltext)("alt") oder ("neu")
-- Jedes Stueck, das nur zu einer Fassung gehoert, traegt Attribut WieseFassung = "alt"/"neu" und WieseHeim = Ordner in Workspace.Map ("Gelaende", "Tal/Wiese").
-- Die gerade nicht benutzte Fassung liegt in ServerStorage.WieseLager. Nichts wird geloescht.
local ziel = ...
assert(ziel == "alt" or ziel == "neu", "alt oder neu angeben")
local SS = game:GetService("ServerStorage")
local Map = workspace.Map
local lager = SS:FindFirstChild("WieseLager") or Instance.new("Folder")
lager.Name, lager.Parent = "WieseLager", SS
local rein, raus = 0, 0
for _, heim in { Map.Gelaende, Map.Tal.Wiese } do
	for _, c in heim:GetChildren() do
		local f = c:GetAttribute("WieseFassung")
		if f and f ~= ziel then c.Parent = lager raus += 1 end
	end
end
for _, c in lager:GetChildren() do
	if c:GetAttribute("WieseFassung") == ziel then
		local ort = Map
		for teil in string.gmatch(c:GetAttribute("WieseHeim"), "[^/]+") do ort = ort[teil] end
		c.Parent = ort
		rein += 1
	end
end
Map:SetAttribute("Wiese", ziel)
return ("Wiese: %s (%d Stuecke eingesetzt, %d ins Lager)"):format(ziel, rein, raus)
