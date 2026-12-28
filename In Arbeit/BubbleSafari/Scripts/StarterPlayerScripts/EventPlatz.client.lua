-- Bubble Safari: Event-Platz - Uhr am Bogen, Pfotenfeld oeffnet den Shop beim Event-Banner. Dazu: Tierschau-Feld nur fuer den Besitzer.
local Players, RS, RunService = game:GetService("Players"), game:GetService("ReplicatedStorage"), game:GetService("RunService")
local spieler = Players.LocalPlayer
local S = require(RS:WaitForChild("ShopDaten"))
local N = require(RS:WaitForChild("NeuUI"))

-- Test-Feld zur Tierschau: der Server laesst nur den Besitzer durch, alle anderen sehen es gar nicht erst
if not (spieler.UserId == game.CreatorId or RunService:IsStudio()) or workspace:GetAttribute("TestFremd") then
	task.spawn(function()
		local o = workspace:WaitForChild("Tierschau", 60)
		if not o then return end
		local function weg(p) if p:GetAttribute("NurBesitzer") then task.defer(p.Destroy, p) end end
		o.ChildAdded:Connect(weg)
		for _, p in o:GetChildren() do weg(p) end
	end)
end

local platz = workspace:WaitForChild("Map"):WaitForChild("Hub"):WaitForChild("EventPlatz", 60)
local ev = S.EVENTS[1]
if not platz or not ev then return end
local oeffnen = spieler:WaitForChild("PlayerGui"):WaitForChild("ShopUI"):WaitForChild("ShopOeffnen")
local function dauer(r)
	if r <= 0 then return "Vorbei" end
	local tage = math.floor(r / 86400)
	if tage >= 2 then return "Endet in " .. tage .. " Tagen" end
	return string.format("Endet in %02d:%02d:%02d", r // 3600, r % 3600 // 60, r % 60)
end
local MITTE = Vector3.new(-116, 0, -71.8) -- Pfotenfeld
local drauf = true -- erst nach dem Verlassen wieder oeffnen (auch wenn man dort erscheint)
while true do
	local rest = S.eventRest(ev)
	local schild = platz:FindFirstChild("Schild")
	if schild then
		for _, sg in schild:GetChildren() do
			local u = sg:FindFirstChild("Uhr")
			if u and u:GetAttribute("Rest") ~= dauer(rest) then u:SetAttribute("Rest", dauer(rest)) u.Text = dauer(rest) end -- Text selbst kann uebersetzt sein
		end
	end
	local hrp = spieler.Character and spieler.Character:FindFirstChild("HumanoidRootPart")
	local d = hrp and (hrp.Position - MITTE) * Vector3.new(1, 0, 1)
	local jetzt = d ~= nil and d.Magnitude < 3.2 and hrp.Position.Y < 9
	if jetzt and not drauf and rest > 0 and not N.istOffen() then oeffnen:Fire(0) end
	if jetzt or (d and d.Magnitude > 4.5) then drauf = jetzt end
	task.wait(0.15)
end
