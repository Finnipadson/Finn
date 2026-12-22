-- Bubble Safari: Fassung der Blumenwiese umschalten (Edit-Modus). Aufruf: loadstring(quelltext)("alt" | "boden" | "neu")
--   alt = wie urspruenglich, boden = alte Wiese mit gemaltem Boden (WieseBoden.lua), neu = Bauernhof/Sonnenblumen/Kirschsee (WieseNeu.lua)
-- Jedes Stueck, das nicht zu allen Fassungen gehoert, traegt Attribut WieseFassung (Liste, z. B. "alt boden") und WieseHeim = Ordner in Workspace.Map.
-- Nicht benutzte Stuecke liegen in ServerStorage.WieseLager. Nichts wird geloescht.
local ziel = ...
assert(ziel == "alt" or ziel == "neu" or ziel == "boden", "alt, boden oder neu angeben")
local SS = game:GetService("ServerStorage")
local Map = workspace.Map
assert(ziel ~= "neu" or Map:GetAttribute("Seiten") ~= "gemalt", "erst SeitenWechsel auf alt stellen (die Bauernhof-Wiese hat eigene Seiten)")
local lager = SS:FindFirstChild("WieseLager") or Instance.new("Folder")
lager.Name, lager.Parent = "WieseLager", SS
local function gehoert(c) return table.find(string.split(c:GetAttribute("WieseFassung") or "", " "), ziel) ~= nil end
local rein, raus = 0, 0
for _, heim in { Map.Gelaende, Map.Tal.Wiese } do
	for _, c in heim:GetChildren() do
		if c:GetAttribute("WieseFassung") and not gehoert(c) then c.Parent = lager raus += 1 end
	end
end
for _, c in lager:GetChildren() do
	if gehoert(c) then
		local ort = Map
		for teil in string.gmatch(c:GetAttribute("WieseHeim"), "[^/]+") do ort = ort[teil] end
		c.Parent = ort
		rein += 1
	end
end
Map:SetAttribute("Wiese", ziel)
return ("Wiese: %s (%d Stuecke eingesetzt, %d ins Lager)"):format(ziel, rein, raus)
