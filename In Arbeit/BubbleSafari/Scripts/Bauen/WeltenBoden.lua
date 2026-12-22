-- Bubble Safari: gemalte Boeden fuer Pilzwald bis Kristallhoehle (Edit-Modus, nach Map.lua). Bilder: Texturen/welten_boden.py, je 100 lang.
-- Baut nur ins Lager und markiert die alten Stuecke; einsetzen mit BodenWechsel.lua ("gemalt"), zurueck mit "alt".
local BILDER = { 
	"rbxassetid://103852796654423", "rbxassetid://122213076365155", "rbxassetid://113040462511398", "rbxassetid://118444609426259", "rbxassetid://102201769070495",
	"rbxassetid://131577352109816", "rbxassetid://72551507934412", "rbxassetid://81915137971535", "rbxassetid://93603459156073", "rbxassetid://124359787658137",
	"rbxassetid://139058302451449", "rbxassetid://106104066666660", "rbxassetid://125000919596823", "rbxassetid://111345179275203", "rbxassetid://104961185563941",
	"rbxassetid://74910363112024", "rbxassetid://113315103261207", "rbxassetid://71789523314111", "rbxassetid://79314197213298", "rbxassetid://82034080791427",
	"rbxassetid://132094732308840", "rbxassetid://133680793727960", "rbxassetid://80333072610966", "rbxassetid://123271836085749", "rbxassetid://98963827855924",
	"rbxassetid://73132547829009", "rbxassetid://82815797317319", "rbxassetid://137629201675198", "rbxassetid://129840587307674", "rbxassetid://126789218504624",
	"rbxassetid://79703183823841", "rbxassetid://90545396782019", "rbxassetid://80036091545359", "rbxassetid://128589267170491", "rbxassetid://113328570149828",
	"rbxassetid://91220663443711", "rbxassetid://136729469169788", "rbxassetid://130828584560828", "rbxassetid://111765642221598", "rbxassetid://107593597929160",
	"rbxassetid://131856941306764", "rbxassetid://86052255117120", "rbxassetid://137937878448544", "rbxassetid://72315055986832", "rbxassetid://90495023883851",
	"rbxassetid://99736849856351", "rbxassetid://122237125364687", "rbxassetid://71885538676547", "rbxassetid://122318156335944", "rbxassetid://122334621595532",
	"rbxassetid://136804500709499", "rbxassetid://80861220222769", "rbxassetid://93441205997368", "rbxassetid://87306658560293", "rbxassetid://99798236896918",
	"rbxassetid://77977621238481", "rbxassetid://87845081071447", "rbxassetid://97865985746136", "rbxassetid://72283547769968", "rbxassetid://96090306592038",
	"rbxassetid://95133568959706",
 } -- ab z 600, je 100
local WIESE6 = "rbxassetid://101813152383328" -- letztes Bild der Wiese (blendet in den Pilzwald)
local PILZWASSER = string.split("f00000,f00000,f00000,fc0000,7c0000,7c0000,780000,780000,780000,780000,780000,700000,700000,700000,e00000,e00000,e00000,e00000,c00000,e00000,e00000,e00000,600000,700000,700000,300000,300000,300000,380000,300000,700000,700060,7000f0,700070,f00000,f00000,f00000,f00000,ff0000,ff0000,7e0000,780000,7c0000,3c0000,3e0000,1e0000,1e0000,f0000,f0060,f0060,70000,78000,78000,7f020,7f870,7f860,ffc00,1ff800,1ff800,3ffc00,3ffc00,3ffc00,3ffc00,1ffc00,1ff800,1fe000,1fe000,fc000,f8000,20000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,c0000,c0000,c0000,0,0,0,0,0,40,e0,e0,0,0,0,0,0,0,0,0,0,0,0,0", ",") -- 4er-Raster ab z 600, Bit = Spalte ab x -50
local SS, Tal = game:GetService("ServerStorage"), workspace.Map.Tal
local lager = SS:FindFirstChild("BodenLager") or Instance.new("Folder")
lager.Name, lager.Parent = "BodenLager", SS
local function marke(o, fassung, heim) o:SetAttribute("BodenFassung", fassung) o:SetAttribute("BodenHeim", heim) end
for _, c in lager:GetChildren() do if c:GetAttribute("BodenFassung") == "gemalt" then c:Destroy() end end
local weg = 0
for _, w in { { "Pilzwald", 600, 1400, "326e58" }, { "Sumpf", 1400, 2400, "626e3a" }, { "Wueste", 2400, 3600, "e6be78" }, { "Schnee", 3600, 5000, "f0f5fa" }, { "Kristall", 5000, 6620, "3c345a" } } do
	local ort = Tal[w[1]]
	for _, c in ort:GetChildren() do
		if c:GetAttribute("BodenFassung") == "gemalt" then c:Destroy() elseif c.Name == "Boden" then marke(c, "alt", w[1]) end
	end
	for _, c in ort.BodenDeko:GetChildren() do -- flache Wasser-/Eisscheiben sind jetzt gemalt; im Pilzwald auch Pflanzen, die im Bach stuenden
		if c:IsA("BasePart") then
			local p, raus = c.Position, false
			if (c.Name == "Wasser" or c.Name == "Eis") and p.Y < 0.4 then raus = true
			elseif w[1] == "Pilzwald" and c.Name ~= "Seerose" and c.Name ~= "Partikel" then
				local zeile = tonumber(PILZWASSER[(p.Z - 600) // 4 + 1] or "0", 16)
				raus = bit32.btest(zeile, bit32.lshift(1, math.clamp((p.X + 50) // 4, 0, 24)))
			end
			if raus then marke(c, "alt", w[1] .. "/BodenDeko") weg += 1 end
		end
	end
	local f = Instance.new("Folder")
	f.Name = "Boden_Gemalt"
	marke(f, "gemalt", w[1])
	for z = w[2], w[3] - 1, 100 do
		local l = math.min(100, w[3] - z)
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.CanTouch, p.TopSurface, p.BottomSurface = "Boden", true, false, Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Size, p.CFrame = Vector3.new(100, 1, l), CFrame.new(0, -0.5, z + l / 2) * CFrame.Angles(0, math.pi, 0)
		p.Color, p.Material = Color3.fromHex(w[4]), Enum.Material.SmoothPlastic
		local d = Instance.new("Decal")
		d.Name, d.Face, d.Texture = "BodenBild", Enum.NormalId.Top, BILDER[(z - 600) / 100 + 1]
		d.Parent = p
		p.Parent = f
	end
	f.Parent = lager
end
local w6 = 0
for _, o in { Tal.Wiese, SS:FindFirstChild("WieseLager") } do
	local b = o:FindFirstChild("Boden_Gemalt")
	if b then for _, p in b:GetChildren() do if p.Position.Z > 540 then p.BodenBild.Texture = WIESE6 w6 += 1 end end end
end
return ("%d alte Teile ausgeblendet, Wiesenende %d"):format(weg, w6)
