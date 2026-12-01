-- BlockIdle (LocalScript in StarterPlayer.StarterPlayerScripts)
-- Generic per-limb idle for blocky-figure models exported with blocky_kit.export_roblox(groups=...).
-- Parts are named <Model>_<Group>_<Colour>; joints are the invisible markers <Model>_Pivot_<Group>.
-- Add a model by adding an entry to FIGURES. Every motion is a sine wave:
--   { amplitude, period in seconds, phase in radians }   (angles in degrees, lift in studs)
-- A limb moves relative to its parent (default "Body"), so head/wings/tail follow the breathing body.
-- Client only: smooth, no network traffic; the server copy stays untouched.

local RunService = game:GetService("RunService")
local TAU = 2 * math.pi

local FIGURES = {
	Kristallskorpion = {
		Body  = { lift = { 0.06, 3.2 }, pitch = { 1.0, 3.2 }, yaw = { 3, 11 } },
		Head  = { pitch = { 3, 3.2, 1.2 }, yaw = { 12, 6.4 } },
		ClawL = { pitch = { 4, 1.6 }, yaw = { 9, 4.0 } },
		ClawR = { pitch = { 4, 1.6, math.pi }, yaw = { 9, 4.0, math.pi } },
		Tail  = { pitch = { 5, 3.2, 0.6 }, yaw = { 4, 8.0 } },
	},
	Hoehlendrache = {
		Body  = { lift = { 0.12, 3.6 }, pitch = { 1.2, 3.6 }, yaw = { 2, 12 } },
		Head  = { pitch = { 4, 3.6, 1.0 }, yaw = { 14, 7.0 } },
		WingL = { roll = { 10, 3.6, 0.4 }, yaw = { 3, 3.6, 1.0 } },
		WingR = { roll = { -10, 3.6, 0.4 }, yaw = { -3, 3.6, 1.0 } },
		Tail1 = { yaw = { 6, 6.0 } },
		Tail2 = { parent = "Tail1", yaw = { 10, 6.0, -1.0 } },
	},
	Kristallhai = {   -- floats above its pedestal: big bob, swim wave through the tail, snapping jaw
		Body  = { lift = { 0.8, 4.0 }, pitch = { 2, 4.0, 1.0 }, roll = { 2, 6.0 }, yaw = { 4, 8.0 } },
		Head  = { yaw = { 5, 2.4, 0.6 } },
		Jaw   = { parent = "Head", pitch = { 8, 2.6 } },
		FinL  = { roll = { 12, 2.4 } },
		FinR  = { roll = { -12, 2.4 } },
		Tail1 = { yaw = { 8, 2.4 } },
		Tail2 = { parent = "Tail1", yaw = { 14, 2.4, -1.2 } },
	},
}
local GLOW_COLOURS = { Glow = true, PedGlow = true }

local function wave(t, w)
	if not w then return 0 end
	return w[1] * math.sin(t * TAU / w[2] + (w[3] or 0))
end

local function setup(name, cfg)
	local model = workspace:WaitForChild(name, 30)
	if not model then return end
	-- StreamingEnabled: wait for the joint markers (model should be ModelStreamingMode = Persistent)
	local deadline = os.clock() + 15
	while os.clock() < deadline do
		local ok = true
		for g in cfg do if not model:FindFirstChild(name .. "_Pivot_" .. g, true) then ok = false end end
		if ok then break end
		task.wait(0.2)
	end
	task.wait(0.5)

	local parts, pivots, rest, glows, frame = {}, {}, {}, {}, nil
	for g in cfg do parts[g] = {} end
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			local pg = d.Name:match("^" .. name .. "_Pivot_(%w+)$")
			if pg then
				pivots[pg] = d.Position
			else
				local grp, colour = d.Name:match("^" .. name .. "_(%w+)_(%w+)$")
				if grp and parts[grp] then
					table.insert(parts[grp], d); rest[d] = d.CFrame
					frame = frame or (d.CFrame - d.CFrame.Position)
				end
				if colour and GLOW_COLOURS[colour] then
					table.insert(glows, { part = d, base = d.Color, phase = (grp == "Static") and math.pi or 0 })
				end
			end
		end
	end
	if not frame then warn("BlockIdle: no parts for " .. name); return end

	local P = {}
	for g, pos in pivots do P[g] = CFrame.new(pos) * frame end
	-- parents first: Body, then limbs whose parent is already resolved
	local order, done = {}, {}
	local function add(g)
		if done[g] or not cfg[g] or not P[g] then return end
		local parent = cfg[g].parent or (g ~= "Body" and "Body" or nil)
		if parent then add(parent) end
		done[g] = true; table.insert(order, g)
	end
	for g in cfg do add(g) end

	local t0 = os.clock()
	RunService.RenderStepped:Connect(function()
		local t = os.clock() - t0
		local delta = {}
		for _, g in order do
			local c = cfg[g]
			local lift = c.lift and c.lift[1] * 0.5 * (1 + math.sin(t * TAU / c.lift[2] + (c.lift[3] or 0))) or 0   -- never below rest
			local local_ = CFrame.new(0, lift, 0)
				* CFrame.Angles(math.rad(wave(t, c.pitch)), math.rad(wave(t, c.yaw)), math.rad(wave(t, c.roll)))
			local own = P[g] * local_ * P[g]:Inverse()
			local parent = c.parent or (g ~= "Body" and "Body" or nil)
			delta[g] = (parent and delta[parent] or CFrame.identity) * own
			for _, p in parts[g] do p.CFrame = delta[g] * rest[p] end
		end
		for _, gl in glows do
			local k = 0.75 + 0.25 * math.sin(t * TAU / 2.0 + gl.phase)   -- brightness 0.5 .. 1.0
			gl.part.Color = gl.base:Lerp(Color3.new(0, 0, 0), 1 - k)
		end
	end)
end

for name, cfg in FIGURES do task.spawn(setup, name, cfg) end
