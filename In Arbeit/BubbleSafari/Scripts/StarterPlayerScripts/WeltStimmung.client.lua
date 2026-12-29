-- Bubble Safari: Himmel, Licht, Teilchen und Bewegung je Welt (7-12 und aufgewertete alte Welten) (nur lokal, richtet sich nach der Kamera). Himmelsbilder: Texturen/neue_himmel.py
local Lighting, TweenService, RunService, CS = game:GetService("Lighting"), game:GetService("TweenService"), game:GetService("RunService"), game:GetService("CollectionService")
local cam = workspace.CurrentCamera
local rgb, V = Color3.fromRGB, Vector3.new
local FUNKE, BLASE = "rbxasset://textures/particles/sparkles_main.dds", "rbxassetid://93711487994021"
-- satt: Farben etwas zuruecknehmen, licht: Umgebungslicht, luft: Farbe der Ferne, dichte: wie stark; teile = Teilchen um die Kamera
-- von/bis = z-Bereich; fehlt ein Bereich, bleibt dort der normale Tageshimmel
local WELTEN = {
	{ von = 6620, bis = 7620, himmel = { seite = "133022693113860", vorn = "87003774830477", oben = "121963084872020", unten = "72030899348512" }, licht = rgb(196, 140, 120), satt = -0.3, hell = 2.3, luft = rgb(255, 130, 60), dichte = 0.2, teile = { FUNKE, rgb(255, 150, 50), 26, 0.5, V(0, 9, 0), 4 } },
	{ von = 7620, bis = 8620, himmel = { seite = "110602375310661", vorn = "113955677723965", oben = "85781636824202", unten = "99139807391387" }, licht = rgb(178, 164, 205), satt = -0.12, hell = 2.0, luft = rgb(92, 66, 130), dichte = 0.3, teile = { FUNKE, rgb(130, 255, 90), 12, 0.7, V(1, 1.5, 0), 2 } },
	{ von = 8620, bis = 9620, himmel = { seite = "111708598816862", vorn = "75229882061210", oben = "108900896413611", unten = "97273892422936" }, licht = rgb(168, 180, 212), satt = -0.12, hell = 1.9, luft = rgb(84, 112, 160), dichte = 0.26, teile = { FUNKE, rgb(190, 215, 255), 120, 0.35, V(-8, -90, 0), 0, true } },
	{ von = 9620, bis = 10620, himmel = { seite = "128963420916551", vorn = "129039066732346", oben = "137101530322415", unten = "135456902403244" }, licht = rgb(110, 178, 200), satt = -0.1, hell = 1.8, luft = rgb(26, 116, 160), dichte = 0.38, teile = { BLASE, rgb(200, 250, 255), 16, 1.2, V(0, 10, 0), 2 } },
	{ von = 10620, bis = 11620, himmel = { seite = "84137729495081", vorn = "113192417360979", oben = "107278422081055", unten = "137921614374386" }, licht = rgb(206, 150, 112), satt = -0.4, hell = 2.2, luft = rgb(255, 150, 80), dichte = 0.24, teile = { FUNKE, rgb(255, 200, 110), 24, 0.45, V(14, 1, 0), 3 } },
	{ von = 11620, bis = math.huge, himmel = { seite = "85314420698926", vorn = "107062169446335", oben = "90374508039161", unten = "82768780884703" }, licht = rgb(190, 168, 225), satt = -0.15, hell = 2.0, luft = rgb(70, 26, 120), dichte = 0.2, teile = { FUNKE, rgb(205, 120, 255), 26, 0.6, V(0, 4, 0), 3 } },
}
local PILZ = { von = 600, bis = 1400, ordner = "Pilzwald", himmel = { seite = "89828502206763", vorn = "77312150828376", oben = "92363973605757", unten = "100984770109328" }, licht = rgb(150, 172, 205), satt = -0.05, hell = 2.1, luft = rgb(96, 150, 178), dichte = 0.24, teile = { FUNKE, rgb(150, 255, 215), 26, 0.55, V(1, 2.2, 0), 4 } }
table.insert(WELTEN, PILZ)
for _, w in { -- weitere aufgewertete Welten; ohne himmel bleibt der Tageshimmel
	{ von = 25, bis = 600, ordner = "Wiese", himmel = { seite = "140151970124231", vorn = "103804590148735", oben = "129881079569587", unten = "98365758682850" }, licht = rgb(150, 152, 148), satt = 0.06, hell = 2.4, luft = rgb(150, 205, 250), dichte = 0.12, teile = { FUNKE, rgb(255, 240, 150), 18, 0.45, V(2, 1.5, 0), 5 } },
	{ von = 1400, bis = 2400, ordner = "Sumpf", himmel = { seite = "123013521455483", vorn = "130422018892580", oben = "109667182140813", unten = "105214200812530" }, licht = rgb(164, 176, 150), satt = -0.12, hell = 2.3, luft = rgb(172, 194, 130), dichte = 0.34, teile = { FUNKE, rgb(222, 255, 90), 30, 0.8, V(0.8, 1.2, 0), 6 } },
	{ von = 2400, bis = 3600, ordner = "Wueste", himmel = { seite = "87134178248275", vorn = "116273639659858", oben = "85123802893336", unten = "128456196527176" }, licht = rgb(184, 154, 156), satt = -0.18, hell = 2.4, luft = rgb(255, 180, 132), dichte = 0.2, teile = { FUNKE, rgb(255, 224, 160), 40, 0.4, V(20, 1, 0), 2 } },
	{ von = 3600, bis = 5000, ordner = "Schnee", himmel = { seite = "74879289957009", vorn = "127030920347399", oben = "114555126984407", unten = "132649011207690" }, licht = rgb(144, 164, 214), satt = 0, hell = 2.0, luft = rgb(112, 164, 214), dichte = 0.2, teile = { FUNKE, rgb(255, 255, 255), 110, 0.6, V(2, -13, 0), 2 } },
	{ von = 5000, bis = 6600, ordner = "Kristall", satt = 0, teile = { FUNKE, rgb(170, 240, 255), 34, 0.6, V(0, 2, 0), 5 } },
} do table.insert(WELTEN, w) end
local D = require(game:GetService("ReplicatedStorage"):WaitForChild("Daten"))
for _, w in WELTEN do -- Laengen kommen aus Daten (Welten koennen gekuerzt sein); die Zahlen oben gelten fuer die langen Welten
	if w.ordner then
		for _, b in D.Biome do if b.id == w.ordner then w.von, w.bis = math.max(b.von, 25), b.bis end end
	else w.von, w.bis = w.von - D.VERSATZ, w.bis - D.VERSATZ end
