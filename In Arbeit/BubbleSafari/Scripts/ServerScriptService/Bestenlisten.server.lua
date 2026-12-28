-- Bubble Safari: Bestenlisten fuer alle Server: Spielzeit und ausgegebene Robux (Script in ServerScriptService)
-- Die Wahrheit steht in den Spielerdaten (Spielzeit in Sekunden, RobuxAus). Hier wird nur gezaehlt, in OrderedDataStores kopiert
-- (Schluessel = UserId, passt so auch zur Roblox-eigenen Rangliste) und auf die Tafeln geschrieben.
-- Tafeln: Bauen/BestenlistenBauen.lua. In Studio eigene Stores, damit Tests nicht in der echten Liste landen.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local SSS = game:GetService("ServerScriptService")
local UserService = game:GetService("UserService")

local D = require(game:GetService("ReplicatedStorage"):WaitForChild("Daten"))
local Spieldaten = require(SSS:WaitForChild("Spieldaten"))
local Hub = workspace:WaitForChild("Map"):WaitForChild("Hub")

local PLAETZE = 5
local TAKT = 10 -- s: Spielzeit zaehlen
local LESEN = 60 -- s: Listen neu holen
local SCHREIBEN = 120 -- s: eigene Werte hochladen
local ROBUX = utf8.char(0xE002)

local function zeitText(min)
	if min < 60 then return min .. "m" end
	local h = min // 60
	return if h < 100 then h .. "h " .. min % 60 .. "m" else D.format(h) .. "h"
end

local LISTEN = {
	{ tafel = "BestenlisteZeit", store = "BestenlisteSpielzeit_v1", titel = "SPIELZEIT", farbe = Color3.fromRGB(110, 215, 255),
		wert = function(d) return math.floor(d.Spielzeit / 60) end, text = zeitText },
	{ tafel = "BestenlisteRobux", store = "BestenlisteRobux_v1", titel = "TOP-SPENDER", farbe = Color3.fromRGB(120, 255, 130),
		wert = function(d) return math.floor(d.RobuxAus) end, text = function(n) return ROBUX .. " " .. D.format(n) end },
}

-- ===== Tafeln =====
local function label(eltern, x, breite, seite, farbe)
	local t = Instance.new("TextLabel")
	t.Position, t.Size = UDim2.fromScale(x, 0), UDim2.fromScale(breite, 1)
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.FredokaOne
	t.TextScaled = true
	t.TextXAlignment = seite
	t.TextColor3 = farbe
	t.Text = ""
	local st = Instance.new("UIStroke")
	st.Thickness, st.Color = 4, Color3.fromRGB(40, 40, 60)
	st.Parent = t
	t.Parent = eltern
	return t
end
local function reihe(sg, y, hoehe)
	local f = Instance.new("Frame")
	f.BackgroundTransparency = 1
	f.Position, f.Size = UDim2.fromScale(0.03, y), UDim2.fromScale(0.94, hoehe)
	f.Parent = sg
	return f
end
local WEISS = Color3.new(1, 1, 1)
for _, l in LISTEN do
	l.werte, l.gesendet, l.reihen = {}, {}, {}
	local ok, s = pcall(function() return DataStoreService:GetOrderedDataStore(l.store .. (if RunService:IsStudio() then "_Studio" else "")) end)
	if ok then l.daten = s end
	local bl = Hub:WaitForChild(l.tafel, 20)
	local tafel = bl and bl:WaitForChild("Tafel", 10)
	if tafel then
		local sg = Instance.new("SurfaceGui")
		sg.Face = Enum.NormalId.Front
		sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		sg.PixelsPerStud = 50
		sg.Parent = tafel
		label(reihe(sg, 0.03, 0.15), 0, 1, Enum.TextXAlignment.Center, l.farbe).Text = l.titel
		for i = 1, PLAETZE do
			local f = reihe(sg, 0.22 + (i - 1) * 0.15, 0.115)
			l.reihen[i] = { name = label(f, 0, 0.62, Enum.TextXAlignment.Left, WEISS), wert = label(f, 0.65, 0.35, Enum.TextXAlignment.Right, l.farbe) }
		end
	end
