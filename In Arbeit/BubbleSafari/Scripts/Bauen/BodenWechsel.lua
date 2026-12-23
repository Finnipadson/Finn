-- Bubble Safari: Boden von Pilzwald, Sumpf, Wueste, Schnee, Kristall umschalten (Edit-Modus). Aufruf: loadstring(quelltext)("alt" | "gemalt")
-- (Blumenwiese: WieseWechsel.lua.) Attribut BodenFassung = "alt"/"gemalt", BodenHeim = Ordner unter Map.Tal. Unbenutztes liegt in ServerStorage.BodenLager.
local ziel = ...
assert(ziel == "alt" or ziel == "gemalt", "alt oder gemalt angeben")
assert(workspace.Map:GetAttribute("Laengen") ~= "kurz", "erst WeltenKuerzen auf lang stellen")
local SS, Tal = game:GetService("ServerStorage"), workspace.Map.Tal
local lager = SS:FindFirstChild("BodenLager") or Instance.new("Folder")
lager.Name, lager.Parent = "BodenLager", SS
local rein, raus = 0, 0
for _, n in { "Pilzwald", "Sumpf", "Wueste", "Schnee", "Kristall" } do
	for _, heim in { Tal[n], Tal[n].BodenDeko } do
		for _, c in heim:GetChildren() do
			local f = c:GetAttribute("BodenFassung")
			if f and f ~= ziel then c.Parent = lager raus += 1 end
		end
	end
end
for _, c in lager:GetChildren() do
	if c:GetAttribute("BodenFassung") == ziel then
		local ort = Tal
		for teil in string.gmatch(c:GetAttribute("BodenHeim"), "[^/]+") do ort = ort[teil] end
		c.Parent = ort
		rein += 1
	end
end
workspace.Map:SetAttribute("Boeden", ziel)
return ("Boeden: %s (%d Stuecke eingesetzt, %d ins Lager)"):format(ziel, rein, raus)
