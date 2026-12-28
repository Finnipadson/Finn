-- Bestenlisten-Platz auf der rechten Startwiese: Einkommen in der Mitte, Robux links, Spielzeit rechts, Blick zum Querweg.
-- Davor Pflaster mit Zugang vom Querweg und vom Hauptweg. In Studio (Edit) ausfuehren, beliebig oft.
-- Die beiden neuen sind Kopien der Tafel Hub.Bestenliste; statt der Krone drehen sich Uhr und Edelstein (Tag WeltDreh, WeltBewegung.client.lua).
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

local MITTE, REIHE = 55, -80 -- x der mittleren Tafel, z der Tafelreihe
local alt = Hub.Bestenliste
local ANKER = CFrame.new(-1.1, 7.5, -1.06) -- Modell-Pivot, von der Tafelmitte am Boden aus gesehen (Vorderseite = -Z)
local function anBrett(x, z, grad) return CFrame.new(x, 0, z) * CFrame.Angles(0, math.rad(grad), 0) end
alt:PivotTo(anBrett(MITTE, REIHE, 0) * ANKER)

for _, t in { { "BestenlisteZeit", 23, 12, UHR, rgb(150, 220, 255) }, { "BestenlisteRobux", -23, -12, STEIN, rgb(130, 255, 160) } } do
	local da = Hub:FindFirstChild(t[1])
	if da then da:Destroy() end
	local m = alt:Clone()
	m.Name = t[1]
	local ziel = anBrett(MITTE + t[2], REIHE - 0.5, t[3]) -- leicht zur Mitte gedreht
	m:PivotTo(ziel * ANKER)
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
end

-- ===== Pflaster und Bordsteine =====
local Wege = workspace.Map.Wege
local altPlatz = Wege:FindFirstChild("BestenlistenPlatz")
if altPlatz then altPlatz:Destroy() end
local platz = Instance.new("Folder")
platz.Name, platz.Parent = "BestenlistenPlatz", Wege
local function pflaster(name, x1, x2, z1, z2, hoch)
	local p = Wege.Hauptweg:Clone()
	p.Name = name
	p.Size, p.CFrame = Vector3.new(x2 - x1, hoch, z2 - z1), CFrame.new((x1 + x2) / 2, hoch / 2, (z1 + z2) / 2)
	p.Parent = platz
end
pflaster("Platz", MITTE - 28, MITTE + 28, -93, -82, 0.4)
pflaster("Zugang", MITTE - 6.5, MITTE + 6.5, -98, -93, 0.3)
pflaster("Seitenweg", 6, MITTE - 28, -93, -86, 0.3)
for _, p in Wege:GetChildren() do -- alter runder Platz der einzelnen Tafel samt Stichweg
	if p.Name == "Platz4" or (p.Name == "Seitenweg" and p.Position.Z == -86) then p:Destroy() end
end
-- Bordsteine rechts am Hauptweg und am Querweg neu setzen, mit Luecken an den Zugaengen
local muster
for _, p in Wege:GetChildren() do
	if p.Name == "Bordstein" and (math.abs(p.Position.X - 6.75) < 0.1 or (p.Position.X > 7 and math.abs(p.Position.Z + 97.25) < 0.1)) then
		muster = muster or p:Clone()
		p:Destroy()
	end
end
local function bord(x1, x2, z1, z2)
	local p = muster:Clone()
	p.Size, p.CFrame = Vector3.new(x2 - x1, 0.7, z2 - z1), CFrame.new((x1 + x2) / 2, 0.35, (z1 + z2) / 2)
	p.Parent = Wege
end
bord(6, 7.5, -32, -28)
bord(6, 7.5, -86, -42)
bord(6, 7.5, -98, -93)
bord(7.5, MITTE - 6.5, -98, -96.5)
bord(MITTE + 6.5, 140, -98, -96.5)

-- ===== Deko am Querweg symmetrisch zum Zugang =====
local deko = Wege.QuerwegDeko
for _, p in deko:GetChildren() do if p:GetAttribute("BestenlistenKopie") then p:Destroy() end end
local function nah(name, x) -- Original an seinem alten Platz oder (zweiter Lauf) an der gemerkten Stelle
	for _, p in deko:GetChildren() do
		if p.Name == name and math.abs((p:GetAttribute("BestenlistenX") or p.Position.X) - x) < 1.5 then
			p:SetAttribute("BestenlistenX", x)
			return p
		end
	end
	error(name .. " bei x " .. x .. " fehlt")
end
local function nachX(p, x) p.CFrame = CFrame.new(x - p.Position.X, 0, 0) * p.CFrame end
local function kopie(p, x)
	local k = p:Clone()
	k:SetAttribute("BestenlistenX", nil)
	k:SetAttribute("BestenlistenKopie", true)
	nachX(k, x)
	k.Parent = deko
end
for _, n in { "Laterne", "Lampe" } do
	local l = nah(n, 56)
	nachX(l, MITTE - 8.5)
	kopie(l, MITTE + 8.5)
end
nachX(nah("Bank", 38), MITTE - 20)
nachX(nah("Trog", 72), MITTE + 20)
local b1, b2 = nah("Blumenbusch", 30), nah("Blumenbusch", 46)
nachX(b1, MITTE - 28)
nachX(b2, MITTE - 13)
kopie(b1, MITTE + 28)
kopie(b2, MITTE + 13)

-- ===== Nichts durch Tafeln oder Pflaster wachsen lassen =====
local anzahl = 0
for _, p in wiese:GetChildren() do
	if p:IsA("BasePart") and p.Size.X < 20 and p.Position.Y < 6 and p.Name ~= "Hecke" then
		local x, z = p.Position.X, p.Position.Z
		local aufPlatz = x > MITTE - 35 and x < MITTE + 35 and z < -73 and z > -94
		local aufWeg = x > 5 and x < MITTE - 27 and z < -84 and z > -95
		if aufPlatz or aufWeg then
			p.Parent = lager
			anzahl += 1
		end
	end
end
return "Bestenlisten-Platz gebaut, " .. anzahl .. " Pflanzen im Lager"
