-- Bubble Safari: Robux-Kaeufe, Boosts und taegliche Belohnung (Script in ServerScriptService)
-- Wirkung ueber Attribute am Spieler (Pass_*, BoostGlueck, BoostTraining, SuperPuster), gelesen in Server.server.lua.
local MPS = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local PolicyService = game:GetService("PolicyService")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SSS = game:GetService("ServerScriptService")

local D = require(RS:WaitForChild("Daten"))
local S = require(RS:WaitForChild("ShopDaten"))
local Spieldaten = require(SSS:WaitForChild("Spieldaten"))
local Remotes = RS:WaitForChild("Remotes")
local function remote(name)
	local r = Remotes:FindFirstChild(name) or Instance.new("RemoteEvent")
	r.Name = name
	r.Parent = Remotes
	return r
end
local KaufStarten, TagHolen, TagErhalten, Meldung = remote("KaufStarten"), remote("TagHolen"), remote("TagErhalten"), remote("Meldung")
local RebirthFertig, StufeAuf = remote("RebirthFertig"), remote("StufeAuf")
local geaendert = SSS:FindFirstChild("DatenGeaendert") or Instance.new("BindableEvent") -- Server.server.lua rechnet neu und schickt den Status
geaendert.Name = "DatenGeaendert"
geaendert.Parent = SSS

local frisch = {} -- [player][key] = Kaufzeit: kurz nach dem Kauf kann die Abfrage noch "nein" sagen
local angebot = {} -- [player][key] = Geldmenge oder Pustkraft-Plus, das beim Klick im Shop stand

local function attribute(p, d)
	p:SetAttribute("BoostGlueck", d.Boosts.Glueck or 0)
	p:SetAttribute("BoostTraining", d.Boosts.Training or 0)
	p:SetAttribute("SuperPuster", d.SuperPuster)
	p:SetAttribute("GlueckPuster", d.GlueckPuster)
	p:SetAttribute("GlueckPusterAus", d.GlueckPusterAus)
	p:SetAttribute("TagNr", d.Taeglich.Tag)
	p:SetAttribute("TagBereit", S.heute() > d.Taeglich.Zuletzt)
end

local function warteAufDaten(p)
	local bis = os.clock() + 45
	while p.Parent and os.clock() < bis do
		local d = Spieldaten.holen(p)
		if d then return d end
		task.wait(0.25)
	end
end

-- ===== Paesse: immer live abfragen (gilt auch fuer Gratis-Probe und Rueckgabe), nie speichern =====
local function paessePruefen(p)
	local neu = false
	for _, e in S.PAESSE do
		if e.id > 0 then
			local ok, hat = pcall(MPS.UserOwnsGamePassAsync, MPS, p.UserId, e.id)
			if ok and not hat and frisch[p] and os.clock() - (frisch[p][e.key] or -999) < 180 then continue end
			if ok and p.Parent and (p:GetAttribute("Pass_" .. e.key) == true) ~= hat then
				p:SetAttribute("Pass_" .. e.key, hat)
				neu = true
			end
		end
	end
	if neu then geaendert:Fire(p) end
end

local function kommt(p)
	task.spawn(function() -- bezahlter Zufall in manchen Laendern gesperrt; ohne Antwort lieber sperren
		local ok, info
		for _ = 1, 4 do
			ok, info = pcall(PolicyService.GetPolicyInfoForPlayerAsync, PolicyService, p)
			if ok or not p.Parent then break end
			task.wait(3)
		end
		if p.Parent then p:SetAttribute("ZufallGesperrt", not ok or info.ArePaidRandomItemsRestricted == true) end
	end)
	local d = warteAufDaten(p)
	if d then attribute(p, d) end
	paessePruefen(p)
end
Players.PlayerAdded:Connect(kommt)
for _, p in Players:GetPlayers() do task.spawn(kommt, p) end
Players.PlayerRemoving:Connect(function(p) angebot[p], frisch[p] = nil, nil end)

