-- Bubble Safari: Event-Platz - stellt die Event-Tiere auf die Podeste (gebaut mit Bauen/EventPlatz.lua). Nach Event-Ende verschwinden sie.
local RS = game:GetService("ReplicatedStorage")
local D = require(RS:WaitForChild("Daten"))
local T = require(RS:WaitForChild("TierModelle"))
local S = require(RS:WaitForChild("ShopDaten"))
local platz = workspace:WaitForChild("Map"):WaitForChild("Hub"):FindFirstChild("EventPlatz")
local ev = S.EVENTS[1]
if not platz or not ev or S.eventRest(ev) <= 0 then return end
local rgb = Color3.fromRGB
local HOEHE = { 4.6, 5, 6.2, 6, 7.6, 8.2 } -- wie im Banner: je seltener, desto groesser

local ordner = Instance.new("Folder")
ordner.Name = "EventTiere"
local orte = {}
for _, p in platz:GetChildren() do if p.Name == "TierPlatz" then orte[p:GetAttribute("Nr")] = p end end
for i, t in S.eventTiere(ev) do
	local ort = orte[i]
	if not ort then continue end
	local ok, m = pcall(T.bauen, t.id, 1, 1)
	if not ok or not m then warn("EventPlatz: " .. t.id .. " nicht gebaut: " .. tostring(m)) continue end
	m:ScaleTo(m:GetScale() * HOEHE[i] / m:GetExtentsSize().Y)
	m:PivotTo(ort.CFrame)
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then p.Anchored, p.CanCollide = true, false end
	end
	m.Parent = ordner
	local s = D.Seltenheit[t.selten]
	local bb = Instance.new("BillboardGui")
	bb.Name, bb.Size, bb.MaxDistance, bb.StudsOffsetWorldSpace, bb.LightInfluence = "Name", UDim2.fromScale(6, 1.75), 45, Vector3.new(0, HOEHE[i] + 1.6, 0), 0
	bb.Adornee, bb.Parent = ort, ordner
	for _, z in { { t.name, 0, rgb(255, 255, 255) }, { math.floor(t.chance * 100 + 0.5) .. "% " .. s.name, 0.5, s.farbe } } do
		local l = Instance.new("TextLabel")
		l.Size, l.Position, l.BackgroundTransparency, l.Text, l.TextScaled, l.TextColor3, l.Font = UDim2.fromScale(1, 0.5), UDim2.fromScale(0, z[2]), 1, z[1], true, z[3], Enum.Font.FredokaOne
		local st = Instance.new("UIStroke")
		st.Thickness, st.Color, st.Parent = 2.5, rgb(16, 20, 54), l
		l.Parent = bb
	end
end
ordner.Parent = platz
task.spawn(function()
	while S.eventRest(ev) > 0 do task.wait(math.clamp(S.eventRest(ev), 1, 600)) end
	ordner:Destroy()
end)
