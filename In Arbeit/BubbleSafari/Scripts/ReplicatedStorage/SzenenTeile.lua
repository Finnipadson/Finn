-- Bubble Safari: SzenenTeile (ModuleScript). Gemeinsames Werkzeug der Enthuellungs-Szenen: Flaechen im Raum und vor der Linse, Himmel mit festem Horizont, Lichtblitz, Kinobalken, fliegende Brocken, Kurven.
local T = {}
local V, C = Vector3.new, CFrame.new
local tan, rad, max, clamp = math.tan, math.rad, math.max, math.clamp
local RUNTER = CFrame.Angles(0, 0, -math.pi / 2)
local SPIEGEL = RUNTER * CFrame.Angles(math.pi, 0, 0)
T.WEG = C(0, 6000, 0) -- Parkplatz fuer gerade unsichtbare Teile
function T.ease(t, a, b)
	local x = clamp((t - a) / (b - a), 0, 1)
	return x * x * (3 - 2 * x)
end
function T.pulse(t, a, d) return if t < a then 0 else 1 - T.ease(t, a, a + d) end
function T.feder(t, a, d) -- schnellt von 0 auf 1 und federt etwas nach
	local x = (t - a) / d
	return if x <= 0 then 0 else 1 - math.exp(-5 * x) * math.cos(6.5 * x)
end
local CP = game:GetService("ContentProvider")
local da = {} -- Bild-Id -> true, sobald es wirklich gezeichnet werden kann. Ein halb geladenes Bild waere ein weisser Kasten, also bleibt es bis dahin unsichtbar
local halter = {} -- Bild-Id -> winzige Anzeige: haelt das Bild waehrend der Szene im Speicher und sagt, ob es geladen ist
local vorrat, vorratBild = {}, nil -- wie halter, aber dauerhaft ab Spielstart (T.halten)
local function bereit(id)
	local x = da[id]
	if x == true or not id or id == "" then return true end
	local l = halter[id]
	if CP:GetAssetFetchStatus(id) ~= Enum.AssetFetchStatus.Success or (l and not l.IsLoaded and not (vorrat[id] and vorrat[id].IsLoaded)) then return false end
	if not x then da[id] = os.clock() return false end
	if os.clock() - x < 0.25 then return false end -- kurz warten, bis es auf der Grafikkarte liegt
	da[id] = true
	return true
end
local function anzeigeBild(id, gui)
	local l = Instance.new("ImageLabel")
	l.BackgroundTransparency, l.BorderSizePixel, l.Image, l.ImageTransparency, l.ZIndex = 1, 0, id, 0.98, 1
	l.Size, l.Position, l.Parent = UDim2.fromOffset(2, 2), UDim2.new(0.5, 0, 0, 1), gui
	return l
end
-- Bilder ab Spielstart bereithalten (Pusten): eine frische Anzeige braucht beim allerersten Mal mehrere Sekunden, so lange bliebe die Szene ohne Himmel und Risse
function T.halten(bilder)
	if not vorratBild then
		vorratBild = Instance.new("ScreenGui")
		vorratBild.Name, vorratBild.IgnoreGuiInset, vorratBild.DisplayOrder, vorratBild.ResetOnSpawn = "SzenenVorrat", true, -6, false
		vorratBild.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
	end
	for _, id in bilder do if not vorrat[id] then vorrat[id] = anzeigeBild(id, vorratBild) end end