end
local tag = Lighting:FindFirstChildOfClass("Sky")
local atm = Lighting:FindFirstChildOfClass("Atmosphere")
local sonne = Lighting:FindFirstChildOfClass("SunRaysEffect")
local blende = Instance.new("ColorCorrectionEffect")
blende.Name, blende.Parent = "WeltBlende", Lighting
local huelle = Instance.new("Part") -- Teilchen entstehen vor der Kamera
huelle.Name, huelle.Anchored, huelle.CanCollide, huelle.CanQuery, huelle.CanTouch, huelle.CastShadow, huelle.Transparency, huelle.Size = "WeltTeilchen", true, false, false, false, false, 1, V(90, 44, 90)
for _, w in WELTEN do
	local h = w.himmel
	if h then
		local s = Instance.new("Sky")
		s.Name = "WeltHimmel"
		s.SkyboxLf, s.SkyboxRt, s.SkyboxFt = "rbxassetid://" .. h.seite, "rbxassetid://" .. h.seite, "rbxassetid://" .. h.seite
		s.SkyboxBk, s.SkyboxUp, s.SkyboxDn = "rbxassetid://" .. h.vorn, "rbxassetid://" .. h.oben, "rbxassetid://" .. h.unten -- Bk liegt in Flugrichtung (+Z)
		s.CelestialBodiesShown, s.StarCount = false, 0
		w.sky = s
	end
	local t = w.teile
	local e = Instance.new("ParticleEmitter")
	e.Texture, e.Color, e.Rate, e.Enabled = t[1], ColorSequence.new(t[2]), t[3], false
	e.Size = if t[7] then NumberSequence.new(t[4]) else NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.2, t[4]), NumberSequenceKeypoint.new(1, 0) })
	e.LightEmission, e.LightInfluence, e.Speed, e.Lifetime = 0.8, 0, NumberRange.new(0), if t[7] then NumberRange.new(0.6, 0.9) else NumberRange.new(2.5, 4.5)
	e.Acceleration, e.Speed, e.SpreadAngle = V(), NumberRange.new(t[5].Magnitude * 0.7, t[5].Magnitude * 1.2), Vector2.new(t[6] * 8, t[6] * 8)
	e.EmissionDirection = if t[7] then Enum.NormalId.Bottom elseif t[5].Y < -3 then Enum.NormalId.Bottom elseif math.abs(t[5].X) > t[5].Y then Enum.NormalId.Right else Enum.NormalId.Top
	if t[7] then e.Squash = NumberSequence.new(2.4) end
	e.Parent = huelle
	w.sender = e
