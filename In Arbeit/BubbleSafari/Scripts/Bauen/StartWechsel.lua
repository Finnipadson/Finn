-- Bubble Safari: Waende am Startplatz umschalten (Edit-Modus). Aufruf: loadstring(quelltext)("alt" | "gemalt"); vorher einmal StartSeiten.lua
-- Alte Teile tragen StartFassung = "alt", Unbenutztes liegt in ServerStorage.StartLager (nicht loeschen). Tropfen wechseln nur die Farbe.
local ziel = ...
assert(ziel == "alt" or ziel == "gemalt", "alt oder gemalt angeben")
local SS, Map = game:GetService("ServerStorage"), workspace.Map
local lager = SS.StartLager
local von, nach = if ziel == "alt" then lager else Map.Gelaende, if ziel == "alt" then Map.Gelaende else lager
local n = 0
for _, p in von:GetChildren() do
	if p:GetAttribute("StartFassung") == "alt" then p.Parent = nach n += 1 end
end
local neu = Map:FindFirstChild("Start_Gemalt") or lager:FindFirstChild("Start_Gemalt")
neu.Parent = if ziel == "alt" then lager else Map
for _, p in Map.Gelaende:GetChildren() do
	local c = p:GetAttribute(if ziel == "alt" then "StartFarbeAlt" else "StartFarbeGemalt")
	if c then p.Color = c end
end
-- Stirnseiten der Schlucht-Stufen (liegen evtl. gerade im SeitenLager)
local seiten = Map:FindFirstChild("Seiten_Gemalt") or SS.SeitenLager:FindFirstChild("Seiten_Gemalt")
if seiten then
	for _, w in seiten:GetChildren() do
		local b = w:FindFirstChild("StartBild")
		if b then
			b.Transparency = if ziel == "alt" then 1 else 0
			for _, t in w:GetChildren() do if t.Name == "ErdTextur" then t.Transparency = if ziel == "alt" then 0 else 1 end end
		end
	end
end
Map:SetAttribute("Start", ziel)
return ("Startplatz: %s (%d alte Teile bewegt)"):format(ziel, n)