end

-- ===== Namen (einmal je Spieler nachschlagen) =====
local namen = {}
local function namenHolen(ids)
	local fehlt = {}
	for _, id in ids do
		local p = Players:GetPlayerByUserId(id)
		if p then namen[id] = p.DisplayName elseif not namen[id] then table.insert(fehlt, id) end
	end
	if #fehlt == 0 then return end
	local ok, infos = pcall(UserService.GetUserInfosByUserIdsAsync, UserService, fehlt)
	if ok then for _, u in infos do namen[u.Id] = u.DisplayName end end
end

local function zeigen(l)
	local w = table.clone(l.werte)
	for _, p in Players:GetPlayers() do -- wer hier spielt, ist sofort aktuell
		local d = Spieldaten.holen(p)
		if d then w[p.UserId] = math.max(w[p.UserId] or 0, l.wert(d)) end
	end
	local ids = {}
	for id, n in w do if n > 0 then table.insert(ids, id) end end
	table.sort(ids, function(a, b) return if w[a] == w[b] then a < b else w[a] > w[b] end)
	for i = #ids, PLAETZE + 1, -1 do ids[i] = nil end
	namenHolen(ids)
	for i, r in l.reihen do
		local id = ids[i]
		r.name.Text = if id then i .. ". " .. (namen[id] or "Unbekannt") elseif i == 1 then "Noch niemand" else ""
		r.wert.Text = if id then l.text(w[id]) else ""
	end
end

local function lesen(l)
	if not l.daten then return end
	local ok, seiten = pcall(function() return l.daten:GetSortedAsync(false, PLAETZE) end)
	if not ok then return end -- alte Werte stehen lassen
	local neu = {}
	for _, e in seiten:GetCurrentPage() do
		local id = tonumber(e.key)
		if id then neu[id] = e.value end
	end
	l.werte = neu
end

local function schreiben(userId, d)
	if userId <= 0 then return end -- Testspieler in Studio
	for _, l in LISTEN do
		local n = l.wert(d)
		if l.daten and n > 0 and l.gesendet[userId] ~= n then
			local ok = pcall(function() l.daten:SetAsync(tostring(userId), n) end)
			if ok then l.gesendet[userId] = n end
		end
	end
end

-- ===== Zaehlen =====
local letzteDaten = {} -- [player] = Daten: beim Gehen ist der Cache von Spieldaten vielleicht schon leer
Players.PlayerRemoving:Connect(function(p)
	local d = letzteDaten[p]
	letzteDaten[p] = nil
	if d and p:GetAttribute("TestStand") == nil then schreiben(p.UserId, d) end
	for _, l in LISTEN do l.gesendet[p.UserId] = nil end
end)

task.spawn(function()
	local vorher, naechstesLesen, naechstesSchreiben = os.clock(), 0, os.clock() + 30
	while true do
		local jetzt = os.clock()
		for _, p in Players:GetPlayers() do
			local d = Spieldaten.holen(p)
			if d and letzteDaten[p] == d then d.Spielzeit += jetzt - vorher end -- erst ab dem zweiten Mal, sonst zaehlt die Ladezeit mit
			letzteDaten[p] = d
		end
		vorher = jetzt
		if jetzt >= naechstesSchreiben then
			naechstesSchreiben = jetzt + SCHREIBEN
			for p, d in table.clone(letzteDaten) do
				if Spieldaten.istSpeicherbar(p) then task.spawn(schreiben, p.UserId, d) end
			end
		end
		if jetzt >= naechstesLesen then
			naechstesLesen = jetzt + LESEN
			for _, l in LISTEN do task.spawn(function() lesen(l) zeigen(l) end) end
		else
			for _, l in LISTEN do task.spawn(zeigen, l) end
		end
		task.wait(TAKT)
	end
end)
