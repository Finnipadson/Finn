-- Bubble Safari: Seiten der Schlucht umschalten (Edit-Modus). Aufruf: loadstring(quelltext)("alt" | "gemalt"); vorher einmal WeltenSeiten.lua
-- Alte Teile tragen SeitenFassung = "alt", Unbenutztes liegt in ServerStorage.SeitenLager (nicht loeschen). Tropfen wechseln nur die Farbe.
local ziel = ...
assert(ziel == "alt" or ziel == "gemalt", "alt oder gemalt angeben")
assert(workspace.Map:GetAttribute("Laengen") ~= "kurz", "erst WeltenKuerzen auf lang stellen")
local SS, Map = game:GetService("ServerStorage"), workspace.Map
assert(ziel == "alt" or Map:GetAttribute("Wiese") ~= "neu", "gemalte Seiten passen nicht zur Bauernhof-Wiese: erst WieseWechsel auf boden oder alt")
local lager = SS.SeitenLager
local von, nach = if ziel == "alt" then lager else Map.Gelaende, if ziel == "alt" then Map.Gelaende else lager
local n = 0
for _, p in von:GetChildren() do
	if p:GetAttribute("SeitenFassung") == "alt" then p.Parent = nach n += 1 end
end
local neu = Map:FindFirstChild("Seiten_Gemalt") or lager:FindFirstChild("Seiten_Gemalt")
neu.Parent = if ziel == "alt" then lager else Map
for _, p in Map.Gelaende:GetChildren() do
	local c = p:GetAttribute(if ziel == "alt" then "FarbeAlt" else "FarbeGemalt")
	if c then p.Color = c end
end
Map:SetAttribute("Seiten", ziel)
return ("Seiten: %s (%d alte Teile bewegt)"):format(ziel, n)
