-- Bubble Safari: Robux-Kaeufe, Boosts und taegliche Belohnung (Script in ServerScriptService)
-- Wirkung ueber Attribute am Spieler (Pass_*, BoostGlueck, BoostTraining, SuperPuster), gelesen in Server.server.lua.
local DataStoreService = game:GetService("DataStoreService")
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
local GeschenkErhalten = remote("GeschenkErhalten")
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
	for _, ev in S.EVENTS do
		p:SetAttribute("Kugel_" .. ev.id, d.Kugeln[ev.id] or 0)
		p:SetAttribute("KugelGratis_" .. ev.id, S.eventRest(ev) > 0 and S.heute() > (d.KugelTag[ev.id] or 0))
	end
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

-- ===== Bestenliste "Robux ausgegeben" =====
local function robuxZaehlen(p, d, menge) -- Testkaeufe in Studio kosten nichts und zaehlen nicht (ausser mit TestStand, der wird nie gespeichert)
	if RunService:IsStudio() and p:GetAttribute("TestStand") == nil then return end
	d.RobuxAus += math.max(0, tonumber(menge) or 0)
end
local function paesseZaehlen(p) -- jeden selbst bezahlten Pass genau einmal; Gratis-Probe, Geschenk und der Besitzer des Spiels zaehlen nicht
	local d = Spieldaten.holen(p)
	if not d or RunService:IsStudio() or p.UserId == game.CreatorId then return end
	for _, e in S.PAESSE do
		if e.id > 0 and not d.RobuxPass[e.key] then
			local ok, info = pcall(function() return MPS:GetPassOwnershipAsync(p, e.id) end)
			if ok and type(info) == "table" and info.Owned == true and not d.RobuxPass[e.key] then
				d.RobuxPass[e.key] = true
				robuxZaehlen(p, d, e.preis)
			end
		end
	end
end

-- ===== Paesse: immer live abfragen (gilt auch fuer Gratis-Probe und Rueckgabe), nie speichern =====
local function paessePruefen(p)
	local neu = false
	local d = Spieldaten.holen(p)
	for _, e in S.PAESSE do
		if e.id > 0 then
			local ok, hat = pcall(MPS.UserOwnsGamePassAsync, MPS, p.UserId, e.id)
			if ok and not hat and frisch[p] and os.clock() - (frisch[p][e.key] or -999) < 180 then continue end
			if d and d.PassGeschenkt[e.key] then ok, hat = true, true end
			if ok and p.Parent and (p:GetAttribute("Pass_" .. e.key) == true) ~= hat then
				p:SetAttribute("Pass_" .. e.key, hat)
				neu = true
			end
		end
	end
	if neu then geaendert:Fire(p) end
end

local function hatPass(p, key) -- nur echter Besitz: wer den Pass bloss probiert, darf ihn geschenkt bekommen
	local d = Spieldaten.holen(p)
	if d and d.PassGeschenkt[key] then return true end
	local ok, info = pcall(function() return MPS:GetPassOwnershipAsync(p, S.nachKey[key].id) end)
	if ok and type(info) == "table" and info.Owned ~= nil then return info.Owned == true end
	return S.hat(p, key)
end
-- menge = Geld oder Pustkraft-Plus, das beim Klick im Shop stand (nie weniger geben). Gibt zurueck, was der Spieler bekommen hat
local function gutschreiben(p, d, e, menge, schonDa)
	local was
	if e.boost then
		d.Boosts[e.boost] = (d.Boosts[e.boost] or 0) + e.sek
		was = e.name .. ": +" .. e.sek // 60 .. " Minuten!"
	elseif e.kugeln then
		d.Kugeln[e.event] = (d.Kugeln[e.event] or 0) + e.kugeln
		was = "+" .. e.name .. "! Im Shop kannst du sie öffnen."
	elseif e.super then
		d.SuperPuster += e.super
		was = "Super-Puster bereit! Geh zum Wurfplatz."
	elseif e.puster then
		d.GlueckPuster += e.puster
		d.GlueckPusterAus = false
		was = "+" .. e.puster .. " Glücks-Puster! Geh zum Wurfplatz."
	elseif e.pass and not schonDa then -- geschenkter Pass
		d.PassGeschenkt[e.pass] = true
		p:SetAttribute("Pass_" .. e.pass, true)
		was = e.name .. " für immer!"
	elseif e.rebirth and d.Rebirth < #D.REBIRTH then -- gekauft: Geld und Staerke bleiben. Zaehlt immer +1, auch wenn der Spieler inzwischen selbst weiter ist
		d.Rebirth += 1
		p:SetAttribute("Rebirth", d.Rebirth)
		RebirthFertig:FireAllClients(p, d.Rebirth)
	elseif e.rebirth then -- schon alle 10 (kaum moeglich): dafuer eine Stunde Einkommen
		d.Geld += math.floor((p:GetAttribute("Einkommen") or 0) * 3600)
	elseif e.anteil then -- Staerke: angefangene XP bleiben
		local plus
		d.Stufe, plus = S.staerkePaket(e, d.Stufe, menge)
		StufeAuf:FireClient(p, d.Stufe, plus)
		was = "+" .. D.format(plus) .. " Pustkraft!"
	else -- Geldpaket; ein Pass, den der Beschenkte inzwischen selbst hat, wird zu drei Stunden Einkommen
		menge = math.max(S.geldMenge(if e.pass then S.nachKey.GeldGross else e, p:GetAttribute("Einkommen")), menge or 0)
		d.Geld += menge
		was = "+$" .. D.format(menge)
	end
	if was then Meldung:FireClient(p, was, "gut") end
	attribute(p, d)
	geaendert:Fire(p)
	return was or e.name
