-- Bubble Safari: Idle-Animation fuer die Blender-Pets (nur lokal).
-- Modelle mit Tag "PetIdle" (TierModelle.bauen) haben MeshParts mit Attribut "Glied" (Body, Head, Neck, Jaw, Tail, EarL, WingR ...)
-- und am Model die Drehpunkte J_<Glied> (Modellraum bei Skala 1, Boden-Mitte = 0) + Eltern E_<Glied>.
-- Jedes Glied dreht sich um seinen Drehpunkt; Kinder (Kopf am Hals, Kiefer am Kopf ...) erben die Bewegung.
-- Der Rumpf atmet (hebt sich leicht), die Beine bleiben dabei am Boden.
local CS = game:GetService("CollectionService")
local RunService = game:GetService("RunService")
local cam = workspace.CurrentCamera

local WEITE = 150 -- nur Pets in dieser Entfernung animieren
local rad, sin, max = math.rad, math.sin, math.max

local daten = {} -- [model] = { glieder = {[key] = {dp, eltern, teile = {{part, ruhe}}}}, phase }

local function vorbereiten(m)
	local piv = m:GetPivot()
	local d = { glieder = {}, phase = ((m:GetAttribute("TierId") or 0) * 1.37 + math.random() * 6) % 6.28, h = m:GetExtentsSize().Y / m:GetScale(), rad = m:GetAttribute("Art") == "Rosenpfau" }
	for name, wert in m:GetAttributes() do
		if name:sub(1, 2) == "J_" then
			local key = name:sub(3)
			local e = m:GetAttribute("E_" .. key)
			d.glieder[key] = { dp = wert, eltern = (e ~= "" and e) or nil, teile = {} }
		end
	end
	local anzahl = 0
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			local g = d.glieder[p:GetAttribute("Glied") or ""]
			if g then
				table.insert(g.teile, { p, piv:ToObjectSpace(p.CFrame) })
				anzahl += 1
			end
		end
	end
	if anzahl == 0 then return nil end
	daten[m] = d
	m.Destroying:Once(function() daten[m] = nil end)
	return d
end

-- Drehung eines Glieds (Modellraum: vorne = -Z, oben = +Y). seite = +1/-1 je nach X des Drehpunkts.
local function bewegung(key, t, ph, seite, h, breit)
	if key == "Body" then
		return CFrame.new(0, h * 0.012 * sin(t * 1.6 + ph), 0)
	elseif key:sub(1, 3) == "Leg" or key:sub(1, 4) == "Foot" then
		return CFrame.new(0, -h * 0.012 * sin(t * 1.6 + ph), 0) -- Beine bleiben am Boden
	elseif key == "Head" or key == "Face" then
		local blick = sin(t * 0.45 + ph) * 0.7 + sin(t * 0.17 + ph * 2) * 0.3
		return CFrame.Angles(rad(3 * sin(t * 0.9 + ph) + 2), rad(13 * blick), rad(2 * sin(t * 0.6 + ph)))
	elseif key == "Neck" then
		return CFrame.Angles(rad(2 * sin(t * 0.9 + ph + 0.6)), rad(5 * sin(t * 0.45 + ph)), 0)
	elseif key == "Jaw" then
		return CFrame.Angles(rad(-5 * (0.5 + 0.5 * sin(t * 1.3 + ph))), 0, 0)
	elseif key == "TailFin" then
		return CFrame.Angles(0, rad(14 * sin(t * 1.4 + ph)), 0)
	elseif key == "Tail" and breit then -- Pfauenrad: nur leicht neigen
		return CFrame.Angles(rad(2.5 * sin(t * 0.9 + ph)), 0, rad(1.5 * sin(t * 0.7 + ph)))
	elseif key:sub(1, 4) == "Tail" then
		return CFrame.Angles(rad(3 * sin(t * 1.1 + ph)), rad(12 * sin(t * 0.85 + ph)), 0)
	elseif key:sub(1, 3) == "Ear" then
		local zuck = max(0, sin(t * 0.7 + ph * 2)) ^ 12
		return CFrame.Angles(rad(-4 * zuck), 0, rad(seite * (3 * sin(t * 1.2 + ph) + 10 * zuck)))
	elseif key:sub(1, 4) == "Wing" then
		return CFrame.Angles(0, rad(-seite * 3 * sin(t * 0.9 + ph)), rad(seite * 7 * sin(t * 1.0 + ph)))
	elseif key:sub(1, 6) == "Antenn" then
		return CFrame.Angles(rad(6 * sin(t * 1.7 + ph)), 0, rad(seite * 5 * sin(t * 1.3 + ph)))
	elseif key:sub(1, 7) == "Flipper" then
		return CFrame.Angles(0, 0, rad(seite * 9 * sin(t * 1.2 + ph)))
	elseif key:sub(1, 3) == "Arm" then -- Arme (Yeti, Skorpion-Scheren)
		return CFrame.Angles(rad(2.5 * sin(t * 1.1 + ph + seite)), rad(seite * 3 * sin(t * 0.8 + ph)), 0)
	elseif key:sub(1, 5) == "Lampe" then
		return CFrame.Angles(rad(7 * sin(t * 1.5 + ph)), 0, rad(6 * sin(t * 1.2 + ph + seite)))
	elseif key == "Cape" then
		return CFrame.Angles(rad(1.6 * sin(t * 1.0 + ph) - 1), 0, 0)
	end
	return nil
end

local teile, ziele = {}, {}
RunService.RenderStepped:Connect(function()
	local kp = cam.CFrame.Position
	local t = os.clock()
	table.clear(teile)
	table.clear(ziele)
	for _, m in CS:GetTagged("PetIdle") do
		if not m:IsA("Model") or not m:IsDescendantOf(workspace) then continue end
		local piv = m:GetPivot()
		if (piv.Position - kp).Magnitude > WEITE then continue end
		local d = daten[m] or vorbereiten(m)
		if not d then continue end
		local skala = m:GetScale()
		local h = d.h * skala
		local welt = {}
		local function gelenk(key)
			local w = welt[key]
			if w then return w end
			local g = d.glieder[key]
			if not g then return CFrame.identity end
			local basis = if g.eltern and d.glieder[g.eltern] then gelenk(g.eltern) else CFrame.identity
			local dp = g.dp * skala
			local r = bewegung(key, t, d.phase, if dp.X >= 0 then 1 else -1, h, d.rad)
			w = if r then basis * CFrame.new(dp) * r * CFrame.new(-dp) else basis
			welt[key] = w
			return w
		end
		for key, g in d.glieder do
			local j = gelenk(key)
			for _, e in g.teile do
				table.insert(teile, e[1])
				table.insert(ziele, piv * j * e[2])
			end
		end
	end
	if #teile > 0 then
		workspace:BulkMoveTo(teile, ziele, Enum.BulkMoveMode.FireCFrameChanged)
	end
end)
