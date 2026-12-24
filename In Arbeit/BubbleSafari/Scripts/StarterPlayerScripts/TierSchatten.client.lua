-- Bubble Safari: Schatten der Tiere nach Entfernung (FPS). Nur lokal.
-- Jedes Tier hat bis zu 23 Teile mit eigenem Schatten: nah alle, mittel nur Koerper und Fluegel, fern keiner. Leuchtteile werfen nie Schatten.
local CS = game:GetService("CollectionService")
local cam = workspace.CurrentCamera
local NAH, MITTEL, SPIEL = 50, 125, 6 -- Studs; SPIEL verhindert Flackern an der Grenze
local GROB = { Koerper = true, WingL = true, WingR = true }
local daten = {} -- Modell -> { stufe, teile = { { Teil, grob } } }

local function sammeln(m)
	local d = { stufe = -1, teile = {} }
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and p.CastShadow and p.Transparency < 1 then
			if string.find(p.Name, "_Glow", 1, true) then p.CastShadow = false else table.insert(d.teile, { p, GROB[p.Name] == true }) end
		end
	end
	return d
end

CS:GetInstanceRemovedSignal("PetIdle"):Connect(function(m) daten[m] = nil end)
while true do
	local ort = cam.CFrame.Position
	for _, m in CS:GetTagged("PetIdle") do
		if not m:IsA("Model") or not m:IsDescendantOf(workspace) then continue end
		local d = daten[m]
		if not d or (#d.teile == 0 and (d.warten or 0) < 20) then -- Teile koennen kurz nach dem Modell ankommen
			local warten = d and d.warten or 0
			d = sammeln(m)
			d.warten = warten + 1
			daten[m] = d
		end
		local fern = (m:GetPivot().Position - ort).Magnitude
		local n, w = NAH, MITTEL
		if d.stufe == 0 then n += SPIEL elseif d.stufe == 1 then w += SPIEL end
		local stufe = if fern < n then 0 elseif fern < w then 1 else 2
		if stufe ~= d.stufe then
			d.stufe = stufe
			for _, t in d.teile do t[1].CastShadow = stufe == 0 or (stufe == 1 and t[2]) end
		end
	end
	task.wait(0.25)
end
