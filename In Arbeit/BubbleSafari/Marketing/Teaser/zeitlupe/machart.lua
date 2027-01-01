-- "How I made my Roblox game" (fuer ../machart_bauen.py). Nach an.lua + Simulator + Playtest mit WeltTestBis = 12, alles auf dem CLIENT; nichts davon kommt ins Spiel.
-- _G.start("bau") = leere Platte -> Wiese -> Laeden/Gehege (5,6 s); _G.start("tiere") = ein Hase -> alle 90 (4,2 s); danach _G.weiter(Dauer), _G.warten()
local p = game.Players.LocalPlayer local G = p.PlayerGui local cam = workspace.CurrentCamera local V = Vector3.new local map = workspace.Map
local RS = game:GetService("RunService")
game:GetService("GuiService").TouchControlsEnabled = false
pcall(function() game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)
local D, TM = require(game.ReplicatedStorage.Daten), require(game.ReplicatedStorage.TierModelle)
local ord = Instance.new("Folder") ord.Name = "Parade" ord.Parent = workspace
local WEG = CFrame.new(0, -3000, 0)
-- Teile einteilen
local GRAS, SHOP, W0, S0 = {}, {}, 1.5, 3.5
local rnd, merk, fern = Random.new(7), {}, {}
local laden = { Grundstuecke = true, Hub = true, Wurfplatz = true, Wege = true, TrainingsGeraete = true }
local alle = map:GetDescendants() for _, x in workspace.TrainingsGeraete:GetDescendants() do table.insert(alle, x) end
for i, x in alle do if x:IsA("BasePart") then
	local cf, s, n = x.CFrame, x.Size, x.Name local z = cf.Z
	if z > 640 then table.insert(fern, { x = x, cf = cf })
	else
		local o = x while o.Parent ~= map and o.Parent ~= workspace do o = o.Parent end
		local w = math.clamp((z + 200) / 700, 0, 1) local t0, off, dr
		local k = o.Name .. math.round(cf.X / 9) .. "/" .. math.round(z / 9)
		if not merk[k] then merk[k] = { rnd:NextNumber(0, 1), V(rnd:NextNumber(-15, 15), rnd:NextNumber(70, 120), rnd:NextNumber(-10, 10)), CFrame.Angles(rnd:NextNumber(-1, 1), rnd:NextNumber(-2, 2), rnd:NextNumber(-1, 1)) } end
		local m = merk[k]
		if laden[o.Name] then
			local flach = s.Y < 2.5 and math.max(s.X, s.Z) > 12
			if o.Name == "Wege" or flach then t0 = S0 + 0.05 + 0.4 * math.clamp((z + 190) / 190, 0, 1) off = if o.Name == "Wege" then V(0, 45, 0) else V(0, -6, 0) dr = if o.Name == "Wege" then CFrame.Angles(0.5, 0, 0) else CFrame.new() else
				t0 = S0 + 0.3 + 0.75 * math.clamp((z + 170) / 170, 0, 1) + 0.35 * m[1] off = m[2] dr = m[3] end
		elseif n == "Boden" then t0 = W0 + 0.75 off = V(0, 0, 0) dr = CFrame.new()
		elseif n == "Wand" or n == "Decke" or n == "Hochebene" or s.Magnitude > 120 then
			local st = math.clamp((math.abs(cf.X) - 57) / 16, 0, 3) t0 = W0 + 0.3 + w * 0.6 + st * 0.12 off = V(0, -110, 0) dr = CFrame.new()
		else t0 = W0 + 0.75 + w * 0.45 + m[1] * 0.5 off = m[2] dr = m[3] end
		if z < -140 and cf.Y > 9 and not laden[o.Name] then t0 = 99 end table.insert(GRAS, { x = x, cf = cf, t0 = t0, off = off, dr = dr, hub = laden[o.Name] })
	end end
	if i % 8000 == 0 then task.wait() end
end
-- graue Platte mit Raster + gruene Kacheln, die zu Gras umklappen
local platten, kachel = {}, {}
for _, q in { V(-1000, 0, 800), V(1000, 0, 800), V(-1000, 0, -1200), V(1000, 0, -1200) } do
	local b = Instance.new("Part") b.Anchored = true b.CanCollide = false b.Size = V(2000, 1, 2000) b.Color = Color3.fromRGB(122, 124, 128) b.Material = Enum.Material.SmoothPlastic b.TopSurface = Enum.SurfaceType.Smooth b.Parent = ord
	local tx = Instance.new("Texture") tx.Texture = "rbxassetid://6372755229" tx.Face = Enum.NormalId.Top tx.StudsPerTileU = 16 tx.StudsPerTileV = 16 tx.Color3 = Color3.new() tx.Transparency = 0.55 tx.Parent = b
	table.insert(platten, { b, CFrame.new(q) })
