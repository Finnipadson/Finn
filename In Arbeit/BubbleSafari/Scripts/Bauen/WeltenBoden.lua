-- Bubble Safari: gemalte Boeden fuer Pilzwald bis Kristallhoehle (Edit-Modus, nach Map.lua). Bilder: Texturen/welten_boden.py, je 100 lang.
-- Baut nur ins Lager und markiert die alten Stuecke; einsetzen mit BodenWechsel.lua ("gemalt"), zurueck mit "alt".
local BILDER = {
	"rbxassetid://130078316754733", "rbxassetid://93241844252940", "rbxassetid://86239378215558", "rbxassetid://124938408519622", "rbxassetid://100186097144569",
	"rbxassetid://114286979987906", "rbxassetid://132935330596556", "rbxassetid://71437321190920", "rbxassetid://127225681467212", "rbxassetid://117332615541148",
	"rbxassetid://85075430109312", "rbxassetid://101897493269834", "rbxassetid://81021120768145", "rbxassetid://103888784275419", "rbxassetid://109888876302109",
	"rbxassetid://85009288725447", "rbxassetid://131060097997796", "rbxassetid://104089789429446", "rbxassetid://100852629405307", "rbxassetid://93959472634398",
	"rbxassetid://109349758988476", "rbxassetid://137749570869243", "rbxassetid://136330732654460", "rbxassetid://74252958683804", "rbxassetid://102261400267546",
	"rbxassetid://119715699376537", "rbxassetid://82124802170426", "rbxassetid://78854698323647", "rbxassetid://73968064817219", "rbxassetid://100289259641702",
	"rbxassetid://132819890852144", "rbxassetid://125303720942141", "rbxassetid://74024839007148", "rbxassetid://100932784334737", "rbxassetid://79340954152057",
	"rbxassetid://105956307633265", "rbxassetid://127173118959854", "rbxassetid://81023565339085", "rbxassetid://88050777552785", "rbxassetid://112262250746171",
	"rbxassetid://122255645848937", "rbxassetid://115783133182418", "rbxassetid://119957993684852", "rbxassetid://113105257442024", "rbxassetid://109230959792564",
	"rbxassetid://96669451402996", "rbxassetid://94509766479700", "rbxassetid://130079675716539", "rbxassetid://109482848792700", "rbxassetid://75623926043453",
	"rbxassetid://77137116711901", "rbxassetid://95858682729818", "rbxassetid://92765905464514", "rbxassetid://70978451036455", "rbxassetid://77434071945413",
	"rbxassetid://103623039363732", "rbxassetid://76935026559069", "rbxassetid://78461809359775", "rbxassetid://110624778214315", "rbxassetid://140184677077769",
	"rbxassetid://140593437602446",
} -- ab z 600, je 100
local WIESE6 = "rbxassetid://81675482548990" -- letztes Bild der Wiese (blendet in den Pilzwald)
local PILZWASSER = string.split("f00000,f00000,f00000,fc0000,7c0000,7c0000,780000,780000,780000,780000,780000,700000,700000,700000,e00000,e00000,e00000,e00000,c00000,e00000,e00000,e00000,600000,700000,700000,300000,300000,300000,380000,300000,700000,700060,7000f0,700070,f00000,f00000,f00000,f00000,ff0000,ff0000,7e0000,780000,7c0000,3c0000,3e0000,1e0000,1e0000,f0000,f0060,f0060,70000,78000,78000,7f020,7f870,7f860,ffc00,1ff800,1ff800,3ffc00,3ffc00,3ffc00,3ffc00,1ffc00,1ff800,1fe000,1fe000,fc000,f8000,20000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,c0000,c0000,c0000,0,0,0,0,0,40,e0,e0,0,0,0,0,0,0,0,0,0,0,0,0", ",") -- 4er-Raster ab z 600, Bit = Spalte ab x -50
assert(workspace.Map:GetAttribute("Laengen") ~= "kurz", "erst WeltenKuerzen auf lang stellen")
local SS, Tal = game:GetService("ServerStorage"), workspace.Map.Tal
assert((workspace.Map:GetAttribute("Boeden") or "alt") == "alt", "erst BodenWechsel auf alt, sonst fehlen die alten Teile")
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
			if raus then marke(c, "alt", w[1] .. "/BodenDeko") weg += 1 else marke(c, nil, nil) end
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