end
-- ===== Umschalten =====
local jetzt = 0
local alt = { Lighting.OutdoorAmbient, Lighting.Brightness, atm and atm.Color, atm and atm.Density, atm and atm.Haze, atm and atm.Decay } -- Tageslicht vom Spielstart
local laufend = {}
local function fahre(ding, zeit, ziel)
	local tw = TweenService:Create(ding, zeit, ziel)
	table.insert(laufend, tw)
	tw:Play()
end
local function wechsel(nr, sprung)
	local w = WELTEN[nr]
	for _, tw in laufend do tw:Cancel() end -- sonst faerbt ein alter Uebergang nach
	table.clear(laufend)
	for i, q in WELTEN do q.sender.Enabled = i == nr if i ~= nr and q.sky then q.sky.Parent = nil end end
	huelle.Parent = if w then cam else nil
	if w and not w.sky then w = nil end -- nur Teilchen, sonst normaler Tag
	if w then
		if tag then tag.Parent = nil end
		w.sky.Parent = Lighting
	elseif tag then tag.Parent = Lighting end
	if sonne then sonne.Enabled = not w end
	local zeit = TweenInfo.new(if sprung then 0 else 0.7)
	fahre(Lighting, zeit, { OutdoorAmbient = if w then w.licht else alt[1], Brightness = if w then w.hell else alt[2] })
	if atm then fahre(atm, zeit, { Color = if w then w.luft else alt[3], Density = if w then w.dichte else alt[4], Haze = if w then 0.6 else alt[5], Decay = if w then w.luft else alt[6] }) end
	if w then -- kurzer Lichtwechsel beim Durchfliegen des Tors
		blende.TintColor, blende.Brightness = w.luft:Lerp(rgb(255, 255, 255), 0.35), 0.18
		fahre(blende, TweenInfo.new(0.8), { TintColor = rgb(255, 255, 255), Brightness = 0, Saturation = w.satt })
	else blende.TintColor, blende.Brightness = rgb(255, 255, 255), 0 blende.Saturation = 0 end
	jetzt = nr
end
-- ===== Inseln schweben, Quallen steigen, Blitze zucken =====
local dinge, letzteZ = {}, 0
local function neu(m)
	if not m:IsDescendantOf(workspace) then return end -- Pakete aus WeltLaden liegen kurz im PlayerGui
	local d = { art = m:GetAttribute("Bewegt"), nabe = m:GetAttribute("Nabe"), teile = {}, ab = {}, ziel = {}, takt = math.random() * 6 }
	for _, p in m:GetDescendants() do if p:IsA("BasePart") then table.insert(d.teile, p) table.insert(d.ab, p.CFrame) end end
	if d.teile[1] then d.ort = d.teile[1].Position dinge[m] = d end
