-- KristallskorpionIdle (LocalScript in StarterPlayer.StarterPlayerScripts)
-- Per-limb idle for workspace.Kristallskorpion (export split by body part, see blocky_kit.export_roblox(groups=...)).
-- Parts are named Kristallskorpion_<Group>_<Colour>; joints come from the invisible markers Kristallskorpion_Pivot_<Group>.
-- Body (with legs) breathes and leans on its feet, the head looks around, the claws sway and pinch in
-- opposite phase, the tail nods with the breath and sways slowly, all glow parts pulse.
-- Client only: smooth, no network traffic; the server copy stays untouched.

local RunService = game:GetService("RunService")
local NAME = "Kristallskorpion"
local model = workspace:WaitForChild(NAME, 30)
if not model then return end

-- StreamingEnabled: wait until the parts are there (model is ModelStreamingMode = Persistent)
local deadline = os.clock() + 15
while not model:FindFirstChild(NAME .. "_Pivot_Tail", true) and os.clock() < deadline do task.wait(0.2) end
task.wait(0.5)

local GROUPS = { "Body", "Head", "ClawL", "ClawR", "Tail" }
local parts, pivots, rest = {}, {}, {}
for _, g in GROUPS do parts[g] = {} end
local glows = {}
local frame -- shared orientation of all parts (they come from one FBX)

for _, d in model:GetDescendants() do
	if d:IsA("BasePart") then
		local g = d.Name:match("^" .. NAME .. "_Pivot_(%w+)$")
		if g then
			pivots[g] = d.Position
		else
			local grp, colour = d.Name:match("^" .. NAME .. "_(%w+)_(%w+)$")
			if grp and parts[grp] then
				table.insert(parts[grp], d); rest[d] = d.CFrame
				frame = frame or (d.CFrame - d.CFrame.Position)
			end
			if colour == "Glow" or colour == "PedGlow" then
				table.insert(glows, { part = d, base = d.Color, phase = (grp == "Static") and math.pi or 0 })
			end
		end
	end
end
if not frame or not pivots.Body then warn("KristallskorpionIdle: parts or pivots missing"); return end

local P = {}
for g, pos in pivots do P[g] = CFrame.new(pos) * frame end
local function about(g, cf) return P[g] * cf * P[g]:Inverse() end   -- rotate around a joint
local TAU = 2 * math.pi
local function wave(t, period, phase) return math.sin(t * TAU / period + (phase or 0)) end

local t0 = os.clock()
RunService.RenderStepped:Connect(function()
	local t = os.clock() - t0
	local breath = wave(t, 3.2)
	-- body (+ legs): lift, lean on the feet, tiny turn
	local body = about("Body", CFrame.new(0, 0.06 * (breath * 0.5 + 0.5), 0)
		* CFrame.Angles(math.rad(1.0) * breath, math.rad(3) * wave(t, 11), 0))
	local limbs = {
		Body = body,
		Head = body * about("Head", CFrame.Angles(math.rad(3) * wave(t, 3.2, 1.2), math.rad(12) * wave(t, 6.4), 0)),
		ClawL = body * about("ClawL", CFrame.Angles(math.rad(4) * wave(t, 1.6), math.rad(9) * wave(t, 4.0), 0)),
		ClawR = body * about("ClawR", CFrame.Angles(math.rad(4) * wave(t, 1.6, math.pi), math.rad(9) * wave(t, 4.0, math.pi), 0)),
		Tail = body * about("Tail", CFrame.Angles(math.rad(5) * wave(t, 3.2, 0.6), math.rad(4) * wave(t, 8.0), 0)),
	}
	for g, list in parts do
		local cf = limbs[g]
		for _, p in list do p.CFrame = cf * rest[p] end
	end
	for _, gl in glows do
		local k = 0.75 + 0.25 * wave(t, 2.0, gl.phase)                    -- brightness 0.5 .. 1.0
		gl.part.Color = gl.base:Lerp(Color3.new(0, 0, 0), 1 - k)
	end
end)
