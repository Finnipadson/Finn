-- Probe: drei Tiere x (normal + 6 Mutationen) weit ueber der Karte (nur Edit, wird nicht gespeichert). Erwartet F = MutationFarben.
return function(F, tiere, M)
	local TM = require(game.ReplicatedStorage.TierModelle)
	local alt = workspace:FindFirstChild("MutationProbe")
	if alt then alt:Destroy() end
	local o = Instance.new("Folder")
	o.Name = "MutationProbe"
	o.Parent = workspace
	local boden = Instance.new("Part")
	boden.Anchored, boden.Size, boden.CFrame, boden.Color, boden.Material = true, Vector3.new(120, 1, 60), CFrame.new(0, 999.5, 0), Color3.fromRGB(110, 190, 90), Enum.Material.SmoothPlastic
	boden.Parent = o
	for z, art in tiere do
		local bilder
		for x, name in { "", "Gold", "Frost", "Blitz", "Lava", "Galaxie", "Regenbogen" } do
			local m = TM.bauen(art, 1, 1)
			m:PivotTo(CFrame.new((4 - x) * 13, 1000, (z - 2) * 15) * CFrame.Angles(0, math.rad(20), 0))
			m.Name = art .. name
			for _, p in m:GetDescendants() do
				if p:IsA("MeshPart") then
					bilder = bilder or F.bilder(p.TextureID)
					if name == "Regenbogen" then
						p.TextureID = ""
						local s = Instance.new("SurfaceAppearance")
						s.AlphaMode = Enum.AlphaMode.Overlay
						s.ColorMapContent = Content.fromObject(bilder[name])
						s.Parent = p
					elseif bilder[name] then p.TextureContent = Content.fromObject(bilder[name]) end
					if name == "Gold" and p.Material ~= Enum.Material.Neon then p.Reflectance = 0.12 end
				end
			end
			if name == "Regenbogen" then M.regenbogen(M.regenbogenTeile(m), 0) end
			if name ~= "" then M.effekte(m, name) end
			m.Parent = o
		end
	end
	return "ok"
end