end
function T.neu(name, eltern, bilder)
	local ids = {}
	for _, id in bilder or {} do if not da[id] then table.insert(ids, id) end end
	if #ids > 0 then task.spawn(function() pcall(function() CP:PreloadAsync(ids) end) end) end
	-- s.vorladen = Kamera-CFrame: jedes gerade nicht gezeigte Bild haengt fast unsichtbar und klein vor der Linse.
	-- Roblox laedt Bilder erst beim Zeichnen scharf, sonst waere das Licht beim ersten Mal kurz ein eckiger Kasten.
	local s = { ordner = Instance.new("Folder"), platz = {}, plaetze = 0 }
	s.ordner.Name, s.ordner.Parent = name, eltern
	function s.teil(n, farbe, art)
		local p = Instance.new(art or "Part")
		p.Name, p.Material, p.Color, p.Transparency = n, Enum.Material.Neon, farbe, 1
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Parent = s.ordner
		return p
	end
	-- Flaeche: Beam von oben nach unten (Roblox legt die Bildhoehe entlang des Beams), jede an einem eigenen Teil (sonst sortiert Roblox sie falsch)
	function s.flaeche(bild, farbe, leucht, hell)
		local p = s.teil("Flaeche", Color3.new())
		p.Size = V(0.05, 0.05, 0.05)
		local a, b, e = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		e.Texture = if bild then bilder[bild] else ""
		e.TextureMode, e.TextureLength, e.TextureSpeed = Enum.TextureMode.Stretch, 1, 0
		e.FaceCamera, e.Segments, e.LightInfluence = false, 1, 0
		e.LightEmission, e.Brightness, e.Color = leucht or 0, hell or 1, ColorSequence.new(farbe or Color3.new(1, 1, 1))
		e.Transparency, e.Enabled = NumberSequence.new(1), false
		e.Attachment0, e.Attachment1 = a, b
		a.Parent, b.Parent, e.Parent = p, p, p
		local o = { p = p, a = a, b = b, e = e, s = 0, id = e.Texture }
		if bild and not s.platz[bild] then s.plaetze += 1 s.platz[bild] = s.plaetze o.platz = s.plaetze end
		return o
	end
	-- cf: Mitte, rechts = X, oben = Y; breit < 0 spiegelt das Bild
	function s.zeig(o, cf, breit, hoch, alpha)
		alpha = clamp(alpha, 0, 1)
		if alpha > 0.0151 and not bereit(o.id) then alpha = 0 end
		if alpha <= 0.01 and o.platz and s.vorladen then
			cf, breit, hoch, alpha = s.vorladen * C((o.platz % 6 - 2.5) * 0.9, (o.platz // 6 % 4 - 1.5) * 0.9, -5), 0.85, 0.85, 0.0151
		end
		local an = alpha > 0.01
		if o.e.Enabled ~= an then o.e.Enabled = an end
		if not an then return end
		o.p.CFrame = cf
		local dreh = if breit < 0 then RUNTER else SPIEGEL
		o.a.CFrame, o.b.CFrame = C(0, hoch / 2, 0) * dreh, C(0, -hoch / 2, 0) * dreh
		o.e.Width0, o.e.Width1 = math.abs(breit), math.abs(breit)
		if math.abs(o.s - alpha) > 0.01 then o.s = alpha o.e.Transparency = NumberSequence.new(1 - alpha) end
	end
	-- vor der Linse: Anteil des Bildschirms, x und y verschieben ihn
	function s.schirm(o, cf, fov, seiten, weit, sx, sy, alpha, x, y, dreh)
		local h = 2 * tan(rad(fov / 2)) * weit
		s.zeig(o, cf * C((x or 0) * h * seiten, (y or 0) * h, -weit) * CFrame.Angles(0, 0, dreh or 0), h * seiten * sx, h * sy, alpha)
	end
	-- Himmel: steht immer senkrecht, sein Horizont (Anteil von oben) liegt auf Augenhoehe
	function s.himmel(o, cf, fov, seiten, tief, horizont, alpha)
		local l = cf.LookVector
		local f = V(l.X, 0, l.Z).Unit
		local h = 2 * tan(rad(fov / 2)) * tief
		local hoch = h * 1.9
		s.zeig(o, CFrame.lookAlong(cf.Position + f * tief + V(0, (horizont - 0.5) * hoch, 0), f), max(h * seiten * 1.4, hoch * 1.3), hoch, alpha)
	end
	-- Lichtblitz und Kinobalken als Anzeige: eine Flaeche im Raum fehlt nach einem Schnitt ein Bild lang
	local gui = Instance.new("ScreenGui")
	gui.Name, gui.IgnoreGuiInset, gui.DisplayOrder, gui.ResetOnSpawn = "SzenenBild", true, -5, false
	gui.ScreenInsets = Enum.ScreenInsets.None -- auch unter Kerbe und Rand des Handys, sonst passen Weltpunkte nicht
	gui.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
	local function feld(ordnung)
		local f = Instance.new("Frame")
		f.BorderSizePixel, f.BackgroundColor3, f.ZIndex, f.Visible, f.Parent = 0, Color3.new(), ordnung, false, gui
		return f
	end
	halter, da = {}, {}
	for _, id in bilder or {} do
		halter[id] = anzeigeBild(id, gui)
	end
	task.spawn(function() -- von Anfang an nachsehen, sonst fehlt ein Bild beim ersten Zeigen kurz
		while gui.Parent do
			local fehlt = false
			for _, id in bilder or {} do if not bereit(id) then fehlt = true end end
			if not fehlt then return end
			task.wait()
		end
	end)
	local licht, oben, unten = feld(500), feld(501), feld(501)
	licht.Size, unten.AnchorPoint, unten.Position = UDim2.fromScale(1, 1), Vector2.new(0, 1), UDim2.fromScale(0, 1)
	-- Bild als Anzeige: behaelt seine Farbe, auch wenn die 3D-Welt grau wird. ordnung unter 500
	function s.anzeige(id, ordnung)
		local l = Instance.new("ImageLabel")
		l.BackgroundTransparency, l.BorderSizePixel, l.AnchorPoint, l.Visible = 1, 0, Vector2.new(0.5, 0.5), false
		l.Image, l.ImageTransparency, l.ZIndex, l.Parent = id, 1, ordnung, gui
		return { l = l, s = 0, z = ordnung, id = id }
	end
	function s.setz(b, x, y, breit, hoch, dreh, alpha, ordnung) -- alles in Anteilen des Bildschirms, Mitte bei x, y
		local l = b.l
		if alpha > 0.015 and not bereit(b.id) then alpha = 0.0151 end
		local an = alpha > 0.01
		if l.Visible ~= an then l.Visible = an end
		if not an then return end
		l.Position, l.Size, l.Rotation = UDim2.fromScale(x, y), UDim2.fromScale(breit, hoch), dreh
		if math.abs(b.s - alpha) > 0.004 then b.s = alpha l.ImageTransparency = 1 - math.min(1, alpha) end
		if ordnung and ordnung ~= b.z then b.z = ordnung l.ZIndex = ordnung end
	end
	function s.blitz(farbe, x, ordnung) licht.ZIndex = ordnung or 500 licht.Visible, licht.BackgroundColor3, licht.BackgroundTransparency = x > 0.01, farbe, 1 - x end
	function s.balken(seiten, x) -- x = 0..1 ausgefahren, nur im Querformat
		if seiten < 1.3 then x = 0 end
		oben.Visible, unten.Visible = x > 0.01, x > 0.01
		oben.Size = UDim2.fromScale(1, 0.09 * x)
		unten.Size = oben.Size
	end
	function s.teilchen(eltern, w)
		local e = Instance.new("ParticleEmitter")
		e.Enabled, e.LightEmission, e.LightInfluence, e.Rotation, e.RotSpeed = false, 1, 0, NumberRange.new(0, 360), NumberRange.new(-60, 60)
		for k, v in w do (e :: any)[k] = v end
		e.Parent = eltern
		return e
	end
	s.bereit = bereit
	function s.weg() s.ordner:Destroy() gui:Destroy() end
	return s
end
return T
