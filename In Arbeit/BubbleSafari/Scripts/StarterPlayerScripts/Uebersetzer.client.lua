-- Bubble Safari: Uebersetzer (LocalScript). Zeigt alle Texte (Fenster, Schilder, Tastenhinweise) in der Sprache des Spielers. Woerterbuch: ReplicatedStorage.Sprache
-- Labels mit Attribut "Roh" (Spielernamen) bleiben, wie sie sind. Studio-Test: Attribut TestSprache = "en" / "de" am Spieler.
local spieler = game:GetService("Players").LocalPlayer
local Sprache = require(game:GetService("ReplicatedStorage"):WaitForChild("Sprache"))
local deutsch = Sprache.deutsch(spieler)
local bekannt = setmetatable({}, { __mode = "k" }) -- [Objekt] = { Eigenschaft = { deutscher Text, gezeigter Text } }

local function zeigen(o, e)
	local b, t = bekannt[o][e], o[e]
	if t ~= b[2] then b[1] = t end -- das Spiel hat einen neuen Text gesetzt
	local soll = if deutsch or o:GetAttribute("Roh") then b[1] else Sprache.englisch(b[1])
	b[2] = soll
	if t ~= soll then o[e] = soll end
end
local function neu(o)
	local eigen = if o:IsA("TextLabel") or o:IsA("TextButton") then { "Text" } elseif o:IsA("ProximityPrompt") then { "ActionText", "ObjectText" } else nil
	if not eigen or bekannt[o] or o:FindFirstAncestor("WeltPaket") then return end -- Pakete aus WeltLaden: erst die Kopie in der Karte uebersetzen
	bekannt[o] = {}
	for _, e in eigen do
		bekannt[o][e] = {}
		o:GetPropertyChangedSignal(e):Connect(function() zeigen(o, e) end)
		zeigen(o, e)
	end
end
for _, ort in { spieler:WaitForChild("PlayerGui"), workspace } do
	ort.DescendantAdded:Connect(neu)
	for _, o in ort:GetDescendants() do neu(o) end
end

local function wechsel()
	local d = Sprache.deutsch(spieler)
	if d == deutsch then return end
	deutsch = d
	for o, liste in bekannt do
		for e in liste do zeigen(o, e) end
	end
end
spieler:GetPropertyChangedSignal("LocaleId"):Connect(wechsel)
spieler:GetAttributeChangedSignal("TestSprache"):Connect(wechsel)