MPS.PromptGamePassPurchaseFinished:Connect(function(p, passId, gekauft)
	if not gekauft then return end
	for _, e in S.PAESSE do
		if e.id == passId and e.id > 0 then
			frisch[p] = frisch[p] or {}
			frisch[p][e.key] = os.clock()
			p:SetAttribute("Pass_" .. e.key, true)
			geaendert:Fire(p)
			Meldung:FireClient(p, e.name .. " ist jetzt aktiv. Danke!", "gut")
		end
	end
end)

-- ===== Kaufen =====
KaufStarten.OnServerEvent:Connect(function(p, key)
	local e = type(key) == "string" and S.nachKey[key]
	if not e or not Spieldaten.holen(p) then return end
	if e.zufall and p:GetAttribute("ZufallGesperrt") ~= false then
		Meldung:FireClient(p, "In deiner Region nicht verfügbar.", "schlecht")
		return
	end
	if e.id == 0 then
		Meldung:FireClient(p, "Bald verfügbar!", "info")
		return
	end
	if e.rebirth and e.rebirth ~= Spieldaten.holen(p).Rebirth + 1 then return end -- immer nur der naechste
	if not Spieldaten.istSpeicherbar(p) then
		Meldung:FireClient(p, "Speichern geht gerade nicht, bitte kauf später.", "schlecht")
		return
	end
	if table.find(S.PAESSE, e) then
		if S.hat(p, key) then return end
		MPS:PromptGamePassPurchase(p, e.id)
	else
		angebot[p] = angebot[p] or {}
		if e.anteil then
			angebot[p][key] = select(2, S.staerkePaket(e, Spieldaten.holen(p).Stufe))
		elseif e.min then
			angebot[p][key] = S.geldMenge(e, p:GetAttribute("Einkommen"))
		end
		MPS:PromptProductPurchase(p, e.id)
	end
end)