end

-- ===== Geschenke: jedes liegt erst im Postfach des Beschenkten (DataStore), dann loest es sein Server ein.
-- So kommt es auch an, wenn er gerade geht. Doppelt geht nicht: die Kauf-Nummer steht danach in seinen Kaeufen.
local postfach
do
	local ok, s = pcall(function() return DataStoreService:GetDataStore("BubbleSafariGeschenke_v1") end)
	if ok then postfach = s end
end
local function merken(d, id)
	table.insert(d.Kaeufe, id)
	while #d.Kaeufe > 100 do table.remove(d.Kaeufe, 1) end
end
local function einwerfen(userId, brief)
	return postfach ~= nil and (pcall(postfach.UpdateAsync, postfach, "Geschenke_" .. userId, function(alt)
		alt = alt or {}
		for _, b in alt do if b.id == brief.id then return alt end end
		table.insert(alt, brief)
		return alt
	end))
end
local holt = {} -- [player] = true laeuft, "nochmal" = inzwischen kam etwas dazu
local function abholen(p)
	if holt[p] then holt[p] = "nochmal" return end
	holt[p] = true
	local d = warteAufDaten(p)
	local test = RunService:IsStudio() and p:GetAttribute("TestStand") ~= nil
	if d and postfach and (test or Spieldaten.istSpeicherbar(p)) then
		local frage = Instance.new("DataStoreGetOptions")
		frage.UseCache = false
		repeat
			holt[p] = true
			local ok, liste = pcall(postfach.GetAsync, postfach, "Geschenke_" .. p.UserId, frage)
			if not ok or not p.Parent then break end
			if liste and #liste > 0 then
				local fertig = {}
				for _, b in liste do
					local e = S.nachKey[b.key]
					fertig[b.id] = true
					if e and not table.find(d.Kaeufe, "G" .. b.id) then
						local schonDa = e.pass and hatPass(p, e.pass)
						merken(d, "G" .. b.id)
						local was = gutschreiben(p, d, e, b.menge, schonDa)
						local von = Players:GetPlayerByUserId(b.von)
						GeschenkErhalten:FireClient(p, if von then von.DisplayName else nil, was)
					end
				end
				if test or Spieldaten.speichern(p, false) then -- erst leeren, wenn es sicher gespeichert ist
					pcall(postfach.UpdateAsync, postfach, "Geschenke_" .. p.UserId, function(alt)
						local rest = {}
						for _, b in alt or {} do if not fertig[b.id] then table.insert(rest, b) end end
						return rest
					end)
				end
			end
		until holt[p] ~= "nochmal"
	end
	holt[p] = nil
end

-- Bezahlten Kauf verbuchen, fuer sich selbst oder als Geschenk. false = hat nicht geklappt, spaeter noch einmal
local function verbuchen(p, d, e, id, robux)
	if table.find(d.Kaeufe, id) then return true end -- jede PurchaseId nur einmal
	local menge = angebot[p] and angebot[p][e.key]
	local an = d.GeschenkAn[e.key] or (if e.nurGeschenk then p.UserId else nil)
	if an then
		if not einwerfen(an, { id = id, key = e.key, von = p.UserId, menge = menge }) then return false end
		if table.find(d.Kaeufe, id) then return true end
		merken(d, id)
		robuxZaehlen(p, d, robux)
		d.GeschenkAn[e.key] = nil
		local x = Players:GetPlayerByUserId(an)
		Meldung:FireClient(p, if x then "Geschenk an " .. x.DisplayName .. " verschickt!" else "Geschenk verschickt!", "gut")
		if x then task.spawn(abholen, x) end
	else
		merken(d, id)
		robuxZaehlen(p, d, robux)
		gutschreiben(p, d, e, menge)
	end
	if angebot[p] then angebot[p][e.key] = nil end
	return true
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
	abholen(p)
	paesseZaehlen(p)
