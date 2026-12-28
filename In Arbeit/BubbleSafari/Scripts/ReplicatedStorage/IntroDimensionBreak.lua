-- Bubble Safari: IntroDimensionBreak (ModuleScript). Anfang der Enthuellung "Dimensionsbruch", bildschirmfuellend:
-- 1) die Blase wird in einen Riss gesaugt, 2) der ganze Bildschirm springt in drei Schlaegen wie Glas, 3) er zerbricht und man steht in der anderen Dimension: das Tier kommt als riesiger Schatten naeher,
-- 4) es springt auf die Kamera zu und bricht mit dem Glas zurueck in die Welt. Idee und Toene aus der ZIP des Users (Konzepte/prompts-reveals/1-dimensionsbruch.txt), Bild selbst gebaut (UI/szene_dimension_bauen.py, UI/szene_riss_bauen.py).
-- Die Dimension liegt HOCH ueber der Karte (versatz), sonst wuerde der Boden den Himmel verdecken; der Wechsel ist ein harter Schnitt unter dem Lichtblitz. Blase, Tier und Kamera fuehrt der PetRevealController,
-- er bekommt aus :step() die Werte und ruft nach der Kamera :bild(cf, fov, seiten), das die Flaechen genau vor die Linse legt.
local M = { Handover = 5.2, Duration = 6.3,
	-- Zeit, Ton, Lautstaerke (nil = K.SZENE.laut), Tonhoehe
	Cues = { { 0.62, "freeze" }, { 1.6, "crack1" }, { 2, "crack2" }, { 2.4, "crack3" }, { 2.52, "break", 0.75, 0.72 }, { 2.75, "presence" }, { 4.4, "inhale" }, { 5.05, "break" } } }
M.BILD = { himmel = "rbxassetid://118163685850544", wirbel = "rbxassetid://103982325980976", blitz = "rbxassetid://113448856167686", sprung = "rbxassetid://90871153600759", rahmen = "rbxassetid://77351011492440",
	riss = "rbxassetid://121100424299513", splitter = "rbxassetid://129720399931778" }
local REIN, RAUS = 2.52, 5.05 -- Schnitt in die Dimension und zurueck
local HOCH = Vector3.new(0, 3000, 0)
local V, C, A = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, tan, rad, max, min = math.sin, math.cos, math.tan, math.rad, math.max, math.min
local function ease(t, a, b)
	local x = math.clamp((t - a) / (b - a), 0, 1)
	return x * x * (3 - 2 * x)
end
local function pulse(t, a, d) return if t < a then 0 else 1 - ease(t, a, a + d) end

