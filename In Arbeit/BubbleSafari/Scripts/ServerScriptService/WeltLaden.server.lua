-- Bubble Safari: Welten nach Reichweite laden (Ladezeit + Speicher am Handy). Beim Beitritt bekommt jeder nur Start + Welt 1..VORN,
-- den Rest schickt dieses Skript in kleinen Paketen, Welt fuer Welt, bis zur Reichweite des Spielers + 1 Welt Reserve. Gegenstueck: Fernsicht.client.lua
-- Weg eines Pakets: Ordner in den PlayerGui (sieht nur dieser Spieler) -> Client kopiert die Teile in seine Karte -> meldet die Nummer -> Server loescht das Paket.
-- In Studio (Edit) bleibt die ganze Karte in workspace.Map; ausgelagert wird nur im laufenden Spiel.
-- Studio-Test: workspace-Attribut WeltTestBis = 4..12 ersetzt die Reichweite. Fortschritt: Spieler-Attribut WeltenDa (letzte fertige Welt).
local RS, Players, RunService = game:GetService("ReplicatedStorage"), game:GetService("Players"), game:GetService("RunService")
local D = require(RS:WaitForChild("Daten"))
local map = workspace:WaitForChild("Map")
local VORN, JE_PAKET = 4, 250
local ENDE = #D.Biome
local GRENZE = D.Biome[VORN].bis
local UEBER = 12 -- Tore und Raender ragen etwas in die Welt davor

local lager = Instance.new("Folder")
lager.Name = "WeltLager"
local pakete, offen = {}, {} -- pakete[welt] = { Ordner, ... }; offen[welt] = { ordner, n, gruppen = { [Pfad] = Folder } }
local nummer = 0
for w = VORN + 1, ENDE do pakete[w] = {} end

local function vorneZ(o) -- kleinstes z aller Teile
	local z = math.huge
	local teile = o:GetDescendants()
	table.insert(teile, o)
	for _, p in teile do
		if p:IsA("BasePart") then
			local c, g = p.CFrame, p.Size
			z = math.min(z, p.Position.Z - (math.abs(c.RightVector.Z) * g.X + math.abs(c.UpVector.Z) * g.Y + math.abs(c.LookVector.Z) * g.Z) / 2)
		end
	end
	return z
end
local function einpacken(o, w, pfad)
	local a = offen[w]
	if not a or a.n >= JE_PAKET then
		nummer += 1
		a = { ordner = Instance.new("Folder"), n = 0, gruppen = {} }
		a.ordner.Name = "WeltPaket"
		a.ordner:SetAttribute("Nr", nummer)
		a.ordner.Parent = lager
		offen[w] = a
		table.insert(pakete[w], a.ordner)
	end
	local g = a.gruppen[pfad]
	if not g then
		g = Instance.new("Folder")
		g:SetAttribute("Pfad", pfad)
		g.Parent = a.ordner
		a.gruppen[pfad] = g
	end
	a.n += 1 + #o:GetDescendants()
	o.Parent = g
end
local function durchsuchen(ordner, pfad) -- Ordner bleiben (leer) stehen, alles andere zieht als Ganzes um
	for _, o in ordner:GetChildren() do
		if o:IsA("Folder") then
			durchsuchen(o, pfad .. "/" .. o.Name)
		else
			local z = vorneZ(o)
			if z ~= math.huge and z + UEBER >= GRENZE then
				local w = ENDE
				for i = VORN + 1, ENDE do if z + UEBER < D.Biome[i].bis then w = i break end end
				einpacken(o, w, pfad)
			end
		end
	end
end
for _, name in { "Tal", "Gelaende", "Seiten_Gemalt", "WeltPlus", "NeueWelten" } do
	local o = map:FindFirstChild(name)
	if o then durchsuchen(o, name) end
end
for _, liste in pakete do for _, p in liste do p:SetAttribute("Anzahl", #p:GetDescendants()) end end
lager.Parent = game:GetService("ServerStorage")

local meldung = Instance.new("RemoteEvent")
meldung.Name = "WeltPaket"
local bereit, da = {}, {} -- da[Spieler] = zuletzt gemeldete Paketnummer
local function sollBis(p)
	if RunService:IsStudio() then
		local t = workspace:GetAttribute("WeltTestBis")
		if bereit[p] == "alle" then return ENDE elseif t then return t end
	end
	local stufe = p:GetAttribute("Stufe")
	if not stufe then return VORN end -- Spielstand laedt noch
	local biom = D.biomBei(D.landeWeite(D.pustkraft(stufe), p:GetAttribute("Seife") or 1))
	return math.clamp((table.find(D.Biome, biom) or ENDE) + 1, VORN, ENDE)
end
local function schicken(p, paket)
	local nr = paket:GetAttribute("Nr")
	while p.Parent and da[p] ~= nr do
		local gui = p:FindFirstChildOfClass("PlayerGui")
		if not gui then task.wait(0.5) continue end
		local kopie = paket:Clone()
		kopie.Parent = gui
		local t0 = os.clock()
		repeat task.wait() until da[p] == nr or not p.Parent or not kopie.Parent or os.clock() - t0 > 60 -- Paket weg (Figur neu gestartet) oder nach 60 s: neu schicken
		kopie:Destroy()
	end
end
meldung.OnServerEvent:Connect(function(p, was)
	if type(was) == "number" then da[p] = was return end
	if was == "alle" and RunService:IsStudio() then bereit[p] = "alle" return end
	if was ~= "bereit" or bereit[p] then return end
	bereit[p] = true
	p:SetAttribute("WeltenDa", VORN)
	for w = VORN + 1, ENDE do
		while p.Parent and w > sollBis(p) do task.wait(0.5) end
		for _, paket in pakete[w] do schicken(p, paket) end
		if not p.Parent then return end
		p:SetAttribute("WeltenDa", w)
	end
end)
Players.PlayerRemoving:Connect(function(p) task.defer(function() bereit[p], da[p] = nil, nil end) end)
meldung.Parent = RS
print(string.format("Bubble Safari Welten: %d Pakete fuer Welt %d-%d", nummer, VORN + 1, ENDE))
