-- Bubble Safari: laesst die Farben der Regenbogen-Tiere wandern (nur lokal, nur in der Naehe). Tag "Regenbogen" setzt Mutation.lua.
local CS = game:GetService("CollectionService")
local M = require(game:GetService("ReplicatedStorage"):WaitForChild("Mutation"))
local WEITE, TAKT, RUNDE = 140, 1 / 15, 6 -- Studs, s je Schritt, s je Farbrunde
local nah, naechste = {}, 0
while true do
	task.wait(TAKT)
	local t = os.clock()
	if t >= naechste then -- Liste neu: Tiere kommen und gehen, Teile werden nachgeladen
		naechste = t + 1
		table.clear(nah)
		local kp = workspace.CurrentCamera.CFrame.Position
		for _, m in CS:GetTagged("Regenbogen") do
			if m:IsDescendantOf(workspace) and (m:GetPivot().Position - kp).Magnitude < WEITE then table.insert(nah, M.regenbogenTeile(m)) end
		end
	end
	for _, teile in nah do M.regenbogen(teile, -t / RUNDE) end
end
