-- Bubble Safari: Hintergrundmusik (LocalScript in StarterPlayerScripts)
-- Zufaellige Reihenfolge, weiche Uebergaenge. Wird bei Pusten, Flug und Enthuellung automatisch leiser. Aus: Einstellung "MusikAus" (Attribut am Spieler, setzt Client.client.lua).
local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")
local Lighting = game:GetService("Lighting")
local spieler = Players.LocalPlayer

-- { Nummer, mittlere Lautstaerke der Aufnahme (RMS, gemessen), Stille am Ende in s }. Alle von APMOfficial (Creator Store, frei nutzbar in Roblox).
local STUECKE = {
	{ 9039988325, 0.123, 5.0 }, -- All Good Things (ohne Pfeifen)
	{ 9039993963, 0.136, 5.3 }, -- Good Times Ahead (ohne Pfeifen)
	{ 9039993046, 0.140, 3.0 }, -- No Worries (ohne Pfeifen)
	{ 9038763000, 0.182, 1.2 }, -- Sunshine Lover
	{ 9038761821, 0.174, 2.0 }, -- Kidding
	{ 9038762594, 0.188, 2.8 }, -- Sunflower Song
	{ 9038762538, 0.139, 4.4 }, -- Easy Uke
}
local LAUT = 0.05 -- so laut klingt jedes Stueck im Mittel (RMS)
local BLENDE = 3 -- s, Uebergang zwischen zwei Stuecken
-- Farbeffekte in Lighting zeigen, was gerade laeuft -> Anteil der Lautstaerke
local LEISER = { FlugFarbe = 0.45, EnthuellungsFarbe = 0.12, SpezialFarbe = 0.05, TrefferFarbe = 0.35, DivineFarbe = 0.05 }

local ordner = Instance.new("Folder")
ordner.Name, ordner.Parent = "Musik", SoundService
local ausgang = Instance.new("AudioDeviceOutput")
ausgang.Player, ausgang.Parent = spieler, ordner
local regler = Instance.new("AudioFader") -- Gesamtlautstaerke
regler.Volume, regler.Parent = 0, ordner
local function kabel(von, nach)
	local w = Instance.new("Wire")
	w.SourceInstance, w.TargetInstance, w.Parent = von, nach, ordner
end
kabel(regler, ausgang)
local decks = {}
for i = 1, 2 do
	local p = Instance.new("AudioPlayer")
	p.Name, p.Volume, p.Parent = "Deck" .. i, 0, ordner
	kabel(p, regler)
	decks[i] = { p = p, blende = 0, stueck = nil }
end

local stapel, zuletzt, jetzt = {}, nil, 1
local function naechstes() -- jedes Stueck einmal, dann neu mischen; nie zweimal hintereinander dasselbe
	if #stapel == 0 then
		stapel = table.clone(STUECKE)
		Random.new():Shuffle(stapel)
		if stapel[#stapel] == zuletzt then stapel[1], stapel[#stapel] = stapel[#stapel], stapel[1] end
	end
	zuletzt = table.remove(stapel)
	return zuletzt
end
local function auflegen(deck)
	deck.stueck, deck.seit, deck.blende, deck.laeuft = naechstes(), os.clock(), 0, false
	deck.p:Stop()
	deck.p.Volume = 0
	deck.p.Asset = "rbxassetid://" .. deck.stueck[1]
	deck.p.TimePosition = 0
end

local function zum(wert, ziel, schritt) return if wert < ziel then math.min(ziel, wert + schritt) else math.max(ziel, wert - schritt) end
local anteil = 0
while true do
	local dt = task.wait(0.05)
	local aus = spieler:GetAttribute("MusikAus")
	if aus == nil then continue end -- Spielstand noch nicht geladen
	local ziel = if aus then 0 else 1
	if not aus then for name, x in LEISER do if x < ziel and Lighting:FindFirstChild(name) then ziel = x end end end
	anteil = zum(anteil, ziel, dt / (if ziel < anteil then 0.4 else 1.6)) -- schnell leiser, langsam wieder lauter
	regler.Volume = anteil * anteil * (3 - 2 * anteil)
	if aus and anteil == 0 then
		for _, d in decks do if d.p.IsPlaying then d.p:Stop() end end
		continue
	end
	local d = decks[jetzt]
	if not d.stueck then auflegen(d) end
	if not d.p.IsPlaying and d.p.IsReady then -- Start, oder Musik war aus
		if d.laeuft and d.p.TimePosition >= d.p.TimeLength - 0.5 then d.p.TimePosition = 0 end
		d.p:Play()
		d.laeuft = true
	end
	local ende = d.p.TimeLength - d.stueck[3] - BLENDE
	if (d.laeuft and d.p.TimeLength > 10 and d.p.TimePosition >= ende) or (not d.laeuft and os.clock() - d.seit > 15) then -- zu Ende, oder laedt nicht
		jetzt = 3 - jetzt
		auflegen(decks[jetzt])
	end
	for i, x in decks do
		if not x.stueck then continue end
		if x.laeuft then x.blende = zum(x.blende, if i == jetzt then 1 else 0, dt / BLENDE) end
		x.p.Volume = LAUT / x.stueck[2] * math.sin(x.blende * math.pi / 2)
		if i ~= jetzt and x.blende == 0 and x.p.IsPlaying then x.p:Stop() end
	end
end
