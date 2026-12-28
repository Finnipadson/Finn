-- Zwei Bestenlisten auf der rechten Startwiese (Spielzeit + Robux), Blick zum Querweg. In Studio (Edit) ausfuehren, beliebig oft.
-- Kopie der Tafel Hub.Bestenliste; statt der Krone drehen sich Uhr und Edelstein (Tag WeltDreh, WeltBewegung.client.lua).
-- Texte schreibt Bestenlisten.server.lua. Pflanzen unter den Tafeln liegen in ServerStorage.BestenlistenLager (nicht loeschen).
-- Nach StartplatzLuft.lua ausfuehren.
local Hub, wiese = workspace.Map.Hub, workspace.Map.Gelaende.Wiese
local SS = game:GetService("ServerStorage")
local function rgb(r, g, b) return Color3.fromRGB(r, g, b) end

local lager = SS:FindFirstChild("BestenlistenLager") or Instance.new("Folder")
lager.Name, lager.Parent = "BestenlistenLager", SS
for _, p in lager:GetChildren() do p.Parent = wiese end

local FARBEN = {
	G = rgb(255, 196, 40), H = rgb(255, 226, 110), W = rgb(250, 250, 255), B = rgb(50, 60, 95), R = rgb(255, 80, 90),
	a = rgb(205, 255, 215), b = rgb(95, 235, 130), c = rgb(40, 195, 95), d = rgb(20, 145, 75),
}
local UHR = { -- 12 x 13 Bloecke
	"....GHHG....",
	"...GGGGGG...",
	"..GGWWWWGG..",
	".GGWWBBWWGG.",
	"GGWWWBBWWWGG",
	"GWWWWBBWWWWG",
	"GWWWWBBWWWWG",
	"GWWWWBBRRRWG",
	"GWWWWBBRRRWG",
	"GGWWWWWWWWGG",
	".GGWWWWWWGG.",
	"..GGWWWWGG..",
	"...GGGGGG...",
}
local STEIN = {
	"...aaaaaa...",
	"..aabbbbcc..",
	".aabbbbbbcc.",
	"aabbbbbbbccd",
	"bbbbccccccdd",
	".bbbcccccdd.",
	"..bbccccdd..",
	"...bcccdd...",
	"....bccd....",
	".....cd.....",
}
local function figur(muster, ort, m)
	local PX = 0.45
	local f = Instance.new("Model")
	f.Name = "Zeichen"
	local nabe = Instance.new("Part")
	nabe.Name, nabe.Size, nabe.Transparency = "Nabe", Vector3.one * 0.5, 1
	nabe.CFrame = CFrame.new(ort) * CFrame.Angles(-math.pi / 2, 0, 0) -- Z zeigt nach oben: Drehung um die Hochachse
	nabe.Parent = f
	local function reihe(z, von, bis, zeichen, y)
		local p = Instance.new("Part")
		p.Name = "Block"
		p.Material = Enum.Material.SmoothPlastic
		p.Color = FARBEN[zeichen]
		local tief = if zeichen == "W" then 0.9 elseif zeichen == "B" or zeichen == "R" then 1.1 else 1.5
		p.Size = Vector3.new((bis - von + 1) * PX, PX, tief)
		p.Position = ort + Vector3.new(((von + bis) / 2 - (#z + 1) / 2) * PX, y, 0)
		p.Parent = f
	end
	for i, z in muster do
		local von = 1
		for x = 1, #z do
			if z:sub(x + 1, x + 1) ~= z:sub(x, x) then
				if z:sub(x, x) ~= "." then reihe(z, von, x, z:sub(x, x), ((#muster + 1) / 2 - i) * PX) end
				von = x + 1
			end
		end
	end
	for _, p in f:GetChildren() do p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false end
	f.PrimaryPart = nabe
	f.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	f:SetAttribute("Tempo", 45)
	f.Parent = m
	f:AddTag("WeltDreh")
end

local alt = Hub.Bestenliste
local GRUND = CFrame.lookAt(Vector3.new(21, 0, -86), Vector3.new(20, 0, -86)) -- so steht die alte Tafel (Map.lua)
local anzahl = 0
for _, t in { { "BestenlisteZeit", 73, 6, UHR, rgb(150, 220, 255) }, { "BestenlisteRobux", 50, -6, STEIN, rgb(130, 255, 160) } } do
	local da = Hub:FindFirstChild(t[1])
	if da then da:Destroy() end
	local m = alt:Clone()
	m.Name = t[1]
	local ziel = CFrame.new(t[2], 0, -78) * CFrame.Angles(0, math.rad(t[3]), 0) -- Vorderseite = -Z, leicht zueinander gedreht
	m:PivotTo(ziel * GRUND:Inverse() * m:GetPivot())
	local ort = (ziel * CFrame.new(0, 18.4, 0)).Position
	local funkeln = m.Krone:FindFirstChildWhichIsA("ParticleEmitter")
	figur(t[4], ort, m)
	if funkeln then
		funkeln.Color = ColorSequence.new(t[5])
		funkeln.Parent = m.Zeichen.Nabe
	end
	m.Krone:Destroy()
	m.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
	m.Parent = Hub
	for _, p in wiese:GetChildren() do -- nichts durch die Tafel wachsen lassen
		if p:IsA("BasePart") and p.Size.X < 20 and p.Position.Y < 6 then
			local o = ziel:PointToObjectSpace(p.Position)
			if math.abs(o.X) < 11 and math.abs(o.Z) < 6.5 then p.Parent = lager anzahl += 1 end
		end
	end
end
return "2 Bestenlisten gebaut, " .. anzahl .. " Pflanzen ins Lager"
