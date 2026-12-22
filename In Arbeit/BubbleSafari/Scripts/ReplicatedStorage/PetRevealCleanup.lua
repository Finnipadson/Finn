-- Bubble Safari: PetRevealCleanup (ModuleScript). Merkt sich alles, was eine Tierenthuellung anlegt oder veraendert, und raeumt es genau einmal wieder weg, auch nach einem Fehler oder beim Ueberspringen.
-- Ausserdem: Deko, die auf der Buehne steht oder die Sicht verdeckt, wird beim eigenen Spieler weich durchsichtig und danach wieder normal.
local C = {}
C.__index = C

function C.neu() return setmetatable({ liste = {}, deko = {}, fertig = false }, C) end
function C:add(x) -- Instanz, Verbindung oder Funktion
	if self.fertig then
		if typeof(x) == "Instance" then x:Destroy() elseif typeof(x) == "RBXScriptConnection" then x:Disconnect() else x() end
		return x
	end
	table.insert(self.liste, x)
	return x
end
function C:weg()
	if self.fertig then return end
	self.fertig = true
	for i = #self.liste, 1, -1 do
		local x = self.liste[i]
		local ok, fehler = pcall(function() if typeof(x) == "Instance" then x:Destroy() elseif typeof(x) == "RBXScriptConnection" then x:Disconnect() else x() end end)
		if not ok then warn("Enthuellung aufraeumen:", fehler) end
	end
	self.liste = {}
	for _, p in self.deko do p[1].LocalTransparencyModifier = 0 end
	self.deko = {}
end

-- Sucht waehrend des Flugs in kleinen Happen (nie ein Ruckler) alle Teile in der Naehe des Landeplatzes
function C:suchen(ziel, vor, weit)
	task.spawn(function()
		local map = workspace:FindFirstChild("Map")
		if not map then return end
		local liste, n = {}, 0
		for _, p in map:GetDescendants() do
			n += 1
			if n % 2500 == 0 then
				task.wait()
				if self.fertig then return end
			end
			if p:IsA("BasePart") and p.Transparency < 1 then
				local d = p.Position - ziel
				if math.abs(d.X) < 46 and math.abs(d.Z) < weit + 12 then
					local gr = p.Size
					local halb = p.CFrame.RightVector:Abs() * gr.X + p.CFrame.UpVector:Abs() * gr.Y + p.CFrame.LookVector:Abs() * gr.Z
					if d.Y + halb.Y / 2 > 1.1 and halb.X < 40 and halb.Z < 60 and p.Position.Y - halb.Y / 2 < 40 then table.insert(liste, { p, d, math.max(halb.X, halb.Z) / 2, d.Y + halb.Y / 2 }) end
				end
			end
		end
		self.nahe = liste
	end)
end
-- radius = Platz um das Tier, laenge = bis zur Kamera; die Kamera faehrt einen Bogen, deshalb mehrere Sichtlinien
function C:freiraeumen(vor, radius, laenge, weit)
	if not self.nahe then return false end
	local quer = Vector3.new(-vor.Z, 0, vor.X)
	local drin = {}
	for _, p in self.deko do drin[p[1]] = true end
	for _, e in self.nahe do
		local d, r = e[2], e[3]
		local l, q = d:Dot(vor), math.abs(d:Dot(quer))
		local vq = d:Dot(quer)
		local weg = ((l - weit) ^ 2 + q * q) ^ 0.5 < radius + r
		if not weg and e[4] > 1.6 and l > -r then
			for _, w in { -0.25, 0, 0.3, 0.55 } do -- Winkel der Kamera
				local a, b = math.cos(w), -math.sin(w) -- quer zeigt hier nach links
				local s = math.clamp((l - weit) * a + vq * b, 0, laenge)
				local ab = ((l - weit - a * s) ^ 2 + (vq - b * s) ^ 2) ^ 0.5
				if ab - r < radius * 0.75 * (1 - s / laenge) + 6 then weg = true break end
			end
		end
		if weg and not drin[e[1]] and math.abs(e[1].Position.X) < 47 then table.insert(self.deko, { e[1], 0 }) end
	end
	return true
end
function C:dekoBild(dt, zurueck)
	for _, p in self.deko do
		local ziel = if zurueck then 0 else 1
		if p[2] ~= ziel then
			p[2] = if zurueck then math.max(0, p[2] - dt / 0.4) else math.min(1, p[2] + dt / 0.4)
			p[1].LocalTransparencyModifier = p[2]
		end
	end
end
return C