local function gutschreiben(p, d, e)
	if e.boost then
		d.Boosts[e.boost] = (d.Boosts[e.boost] or 0) + e.sek
		Meldung:FireClient(p, e.name .. " aktiv: +" .. e.sek // 60 .. " Minuten!", "gut")
	elseif e.super then
		d.SuperPuster += e.super
		Meldung:FireClient(p, "Super-Puster bereit! Geh zum Wurfplatz.", "gut")
	elseif e.puster then
		d.GlueckPuster += e.puster
		d.GlueckPusterAus = false
		Meldung:FireClient(p, "+" .. e.puster .. " Glücks-Puster! Geh zum Wurfplatz.", "gut")
	elseif e.rebirth and d.Rebirth < #D.REBIRTH then -- gekauft: Geld und Staerke bleiben. Zaehlt immer +1, auch wenn der Spieler inzwischen selbst weiter ist
		d.Rebirth += 1
		p:SetAttribute("Rebirth", d.Rebirth)
		RebirthFertig:FireAllClients(p, d.Rebirth)
	elseif e.rebirth then -- schon alle 10 (kaum moeglich): dafuer eine Stunde Einkommen
		d.Geld += math.floor((p:GetAttribute("Einkommen") or 0) * 3600)
	elseif e.anteil then -- Staerke: nie weniger als beim Klick angezeigt; angefangene XP bleiben
		local plus
		d.Stufe, plus = S.staerkePaket(e, d.Stufe, angebot[p] and angebot[p][e.key])
		StufeAuf:FireClient(p, d.Stufe, plus)
		Meldung:FireClient(p, "+" .. D.format(plus) .. " Pustkraft!", "gut")
	else
		local menge = math.max(S.geldMenge(e, p:GetAttribute("Einkommen")), angebot[p] and angebot[p][e.key] or 0)
		d.Geld += menge
		Meldung:FireClient(p, "+$" .. D.format(menge), "gut")
	end
	if angebot[p] then angebot[p][e.key] = nil end
	attribute(p, d)
	geaendert:Fire(p)
end

remote("PusterSchalten").OnServerEvent:Connect(function(p) -- Gluecks-Puster pausieren / weiter
	local d = Spieldaten.holen(p)
	if not d or d.GlueckPuster < 1 then return end
	d.GlueckPusterAus = not d.GlueckPusterAus
	attribute(p, d)
end)

local nachId = {}
for _, e in S.ARTIKEL do if e.id > 0 then nachId[e.id] = e end end

MPS.ProcessReceipt = function(beleg)
	local NOCH_NICHT = Enum.ProductPurchaseDecision.NotProcessedYet
	local e = nachId[beleg.ProductId]
	local p = Players:GetPlayerByUserId(beleg.PlayerId)
	if not p then return NOCH_NICHT end
	if not e then
		warn("Unbekannter Artikel gekauft:", beleg.ProductId)
		return NOCH_NICHT
	end
	local d = warteAufDaten(p)
	if not d or not Spieldaten.istSpeicherbar(p) then return NOCH_NICHT end
	local id = tostring(beleg.PurchaseId)
	if not table.find(d.Kaeufe, id) then -- jede PurchaseId nur einmal gutschreiben
		table.insert(d.Kaeufe, id)
		while #d.Kaeufe > 100 do table.remove(d.Kaeufe, 1) end
		gutschreiben(p, d, e)
	end
	-- erst bestaetigen, wenn der Kauf wirklich gespeichert ist (sonst fragt Roblox spaeter noch einmal)
	return if Spieldaten.speichern(p, false) then Enum.ProductPurchaseDecision.PurchaseGranted else NOCH_NICHT
end

-- ===== Taegliche Belohnung =====
TagHolen.OnServerEvent:Connect(function(p)
	local d = Spieldaten.holen(p)
	if not d or S.heute() <= d.Taeglich.Zuletzt then return end
	local nr = d.Taeglich.Tag % 7 + 1
	local t = S.TAGE[nr]
	local text
	if t.tier then
		local voll = 0
		for _, x in d.Tiere do if not x.gehege then voll += 1 end end
		if voll >= S.rucksack(p) then
			Meldung:FireClient(p, "Rucksack voll! Mach erst einen Platz frei.", "schlecht")
			return
		end
		local art = S.tag7Tier(d.Stufe, d.Seife)
		table.insert(d.Tiere, { id = d.NaechsteId, art = art.id, groesse = t.groesse, material = 1, gehege = false })
		d.NaechsteId += 1
		d.Index[art.id] = true
		text = art.name .. " (" .. D.Groessen[t.groesse].name .. ")"
	elseif t.glueck then
		d.Boosts.Glueck = (d.Boosts.Glueck or 0) + t.glueck
		text = "x2 Glück für " .. t.glueck // 60 .. " Minuten"
	else
		local menge = S.geldMenge(t, p:GetAttribute("Einkommen"))
		d.Geld += menge
		text = "+$" .. D.format(menge)
	end
	d.Taeglich.Tag = nr
	d.Taeglich.Zuletzt = S.heute()
	attribute(p, d)
	geaendert:Fire(p)
	TagErhalten:FireClient(p, nr, text)
	Spieldaten.speichern(p, false)
end)

-- ===== Sekundentakt: Boosts laufen nur, solange man spielt =====
task.spawn(function()
	local n = 0
	while true do
		task.wait(1)
		n += 1
		for _, p in Players:GetPlayers() do
			local d = Spieldaten.holen(p)
			if not d then continue end
			for name, rest in d.Boosts do
				if rest > 0 then d.Boosts[name] = rest - 1 end
			end
			attribute(p, d)
			if n % 30 == 0 then task.spawn(paessePruefen, p) end
		end
	end
end)

-- Test-Schalter, nur in Studio: Attribut TestKauf = key schreibt einen Artikel gut, ohne Robux
if RunService:IsStudio() then
	local function test(p)
		p:GetAttributeChangedSignal("TestKauf"):Connect(function()
			local e, d = S.nachKey[p:GetAttribute("TestKauf") or ""], Spieldaten.holen(p)
			if e and d and not table.find(S.PAESSE, e) then gutschreiben(p, d, e) end
		end)
	end
	Players.PlayerAdded:Connect(test)
	for _, p in Players:GetPlayers() do test(p) end
end
print("Bubble Safari Shop bereit")
