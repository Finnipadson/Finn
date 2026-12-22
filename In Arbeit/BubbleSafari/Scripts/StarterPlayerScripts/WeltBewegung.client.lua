-- Bubble Safari: bewegte Dinge in den Welten (nur lokal). Model mit Tag "WeltDreh" + PrimaryPart (Nabe) dreht sich um dessen Z-Achse, Attribut Tempo = Grad/s.
local CS = game:GetService("CollectionService")
local cam = workspace.CurrentCamera
local WEITE = 600
local dreher = {}
local function neu(m)
	if not m:IsDescendantOf(workspace) then return end
	local nabe = m.PrimaryPart or m:WaitForChild("Part", 10)
	if not nabe then return end
	local d = { mitte = nabe.CFrame, tempo = m:GetAttribute("Tempo") or 30, teile = {}, ab = {}, ziel = {} }
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then table.insert(d.teile, p) table.insert(d.ab, d.mitte:ToObjectSpace(p.CFrame)) end
	end
	dreher[m] = d
end
for _, m in CS:GetTagged("WeltDreh") do task.spawn(neu, m) end
CS:GetInstanceAddedSignal("WeltDreh"):Connect(neu)
CS:GetInstanceRemovedSignal("WeltDreh"):Connect(function(m) dreher[m] = nil end)
game:GetService("RunService").RenderStepped:Connect(function()
	for _, d in dreher do
		if (d.mitte.Position - cam.CFrame.Position).Magnitude < WEITE then
			local c = d.mitte * CFrame.Angles(0, 0, math.rad(os.clock() * d.tempo % 360))
			for i, a in d.ab do d.ziel[i] = c * a end
			workspace:BulkMoveTo(d.teile, d.ziel, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end
end)
