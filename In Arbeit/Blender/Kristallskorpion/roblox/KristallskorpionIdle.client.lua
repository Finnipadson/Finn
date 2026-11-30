-- KristallskorpionIdle (LocalScript in StarterPlayer.StarterPlayerScripts)
-- Idle for workspace.Kristallskorpion: the parts are merged by colour (not by body part), so the whole
-- scorpion moves as one: breathing lift + lean with the pivot at its feet, slow look-around, glow pulse.
-- Runs on the client only (smooth, no network traffic); the server copy stays untouched.

local RunService = game:GetService("RunService")
local model = workspace:WaitForChild("Kristallskorpion", 30)
if not model then return end

local BODY = { "Kristallskorpion_Main", "Kristallskorpion_Second", "Kristallskorpion_Accent", "Kristallskorpion_Glow" }
local GLOW = {
	{ name = "Kristallskorpion_Glow", phase = 0 },
	{ name = "Kristallskorpion_PedGlow", phase = math.pi },
}

-- StreamingEnabled: the model can exist before its parts have streamed in -> wait for them
-- (the model itself is set to ModelStreamingMode = Persistent in Studio)
local function findPart(n)
	local p = model:FindFirstChild(n, true)
	local deadline = os.clock() + 15
	while not p and os.clock() < deadline do
		task.wait(0.2); p = model:FindFirstChild(n, true)
	end
	return p
end
local body = {}
for _, n in BODY do
	local p = findPart(n)
	if p then table.insert(body, p) end
end
if #body == 0 then warn("KristallskorpionIdle: no scorpion parts found"); return end

-- pivot = centre of the scorpion's footprint at the bottom (feet stay on the pedestal)
local mn, mx = Vector3.new(math.huge, math.huge, math.huge), Vector3.new(-math.huge, -math.huge, -math.huge)
for _, p in body do
	local h = p.Size / 2
	for _, sx in { -1, 1 } do for _, sy in { -1, 1 } do for _, sz in { -1, 1 } do
		local w = p.CFrame:PointToWorldSpace(Vector3.new(h.X * sx, h.Y * sy, h.Z * sz))
		mn, mx = mn:Min(w), mx:Max(w)
	end end end
end
local pivot = CFrame.new(Vector3.new((mn.X + mx.X) / 2, mn.Y, (mn.Z + mx.Z) / 2)) * (body[1].CFrame - body[1].CFrame.Position)
local rest = {}
for _, p in body do rest[p] = pivot:ToObjectSpace(p.CFrame) end

local glows = {}
for _, g in GLOW do
	local p = findPart(g.name)
	if p then table.insert(glows, { part = p, phase = g.phase, base = p.Color }) end
end

local BREATH, LOOK = 3.2, 9.0   -- seconds per cycle
local t0 = os.clock()
RunService.RenderStepped:Connect(function()
	local t = os.clock() - t0
	local b = math.sin(t * 2 * math.pi / BREATH)
	local lift = 0.06 * (b * 0.5 + 0.5)                       -- studs, never below rest
	local lean = math.rad(1.2) * b                               -- rocks forward/back on its feet
	local yaw = math.rad(6) * math.sin(t * 2 * math.pi / LOOK)   -- slow look-around
	local cf = pivot * CFrame.new(0, lift, 0) * CFrame.Angles(lean, yaw, 0)
	for p, rel in rest do p.CFrame = cf * rel end
	for _, g in glows do
		local k = 0.75 + 0.25 * math.sin(t * 2 * math.pi / 2.0 + g.phase)   -- 0.5 .. 1.0 brightness
		g.part.Color = g.base:Lerp(Color3.new(0, 0, 0), 1 - k)
	end
end)