end
local boden = map.Gelaende.KesselBoden:FindFirstChild("Boden") local OBEN = boden.Position.Y + boden.Size.Y / 2
local KG = 20
for ix = -7, 7 do for iz = -12, 24 do
	local b = Instance.new("Part") b.Anchored = true b.CanCollide = false b.Size = V(KG, 1, KG) b.Color = if (ix + iz) % 2 == 0 then Color3.fromRGB(112, 222, 84) else Color3.fromRGB(96, 206, 72) b.Material = Enum.Material.SmoothPlastic b.Parent = ord
	table.insert(kachel, { x = b, cf = CFrame.new(ix * KG, OBEN - 0.45, iz * KG + 30), t0 = W0 + 0.02 + math.clamp((iz * KG + 190) / 640, 0, 1) * 0.55 + 0.02 * math.abs(ix) })
end end
-- Tiere
local liste = {}
for id in D.Tiere do local ok, m = pcall(TM.bauen, id, 2, 1) if ok and m then local _, g = m:GetBoundingBox() table.insert(liste, { m = m, g = g, id = id }) end if #liste % 10 == 0 then task.wait() end end
table.sort(liste, function(a, b) return a.g.Y * a.g.X < b.g.Y * b.g.X end)
for i, e in liste do if e.id == "Wiesenhase" then table.remove(liste, i) table.insert(liste, 1, e) break end end
local z, i, reihe, hase = 150, 1, 0, nil
while i <= #liste do
	local breit = math.min(34 + reihe * 9, 88) local r, summe, tief = {}, 0, 0
	while i <= #liste and (summe + liste[i].g.X * 0.98 <= breit or #r == 0) do table.insert(r, liste[i]) summe += liste[i].g.X * 0.98 tief += liste[i].g.Z i += 1 end
	tief /= #r if reihe == 0 then r[1], r[(#r + 1) // 2] = r[(#r + 1) // 2], r[1] end
	local lu = math.min((88 - summe) / #r, 1.6) local x = -(summe + lu * (#r - 1)) / 2
	for k, e in r do local w = e.g.X * 0.98 local zz = z + tief / 2 + (k % 2) * 1.5
		e.cf = CFrame.new(x + w / 2, 0, zz) * CFrame.Angles(0, math.rad((x + w / 2) * 0.25), 0) e.t0 = 1.55 + reihe * 0.13 + rnd:NextNumber(0, 0.16) if e.id == "Wiesenhase" then hase = e e.t0 = 0 end
		e.m.Parent = ord e.m:PivotTo(WEG) x += w + lu end
	z += tief * 0.66 + 1.5 reihe += 1
end
local function weich(u) u = math.clamp(u, 0, 1) return u ^ 3 * (u * (6 * u - 15) + 10) end
local function huepf(t, h) local u = (t * 2) % 1 return h * 4 * u * (1 - u) end
local HX, HZ = -20, -150
_G.HASE = V(HX, 0, HZ)
local art, ab, fernDa = nil, 0, true
local fn = 0 local function fernStueck(anteil) local soll = math.floor(#fern * math.clamp(anteil, 0, 1)) if soll == fn then return end local a, b = {}, {} for i = math.min(fn, soll) + 1, math.max(fn, soll) do table.insert(a, fern[i].x) table.insert(b, if soll > fn then fern[i].cf else WEG) end fn = soll fernDa = soll == #fern workspace:BulkMoveTo(a, b, Enum.BulkMoveMode.FireCFrameChanged) end
local function fernSetzen(da) fn = if da then #fern else 0 if da == fernDa then return end fernDa = da local a, b = {}, {} for _, e in fern do table.insert(a, e.x) table.insert(b, if da then e.cf else WEG) end workspace:BulkMoveTo(a, b, Enum.BulkMoveMode.FireCFrameChanged) end
local gesetzt = false local function bild()
	if not art then return end
	local t = workspace:GetAttribute("ZUhr") - ab local a, b = {}, {}
	local function setz(L, d) for _, e in L do local u = math.clamp((t - e.t0) / d, 0, 1) if u >= 1 and e.fertig then continue end e.fertig = u >= 1 if e.hub then e.x.LocalTransparencyModifier = if u <= 0 then 1 else 0 end local r if u <= 0 then r = WEG elseif u >= 1 then r = e.cf else local k = 1 - (1 - u) ^ 3 r = CFrame.new(e.off * (1 - k - math.sin(math.pi * u) * 0.05 * u)) * e.cf * CFrame.new():Lerp(e.dr, 1 - k) end table.insert(a, e.x) table.insert(b, r) end end
	local h = hase.g.Y local H = math.max(h, 0.8 * hase.g.X)
	if art == "bau" then
		setz(GRAS, 0.5)
		for _, e in kachel do local u = math.clamp((t - e.t0) / 0.35, 0, 1) table.insert(a, e.x) table.insert(b, if u <= 0 or t > W0 + 1.3 then WEG else e.cf * (if e.cf.Z < -110 then CFrame.new(0, -3 * (1 - weich(u)), 0) else CFrame.new(0, math.sin(math.pi * u) * 9, 0) * CFrame.Angles(math.pi * (1 - weich(u)), 0, 0))) end
		for _, q in platten do table.insert(a, q[1]) table.insert(b, if t > W0 + 1.1 then WEG else q[2] + V(0, OBEN - 1.6, 0)) end
		if t < 0.3 then if fern[1000].x.Position.Y > -2000 then fernDa = true end fernSetzen(false) else fernStueck((t - W0 - 0.75) / 1.1) end
		for _, e in liste do if e ~= hase then e.m:PivotTo(WEG) end end
		hase.m:PivotTo(CFrame.new(HX, OBEN - 0.2 + huepf(t, if t < S0 then 1.1 else 0), HZ) * CFrame.Angles(0, math.rad(8 * math.sin(t * 3)), 0))
		local u = weich((t - 1.35) / 1.15)
		local von, zu = V(HX - 0.5 * H + 0.5 * t, 0.75 * H, HZ - 2.9 * H), V(HX, 1.15 * H, HZ)
		local hoch, zh = V(-9 + 1.6 * t, 64 - 1.1 * t, -197 + 1.5 * t), V(0, 8, -58)
		cam.CameraType = Enum.CameraType.Scriptable cam.CFrame = CFrame.lookAt(von:Lerp(hoch, u), zu:Lerp(zh, u)) cam.FieldOfView = 60 + 14 * u
	else
		if not gesetzt then gesetzt = true for _, e in GRAS do table.insert(a, e.x) table.insert(b, e.cf) end end fernSetzen(true)
		for _, e in kachel do table.insert(a, e.x) table.insert(b, WEG) end for _, q in platten do table.insert(a, q[1]) table.insert(b, WEG) end
		for _, e in liste do
			if e == hase then e.m:PivotTo(e.cf * CFrame.new(0, huepf(t, if t < 1.5 then 0.9 else 0), 0))
			else local v = math.clamp((t - e.t0) / 0.42, 0, 1) e.m:PivotTo(if v <= 0 then WEG else e.cf * CFrame.new(0, (1 - v) * -(e.g.Y + 3) * (1 - v) + math.sin(math.pi * v) * (2 + 0.45 * e.g.Y), 0)) end
		end
		local u = weich((t - 1.3) / 1.9) local q = hase.cf.Position
		cam.CameraType = Enum.CameraType.Scriptable cam.CFrame = CFrame.lookAt(V(q.X - 1.5 + 0.4 * t, 4.6, q.Z - 12):Lerp(V(0, 50, 104), u), V(q.X, 4.6, q.Z):Lerp(V(0, 10, 208), u ^ 0.8)) cam.FieldOfView = 48 + 22 * u
	end
	workspace:BulkMoveTo(a, b, Enum.BulkMoveMode.FireCFrameChanged)
end
RS:BindToRenderStep("ZZBau", 152, bild)
RS:BindToRenderStep("ZZBau2", 9500, function()
	for _, g in G:GetChildren() do if g:IsA("ScreenGui") and g.Name ~= "ZStreifen" and g.Enabled then g.Enabled = false end end
	for _, x in game.Lighting:GetChildren() do if x:IsA("DepthOfFieldEffect") then x.Enabled = false end end
	for _, x in cam:GetChildren() do if x:IsA("DepthOfFieldEffect") then x.Enabled = false end end
	bild() local r = p.Character and p.Character:FindFirstChild("HumanoidRootPart") if r and art then r.Anchored = true r.CFrame = CFrame.new(0, -150, -95) end
end)
_G.start = function(n) workspace:SetAttribute("ZDauer", 0) workspace:SetAttribute("ZF", 0.0005) task.wait(0.3) art = n ab = workspace:GetAttribute("ZUhr") workspace:SetAttribute("FahrtAb", ab) return ab end
_G.bei = function(t) ab = workspace:GetAttribute("ZUhr") - t end -- Probebild
_G.weiter = function(d) workspace:SetAttribute("ZDauer", d) workspace:SetAttribute("ZF", 0.25) end
_G.warten = function() repeat task.wait(0.05) until (workspace:GetAttribute("ZF") or 1) < 0.01 task.wait(0.25) return workspace:GetAttribute("ZUhr") end
return #GRAS, #fern, #liste
-- Ablauf: "bau" mit ZF 0.12 in zwei Aufnahmen (3,05 s und 2,8 s), "tiere" mit ZF 0.25. video_capture endet nach 30 s!
-- Von oben (o01-o12.png): Kamera FieldOfView 30, Hoehe = Laenge / 2 / tan(15 Grad) ueber der Weltmitte, lookAt mit UpVector (0, 0, 1), Atmosphere.Density 0, ExposureCompensation -0.3, je Welt 3,5 s warten.
-- Danach vor einem neuen "bau" erst 6 s am Start warten (Fernsicht tauscht grobe Teile), sonst fehlen nahe Teile im Plan.