end
Players.PlayerAdded:Connect(kommt)
for _, p in Players:GetPlayers() do task.spawn(kommt, p) end
Players.PlayerRemoving:Connect(function(p) angebot[p], frisch[p], holt[p] = nil, nil, nil end)

MPS.PromptGamePassPurchaseFinished:Connect(function(p, passId, gekauft)
	if not gekauft then return end
	for _, e in S.PAESSE do
		if e.id == passId and e.id > 0 then
			frisch[p] = frisch[p] or {}
			frisch[p][e.key] = os.clock()
			p:SetAttribute("Pass_" .. e.key, true)
			geaendert:Fire(p)
			Meldung:FireClient(p, e.name .. " ist jetzt aktiv. Danke!", "gut")
			task.delay(10, paesseZaehlen, p) -- Roblox kennt den Kauf erst nach ein paar Sekunden; sonst beim naechsten Betreten
		end
	end
end)

-- ===== Kaufen (anId = UserId des Beschenkten, nil = fuer sich selbst) =====
local belegt, wartet = {}, {} -- [player][key]: Beleg schon da / bezahlt, aber Beleg fehlt noch
KaufStarten.OnServerEvent:Connect(function(p, key, anId)
	local e = type(key) == "string" and S.nachKey[key]
	local d = Spieldaten.holen(p)
	if not e or not d or e.alt then return end
	local function nein(t, art) Meldung:FireClient(p, t, art or "schlecht") end
	local an = p
	if anId ~= nil then
		if type(anId) ~= "number" or e.rebirth then return end
		an = Players:GetPlayerByUserId(anId)
		if not an then return nein("Der Spieler ist nicht mehr da.") end
		if an == p and not RunService:IsStudio() then return end
		if table.find(S.PAESSE, e) then e = S.nachKey["Geschenk" .. key] end
		if not Spieldaten.holen(an) or not Spieldaten.istSpeicherbar(an) then return nein(an.DisplayName .. " kann gerade nichts bekommen.") end
	elseif e.nurGeschenk then
		return
	end
	if e.zufall and (p:GetAttribute("ZufallGesperrt") ~= false or an:GetAttribute("ZufallGesperrt") ~= false) then
		return nein(if an == p then "In deiner Region nicht verfügbar." else "Das kannst du " .. an.DisplayName .. " nicht schenken.")
	end
	if e.event and S.eventRest(S.eventNach[e.event]) <= 0 then return nein("Das Event ist vorbei.") end
	if e.id == 0 then return nein("Bald verfügbar!", "info") end
	if e.rebirth and e.rebirth ~= d.Rebirth + 1 then return end -- immer nur der naechste
	if not Spieldaten.istSpeicherbar(p) then return nein("Speichern geht gerade nicht, bitte kauf später.") end
	if table.find(S.PAESSE, e) then
		if S.hat(p, key) then return end
		MPS:PromptGamePassPurchase(p, e.id)
		return
	end
	if wartet[p] and wartet[p][e.key] then return nein("Dein letzter Kauf wird noch verbucht. Warte kurz.", "info") end
	if e.pass and hatPass(an, e.pass) then return nein(an.DisplayName .. " hat das schon.", "info") end
	angebot[p] = angebot[p] or {}
	if e.anteil then
		angebot[p][e.key] = select(2, S.staerkePaket(e, Spieldaten.holen(an).Stufe))
	elseif e.min then
		angebot[p][e.key] = S.geldMenge(e, an:GetAttribute("Einkommen"))
	end
	d.GeschenkAn[e.key] = if anId then an.UserId else nil
	-- der Empfaenger muss gespeichert sein, bevor bezahlt wird
	if anId and not Spieldaten.speichern(p, false) then
		d.GeschenkAn[e.key] = nil
		return nein("Speichern geht gerade nicht, bitte kauf später.")
	end
	belegt[p] = belegt[p] or {}
	belegt[p][e.key] = nil
	MPS:PromptProductPurchase(p, e.id)
end)

remote("PusterSchalten").OnServerEvent:Connect(function(p) -- Gluecks-Puster pausieren / weiter
	local d = Spieldaten.holen(p)
	if not d or d.GlueckPuster < 1 then return end
	d.GlueckPusterAus = not d.GlueckPusterAus
	attribute(p, d)
end)