function M.new(ctx)
	local speed = if ctx.short then 2 else 1
	local self = { Handover = M.Handover / speed, Duration = M.Duration / speed, Cues = {} }
	for i, v in M.Cues do self.Cues[i] = { v[1] / speed, v[2], v[3], v[4] } end
	local h, w, l = ctx.petHeight, ctx.petWidth, ctx.petLength
	local stage, q = ctx.stage, math.clamp(ctx.quality, 0.3, 1)
	local ruhig, wenig = ctx.calm, ctx.wenig -- weniger Bewegung, weniger Blitze
	local s = max(h, w * 0.84, l * 0.65)
	local ry = 0.81 * s
	local origin = stage * C(0, ry + 0.1 * s, -0.55 * l)
	local weiss, violett, dunkel = Color3.new(1, 1, 1), Color3.fromRGB(176, 84, 255), Color3.fromRGB(14, 6, 36)
	local farbe = violett:Lerp(ctx.color2, 0.3)
	local root = Instance.new("Folder")
	root.Name = "DimensionBreak"
	root.Parent = ctx.parent
	local rng = Random.new(327)
	local function part(name, color, kind)
		local p = Instance.new(kind or "Part")
		p.Name, p.Material, p.Color, p.Transparency = name, Enum.Material.Neon, color, 1
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Parent = root
		return p
	end
	-- Flaeche: Beam zwischen zwei Punkten, jede an einem eigenen Teil (sonst sortiert Roblox sie falsch)
	local function flaeche(bild, color, glow, bright)
		local p = part("Flaeche", dunkel)
		p.Size = V(0.05, 0.05, 0.05)
		local a, b, e = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		e.Texture = if bild then M.BILD[bild] else ""
		e.TextureMode, e.TextureLength, e.TextureSpeed = Enum.TextureMode.Stretch, 1, 0
		e.FaceCamera, e.Segments, e.LightInfluence = false, 1, 0
		e.LightEmission, e.Brightness, e.Color = glow, bright, ColorSequence.new(color)
		e.Transparency, e.Enabled = NumberSequence.new(1), false
		e.Attachment0, e.Attachment1 = a, b
		a.Parent, b.Parent, e.Parent = p, p, p
		return { p = p, a = a, b = b, e = e, s = 0 }
	end
	local function zeig(o, cf, breit, hoch, alpha)
		alpha = math.clamp(alpha, 0, 1)
		local an = alpha > 0.01
		if o.e.Enabled ~= an then o.e.Enabled = an end
		if not an then return end
		o.p.CFrame = cf
		o.a.CFrame, o.b.CFrame = C(-breit / 2, 0, 0), C(breit / 2, 0, 0)
		o.e.Width0, o.e.Width1 = hoch, hoch
		if math.abs(o.s - alpha) > 0.01 then o.s = alpha o.e.Transparency = NumberSequence.new(1 - alpha) end
	end
	-- hinten: Himmel, Lichtarme, Blitze, Kreis unter den Fuessen
	local himmel = flaeche("himmel", weiss, 0, 1.15)
	local wirbel = { flaeche("wirbel", violett, 1, 1.6), flaeche("wirbel", violett:Lerp(weiss, 0.35), 1, 1.1) }
	local blitze = { flaeche("blitz", violett:Lerp(weiss, 0.55), 1, 2.6), flaeche("blitz", violett:Lerp(weiss, 0.35), 1, 2.2) }
	local kreis = flaeche("wirbel", farbe, 1, 1.4)
	-- vorn: direkt vor der Linse
	local anfang = flaeche("riss", violett, 1, 2.6)
	local sprung, sprung2 = flaeche("sprung", violett, 1, 2.2), flaeche("sprung", farbe, 1, 1.2)
	local rahmen = flaeche("rahmen", weiss, 0, 1.2)
	local kraenze = { flaeche("splitter", violett, 0.7, 1.9), flaeche("splitter", violett:Lerp(weiss, 0.3), 0.7, 1.7), flaeche("splitter", farbe, 0.7, 1.7) } -- wenig Zusatzlicht, sonst wird es vor hellem Himmel weiss
	local blitz = flaeche(nil, if wenig then dunkel else Color3.fromRGB(244, 226, 255), if wenig then 0 else 0.6, 1)

	-- Glasstuecke im Raum: fliegen in der Dimension an der Kamera vorbei und am Ende aus dem Bruch
	local chips = {}
	for i = 1, math.floor(20 * q) + 6 do
		local tint = if i % 2 == 0 then violett else farbe
		local p = part("Glas", tint:Lerp(dunkel, 0.72), "WedgePart")
		local kante = part("Kante", tint:Lerp(weiss, 0.45))
		local d = s * rng:NextNumber(0.03, 0.1)
		p.Size, kante.Size = V(0.35 * d, d, 1.85 * d), V(0.36 * d, 0.075 * d, 2.1 * d)
		chips[i] = { p = p, k = kante, d = d, w = rng:NextNumber(0, 6.28), r = rng:NextNumber(0.62, 1.5), v = rng:NextNumber(0.8, 1.3), u = rng:NextNumber(), dreh = rng:NextNumber(2, 6) }
	end
	-- Funken und Licht am Riss in der Welt
	local quelle = part("Funken", dunkel)
	quelle.Size, quelle.CFrame = V(s, s, 0.1), origin
	local funken = Instance.new("ParticleEmitter")
	funken.Enabled, funken.Texture = false, "rbxasset://textures/particles/fire_sparks_main.dds"
	funken.Color, funken.Size = ColorSequence.new(farbe, violett), NumberSequence.new(0.07 * s, 0.02 * s)
	funken.Transparency, funken.LightEmission = NumberSequence.new(0.2, 1), 1
	funken.Lifetime, funken.Speed, funken.SpreadAngle = NumberRange.new(0.4, 0.8), NumberRange.new(0.5 * s, 1.6 * s), Vector2.new(180, 180)
	funken.Parent = quelle
	local licht = Instance.new("PointLight")
	licht.Shadows, licht.Color, licht.Range, licht.Brightness = false, violett, min(60, s * 2.2), 0
	licht.Parent = quelle
	local spruehen = { { 0.82, 14 }, { 1.6, 22 }, { 2, 26 }, { 2.4, 34 }, { RAUS, 70 } }

	local aspect = max(0.18, ctx.aspect)
	local T26 = tan(rad(26))
	local dist = max(ry * 1.18, 0.95 * w / aspect, 0.67 * l / aspect) / T26 + 0.65 * l -- Welt: Platz um die Blase
	local nah = max(h * 0.5 / 0.8, w * 0.5 / 0.86 / aspect) / T26 + 0.5 * l -- Dimension: das Tier fuellt am Ende das Bild
	local start = stage:PointToObjectSpace(ctx.bubbleCenter)
	local travel = if ruhig then 0.35 else 1
	local result, dead, jetzt, tief = {}, false, 0, 0
	function self:destroy()
		if dead then return end
		dead = true
		root:Destroy()
	end

	function self:step(time)
		if dead then return result end
		local t = time * speed
		jetzt = t
		local drin = t >= REIN and t < RAUS
		local jolt = pulse(t, 1.6, 0.2) + pulse(t, 2, 0.24) * 1.3 + pulse(t, 2.4, 0.3) * 1.7
		local stoss = pulse(t, REIN, 0.4) + pulse(t, RAUS, 0.3)
		result.versatz = if drin then HOCH else Vector3.zero
		-- Tier: erst winzig vor dem Licht, dann mit schweren Schritten bis dicht vor die Kamera
		local approach = ease(t, 2.7, 4.35) * 0.55 + math.clamp((t - 2.7) / 1.65, 0, 1) * 0.45
		local ducken, los = ease(t, 4.4, 4.82) * (1 - ease(t, 4.82, 4.95)), ease(t, 4.84, RAUS) ^ 2
		local tritt = math.abs(sin(approach * 6.28))
		local z = if drin then -3.6 * s * (1 - approach) - 0.14 * s * ducken + 0.5 * nah * los else 0
		local auf = if drin then 0.03 * h * tritt * (1 - ease(t, 4.2, 4.4)) + 0.1 * h * los else 0
		result.pose = stage * C(0, h * 0.5 + auf, z) + result.versatz
		result.approach, result.schritte, result.open = approach, 2, t >= REIN
		result.lit = ease(t, 3, 3.5) * (1 - ease(t, RAUS, 5.2))
		-- Kamera
		local zoom = ease(t, 0.52, 2.3)
		local cam, target
		if drin then
			local x = ease(t, REIN, 4.4)
			target = V(0, h * (0.46 + 0.06 * los), 0)
			local d = nah * (1.18 - 0.18 * x + 0.05 * ducken)
			cam = V((0.22 - 0.22 * x) * s * travel, h * (0.2 - 0.04 * ducken), d) -- Blick leicht von unten
			result.fov = 52 + (14 * pulse(t, REIN, 0.7) - 5 * ducken + 12 * los) * travel
		else
			target = start:Lerp(V(0, ry, 0), zoom)
			local d = max(dist, ctx.bubbleSize * 2.35 / min(1, aspect))
			d += (dist - d) * zoom + dist * travel * 0.13 * (1 - zoom) - dist * 0.1 * travel * ease(t, 1.6, REIN) * (if t < RAUS then 1 else 0)
			cam = V(target.X + sin(zoom * math.pi) * s * 0.23 * travel, max(0.12 * s, target.Y + 0.09 * s - 0.16 * s * zoom), target.Z + d)
			result.fov = 55 - 3 * zoom * travel - 2.5 * jolt * travel
		end
		result.camera = stage * CFrame.lookAt(cam, target) + result.versatz
		result.weite = (target - cam).Magnitude
		local schritt = if drin then (1 - tritt) ^ 6 * approach * (1 - ease(t, 4.3, 4.4)) else 0
		result.shake = if ruhig then 0 else s * (0.016 * jolt + 0.05 * stoss + 0.012 * schritt + 0.008 * ducken) * (1 - ease(t, RAUS, 5.35))
		result.dark = if drin then 0 else 0.85 * ease(t, 0.87, 2.4) * (if t < REIN then 1 else 0.45 * (1 - ease(t, RAUS + 0.1, M.Duration)))
		result.flash = 0 -- den Blitz macht die eigene Flaeche
		-- Blase
		result.suck, result.mouth = ease(t, 0.82, 1.58), origin.Position
		-- Funken und Licht
		for _, f in spruehen do
			if not f[3] and t >= f[1] then f[3] = true if t < f[1] + 0.2 then funken:Emit(math.floor(f[2] * q)) end end
		end
		licht.Brightness = if drin then 0 else (2 * ease(t, 0.8, 1.6) + 3 * jolt) * (if t < REIN then 1 else 0) + 7 * pulse(t, RAUS, 0.5)
		if t >= M.Duration then self:destroy() end
		return result
	end

	-- nach der Kamera: alle Flaechen ausrichten
	function self:bild(cf, fov, seiten)
		if dead then return end
		local t = jetzt
		local drin = t >= REIN and t < RAUS
		local hoehe = 2 * tan(rad(fov / 2))
		local function schirm(o, weit, sx, sy, dreh, alpha, ort) -- sx, sy: Anteil des Bildschirms
			local m = cf * C(if ort then ort.X * weit else 0, if ort then ort.Y * weit else 0, -weit) * A(0, 0, dreh)
			zeig(o, m, weit * hoehe * seiten * sx, weit * hoehe * sy, alpha)
		end
		-- Dimension
		local da = if drin then 1 else 0
		tief = (cf.Position - result.pose.Position).Magnitude + 1.2 * max(s, l) + (if drin then 0.6 * s else 0)
		local lauf = t - REIN
		local gross = 1.12 + 0.1 * lauf -- der Himmel kommt langsam auf einen zu
		schirm(himmel, tief + 2 * s, gross, gross * 1.05, 0, da)
		local quad = max(1, seiten)
		for i, o in wirbel do
			local g = (1.15 + 0.35 * i) * quad * (1 + 0.5 * ease(t, 4.4, RAUS))
			zeig(o, cf * C(0, 0, -tief - (1.2 - 0.4 * i) * s) * A(0, 0, -lauf * (0.5 + 0.35 * i) * travel - 2.5 * ease(t, 4.4, RAUS)), tief * hoehe * g, tief * hoehe * g, da * (0.42 + 0.3 * ease(t, 4.3, RAUS)))
		end
		for i, o in blitze do
			local a = 0
			for k, b in (if i == 1 then { 2.62, 3.5, 4.42, 4.8 } else { 3.05, 3.95, 4.62, 4.93 }) do
				local p = pulse(t, b, 0.3)
				a = max(a, p * (if wenig then 0.25 else 0.75 + 0.25 * sin(t * 70 + k)))
			end
			schirm(o, tief - 0.1 * i * s, 1.1 * (if math.floor(t * 2.2) % 2 == 0 then 1 else -1), 1.15, (i - 1) * 3.14, da * a)
		end
		local fuss = result.pose - V(0, h * 0.5, 0)
		zeig(kreis, C(fuss.Position) * A(-1.5708, 0, 0) * A(0, 0, lauf * 0.8), 2.6 * s, 2.6 * s, da * 0.55 * ease(t, 2.6, 3.2) * (1 - ease(t, 4.8, 4.95)))
		-- Spruenge auf dem Bildschirm: beginnen am Riss und reissen mit jedem Schlag weiter auf
		local r = cf:PointToObjectSpace(origin.Position)
		local ort = if r.Z < -0.1 then Vector2.new(r.X / -r.Z, r.Y / -r.Z) * (1 - ease(t, 1.6, 2.45)) else nil
		local vorher = if t < REIN then 1 else 0
		local puls = 1 + 0.02 * sin(t * 31)
		local a0 = 0.12 + 0.3 * ease(t, 0.78, 1) + 0.06 * sin(t * 18)
		schirm(anfang, 2.6, a0 / seiten, a0, t * 0.15, vorher * ease(t, 0.78, 0.86) * (1 - ease(t, 1.62, 1.8)), ort)
		local g = 0.42 * ease(t, 1.6, 1.68) + 0.5 * ease(t, 2, 2.08) + 0.62 * ease(t, 2.4, 2.47)
		schirm(sprung, 2.4, max(0.02, g * puls), max(0.02, g * 1.15 * puls), 0, vorher * ease(t, 1.6, 1.63) * 0.95, ort)
		schirm(sprung2, 2.5, max(0.02, g * 1.5), max(0.02, g * 1.6), 2.4, vorher * ease(t, 2, 2.05) * 0.5, ort)
		-- Rand aus stehengebliebenen Scherben
		local rg = 1.02 + 0.05 * ease(t, REIN, 4.4) + 0.5 * ease(t, 4.8, RAUS) + 0.12 * pulse(t, REIN, 0.35)
		schirm(rahmen, 2.2, rg, rg, 0, da)
		-- Scherben fliegen bildschirmfuellend auf die Kamera zu, bei beiden Bruechen
		for i, o in kraenze do
			local ab = (if t < RAUS then REIN else RAUS) + 0.05 * (i - 1)
			local x = math.clamp((t - ab) / (0.75 + 0.15 * i), 0, 1)
			local raus = 1 - (1 - x) ^ 2.2
			local gr = (0.7 + (1.5 + 0.7 * i) * raus) * quad
			schirm(o, 2 - 0.1 * i, gr / seiten, gr, i * 1.9 + raus * 0.35 * (if i % 2 == 0 then -1 else 1), if x > 0 and x < 1 then (1 - x) ^ 1.2 * 0.9 else 0)
		end
		-- Lichtblitz verdeckt die beiden Schnitte
		schirm(blitz, 1.5, 1.2, 1.2, 0, max(ease(t, REIN - 0.05, REIN) * pulse(t, REIN, 0.32), ease(t, RAUS - 0.06, RAUS) * pulse(t, RAUS, 0.3)) * (if ruhig then 0.6 else 0.96))
		-- Glasstuecke im Raum
		local bruch = max(0, t - RAUS)
		for i, c in chips do
			local alpha, m = 0, nil
			if drin then
				local u = (c.u + lauf * 0.42 * c.v + 0.7 * ease(t, 4.5, RAUS)) % 1
				m = cf * C(cos(c.w) * c.r * s * max(1, seiten * 0.7), sin(c.w) * c.r * s * 0.8, -tief * (1 - u) + 1) * A(t * c.dreh * 0.5, i + t, t * c.dreh * 0.3)
				alpha = ease(u, 0, 0.2) * (1 - ease(u, 0.93, 1))
			elseif bruch > 0 and bruch < 1.1 then
				local f = bruch * (0.8 + 0.4 * c.v)
				m = origin * C(cos(c.w) * (0.3 + 1.7 * f * c.r) * s, (sin(c.w) * (0.3 + 1.5 * f * c.r) - 0.9 * f * f) * s, f * (dist + l) * 1.1) * A(bruch * c.dreh * 2, i + bruch * 5, bruch * c.dreh)
				alpha = 1 - ease(bruch, 0.7, 1.1)
			end
			c.p.Transparency, c.k.Transparency = 1 - alpha, 1 - alpha
			if m then c.p.CFrame, c.k.CFrame = m, m * C(0.18 * c.d, 0, 0) * A(-0.496, 0, 0) end
		end
	end
	return self
end
return M