end
for _, m in CS:GetTagged("NeueWeltBewegt") do if m:IsDescendantOf(workspace) then neu(m) end end
CS:GetInstanceAddedSignal("NeueWeltBewegt"):Connect(function(m) task.defer(neu, m) end)
CS:GetInstanceRemovedSignal("NeueWeltBewegt"):Connect(function(m) dinge[m] = nil end)
RunService:BindToRenderStep("WeltStimmung", Enum.RenderPriority.Last.Value + 10, function() -- nach allen Kamera-Skripten
	local ort = cam.CFrame.Position
	local nr, z = 0, cam:GetAttribute("StimmungZ") or ort.Z -- Enthuellungs-Szenen halten die Stimmung ihrer Welt fest
	for i, w in WELTEN do if z >= w.von and z < w.bis then nr = i break end end
	if nr > 0 and WELTEN[nr].ordner and not (workspace.Map:FindFirstChild("WeltPlus") and workspace.Map.WeltPlus:FindFirstChild(WELTEN[nr].ordner)) then nr = 0 end -- Aufwertung ausgebaut: alter Himmel
	if nr ~= jetzt then wechsel(nr, math.abs(z - letzteZ) > 150) end
	letzteZ = z
	if nr > 0 then huelle.CFrame = CFrame.new(ort + cam.CFrame.LookVector * V(1, 0, 1) * 42) end
	local t = os.clock()
	local hell = false
	for _, d in dinge do
		if math.abs(d.ort.Z - ort.Z) < 700 then
			if d.art == "Blitz" then
				local an = (t + d.takt) % 3.4 < 0.28 and (t * 17) % 1 < 0.7
				for _, p in d.teile do p.Transparency = if an then 0 else 1 end
				hell = hell or (an and nr == 3)
			elseif d.art == "Muehle" then
				local dreh = d.nabe * CFrame.Angles(0, 0, t * 0.7) * d.nabe:Inverse()
				for i, a in d.ab do d.ziel[i] = dreh * a end
				workspace:BulkMoveTo(d.teile, d.ziel, Enum.BulkMoveMode.FireCFrameChanged)
			elseif d.art == "Falter" then -- flattert im Kreis
				local w = t * 0.7 + d.takt
				local koerper = CFrame.new(d.ort + V(math.cos(w) * 7, math.sin(t * 1.9 + d.takt) * 2, math.sin(w) * 7)) * CFrame.Angles(0, -w, 0)
				local schlag = math.sin(t * 9 + d.takt) * 0.8 + 0.25
				for i, a in d.ab do d.ziel[i] = koerper * CFrame.Angles(0, 0, if i == 1 then schlag else math.pi - schlag) * d.nabe:Inverse() * a end
				workspace:BulkMoveTo(d.teile, d.ziel, Enum.BulkMoveMode.FireCFrameChanged)
			else
				local hub = if d.art == "Qualle" then CFrame.new(0, math.sin(t * 0.9 + d.takt) * 6, 0) else CFrame.new(0, math.sin(t * 0.5 + d.takt) * 2.5, 0)
				for i, a in d.ab do d.ziel[i] = hub * a end
				workspace:BulkMoveTo(d.teile, d.ziel, Enum.BulkMoveMode.FireCFrameChanged)
			end
		end
	end
	if nr == 3 then Lighting.ExposureCompensation = if hell then 0.45 else 0 elseif Lighting.ExposureCompensation == 0.45 then Lighting.ExposureCompensation = 0 end
end)
-- Himmelsbilder in Ruhe vorladen, damit am Tor nichts nachlaedt
task.delay(12, function()
	local l = {}
	for _, w in WELTEN do if w.sky then table.insert(l, w.sky) end end
	pcall(function() game:GetService("ContentProvider"):PreloadAsync(l) end)
end)