Players.PlayerRemoving:Connect(function(p) belegt[p], wartet[p] = nil, nil end)
local nachId = {}
for _, e in S.ARTIKEL do if e.id > 0 then nachId[e.id] = e end end

MPS.PromptProductPurchaseFinished:Connect(function(userId, artikelId, gekauft)
	local p, e = Players:GetPlayerByUserId(userId), nachId[artikelId]
	local d = p and Spieldaten.holen(p)
	if not d or not e then return end
	if gekauft then
		if not (belegt[p] and belegt[p][e.key]) then
			wartet[p] = wartet[p] or {}
			wartet[p][e.key] = true
		end
	else
		d.GeschenkAn[e.key] = nil
	end
end)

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
	if not verbuchen(p, d, e, id, beleg.CurrencySpent) then return NOCH_NICHT end
	belegt[p] = belegt[p] or {}
	belegt[p][e.key] = true
	if wartet[p] then wartet[p][e.key] = nil end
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

-- ===== Event-Kugeln: Gratis-Kugel am Tag, oeffnen =====
remote("KugelGratis").OnServerEvent:Connect(function(p, id)
	local d, ev = Spieldaten.holen(p), type(id) == "string" and S.eventNach[id]
	if not d or not ev or S.eventRest(ev) <= 0 or S.heute() <= (d.KugelTag[id] or 0) then return end
	d.KugelTag[id] = S.heute()
	d.Kugeln[id] = (d.Kugeln[id] or 0) + 1
	attribute(p, d)
	Meldung:FireClient(p, "+1 Gratis-Kugel! Morgen gibt es die nächste.", "gut")
end)
local oeffnen = Remotes:FindFirstChild("KugelOeffnen") or Instance.new("RemoteFunction")
oeffnen.Name = "KugelOeffnen"
oeffnen.Parent = Remotes
local rng, letzte = Random.new(), {}
Players.PlayerRemoving:Connect(function(p) letzte[p] = nil end)
oeffnen.OnServerInvoke = function(p, id)
	local d, ev = Spieldaten.holen(p), type(id) == "string" and S.eventNach[id]
	if not d or not ev then return { fehler = "Noch nicht bereit." } end
	if os.clock() - (letzte[p] or -9) < 1.5 then return { fehler = "Nicht so schnell!" } end
	if (d.Kugeln[id] or 0) < 1 then return { fehler = "Du hast keine Kugel." } end
	local voll = 0
	for _, x in d.Tiere do if not x.gehege then voll += 1 end end
	if voll >= S.rucksack(p) then return { fehler = "Rucksack voll! Mach erst einen Platz frei." } end
	letzte[p] = os.clock()
	local liste = S.eventTiere(ev)
	local art, r = liste[1], rng:NextNumber()
	for _, t in liste do
		r -= t.chance
		if r < 0 then art = t break end
	end
	if RunService:IsStudio() then -- Test-Schalter wie beim Pusten
		local ta = D.Tiere[p:GetAttribute("TestArt") or ""]
		if ta and ta.event == id then art = ta end
	end
	d.Kugeln[id] -= 1
	local tier = { id = d.NaechsteId, art = art.id, groesse = 1, material = 1, gehege = false }
	d.NaechsteId += 1
	table.insert(d.Tiere, tier)
	D.eventWerte(d.Tiere)
	local neu = not d.Index[art.id]
	d.Index[art.id] = true
	attribute(p, d)
	geaendert:Fire(p)
	return { ok = true, art = art.id, name = art.name, selten = art.selten, groesse = 1, material = 1, tierId = tier.id, neu = neu,
		einkommen = D.einkommen(tier), chance = 1 / art.chance, prozent = math.floor(art.chance * 100 + 0.5) .. " %" }
end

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
		p:GetAttributeChangedSignal("TestGeschenk"):Connect(function() -- key: sich selbst beschenken, ganzer Weg uebers Postfach (vorher TestStand setzen)
			local e, d = S.nachKey[p:GetAttribute("TestGeschenk") or ""], Spieldaten.holen(p)
			if not e or not d or p:GetAttribute("TestStand") == nil then return end
			d.GeschenkAn[e.key] = p.UserId
			local id = "Test" .. game:GetService("HttpService"):GenerateGUID(false)
			print("Geschenk-Test", verbuchen(p, d, e, id, e.preis), verbuchen(p, d, e, id, e.preis))
		end)
	end
	Players.PlayerAdded:Connect(test)
	for _, p in Players:GetPlayers() do test(p) end
end
print("Bubble Safari Shop bereit")
