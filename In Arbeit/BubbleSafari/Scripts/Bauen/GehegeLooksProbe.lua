-- NUR PROBE (29.12.2026), nicht im Spiel: baut im Testspiel (Server) die Gehege-Looks 1 Holz, 2 Stein, 3 Kristall, 4 Gold am eigenen Grundstueck: _G.baueLook(look, plaetze)
-- Danach geaendert: Kristallspitzen nicht Neon, Tuerkis 40/170/215, Holz 88/52/32 + 108/66/40, Blumen + Ranken am Steintor; Gold ohne Bodenstreifen, Torfluegel und Brunnen, mit Blumenbueschen
--GEHEGELOOKS
local p=game.Players:GetPlayers()[1] or game.Players.PlayerAdded:Wait()
for i=1,40 do if p:GetAttribute("Grundstueck") then break end task.wait(.5) end
task.wait(4)
local D=require(game.ReplicatedStorage.Daten)
local DEKO=game.ServerStorage.BS_Deko
local V,CF,rgb=Vector3.new,CFrame.new,Color3.fromRGB
local g=workspace.Map.Grundstuecke["Grundstueck"..p:GetAttribute("Grundstueck")]
_G.baueLook=function(look,plaetze)
	local alt=g:FindFirstChild("Probe") if alt then alt:Destroy() end
	local F=Instance.new("Folder") F.Name="Probe"
	local rng=Random.new(7)
	local x1,x2,zh,zv,mx=D.gehegeRahmen(g.Boden.Position.X,g.Boden.Position.Z,plaetze)
	g.GehegeFlaeche.Size=V(x2-x1,.4,zv-zh) g.GehegeFlaeche.CFrame=CF(mx,.7,(zh+zv)/2)
	g.Zaun:ClearAllChildren()
	g.Torbogen.Transparency=if look==1 then 0 else 1
	if look==1 then D.zaunBauen(g.Zaun,g.Boden.Position.X,g.Boden.Position.Z,plaetze,DEKO) return end
	local function b(size,cf,farbe,mat,tr)
		local q=Instance.new("Part") q.Anchored=true q.Size=size q.CFrame=cf q.Color=farbe q.Material=mat or Enum.Material.SmoothPlastic q.Transparency=tr or 0 q.CanCollide=false q.CastShadow=size.Y>1
		q.Parent=F return q
	end
	local function deko(name,pos,sk,dreh) local v=DEKO:FindFirstChild(name) if not v then return end local c=v:Clone() c.Size=c.Size*(sk or 1) c.CFrame=CF(pos+V(0,c.Size.Y/2,0))*CFrame.Angles(0,dreh or 0,0) c.CanCollide=false c.Parent=F return c end
	local function licht(q,farbe,r) local l=Instance.new("PointLight") l.Color=farbe l.Range=r or 12 l.Brightness=1 l.Parent=q end
	local GRAU={rgb(150,152,164),rgb(134,137,150),rgb(166,168,178),rgb(142,150,150)}
	local INDIGO={rgb(62,52,120),rgb(74,62,140),rgb(54,46,106)}
	local KR={rgb(80,205,255),rgb(240,105,215),rgb(160,100,255)}
	local WEISS,GOLD,GOLDH,BLAU=rgb(244,243,250),rgb(250,190,45),rgb(255,222,100),rgb(36,52,150)
	local function kristalle(pos,sk,n)
		for i=1,n or 3 do
			local w=(i/(n or 3))*math.pi*2+rng:NextNumber(0,1)
			local h=(if i==1 then 3.2 else rng:NextNumber(1.6,2.4))*sk
			local c=KR[(i+math.floor(pos.X+pos.Z))%3+1]
			local basis=CF(pos)*(if i==1 then CFrame.Angles(.06,w,0) else CFrame.Angles(0,w,0)*CF(0,0,-.55*sk)*CFrame.Angles(-.42,0,0))
			b(V(.9,h,.9)*V(sk,1,sk),basis*CF(0,h/2,0),c)
			b(V(.58,.6,.58)*sk,basis*CF(0,h+.28*sk,0),c:Lerp(rgb(255,255,255),.45),Enum.Material.Neon)
		end
	end
	local function pfosten(pos,nr)
		if look==2 then
			for k=0,3 do local s=if k==0 then 2.6 else 2.1 b(V(s,1.15,s),CF(pos+V(rng:NextNumber(-.08,.08),.55+k*1.15,rng:NextNumber(-.08,.08))),GRAU[(nr+k)%4+1]) end
			b(V(2.8,.6,2.8),CF(pos+V(0,4.9,0)),GRAU[3])
			if nr%2==0 then
				b(V(1.5,.3,1.5),CF(pos+V(0,5.35,0)),rgb(52,48,62))
				local l=b(V(1.1,1.3,1.1),CF(pos+V(0,6.1,0)),rgb(255,214,100),Enum.Material.Neon) licht(l,rgb(255,200,110))
				b(V(1.7,.35,1.7),CF(pos+V(0,6.9,0)),rgb(52,48,62)) b(V(.9,.35,.9),CF(pos+V(0,7.2,0)),rgb(52,48,62))
				for _,e in {{-1,-1},{1,-1},{-1,1},{1,1}} do b(V(.22,1.3,.22),CF(pos+V(e[1]*.58,6.1,e[2]*.58)),rgb(52,48,62)) end
			end
		elseif look==3 then
			b(V(2.8,1,2.8),CF(pos+V(0,.5,0)),INDIGO[3]) b(V(2,3.2,2),CF(pos+V(0,2.5,0)),INDIGO[nr%3+1]) b(V(2.1,.3,2.1),CF(pos+V(0,2.6,0)),rgb(95,225,255),Enum.Material.Neon) b(V(2.6,.6,2.6),CF(pos+V(0,4.3,0)),INDIGO[2])
			kristalle(pos+V(0,4.5,0),if nr%2==0 then 1 else .7,4)
		else
			b(V(3,.8,3),CF(pos+V(0,.4,0)),GOLD) b(V(2.3,4.4,2.3),CF(pos+V(0,2.9,0)),WEISS)
			for _,e in {V(0,0,1),V(0,0,-1),V(1,0,0),V(-1,0,0)} do b(V(.12+1.05*math.abs(e.Z),2.2,.12+1.05*math.abs(e.X)),CF(pos+V(0,2.9,0)+e*1.14),BLAU) local r=CF(pos+V(0,3.1,0)+e*1.2)*(if e.X~=0 then CFrame.Angles(math.rad(45),0,0) else CFrame.Angles(0,0,math.rad(45))) b(V(.12+.45*math.abs(e.Z),.57,.12+.45*math.abs(e.X)),r,rgb(90,235,255),Enum.Material.Neon) end
			b(V(3,.6,3),CF(pos+V(0,5.3,0)),GOLD) b(V(2.2,.5,2.2),CF(pos+V(0,5.8,0)),GOLDH)
			if nr%2==0 then local q=b(V(1.9,1.9,1.9),CF(pos+V(0,7,0)),rgb(225,190,255),Enum.Material.Glass,.15) q.Shape=Enum.PartType.Ball licht(q,rgb(255,225,150),10) else b(V(1.2,1.2,1.2),CF(pos+V(0,6.7,0))*CFrame.Angles(math.rad(45),0,math.rad(35)),GOLDH) end
		end
	end
	local function feld(a,c,nr)
		local d=c-a local L=d.Magnitude local R=CFrame.lookAt((a+c)/2,(a+c)/2+d:Cross(V(0,1,0))) -- X entlang
		if look==2 then
			for k=0,1 do local n=3 for i=0,n-1 do b(V(L/n-.06,1.05,1.5+rng:NextNumber(-.15,.2)),R*CF(-L/2+(i+.5)*L/n,.55+k*1.05,0),GRAU[(i*2+k+nr)%4+1]) end end
			b(V(L,.35,1.9),R*CF(0,2.3,0),GRAU[3])
			for _,h in {3.1,4.1} do b(V(L,.55,.5),R*CF(0,h,0),rgb(139,88,52)) end
		elseif look==3 then
			b(V(L,.7,1),R*CF(0,.35,0),INDIGO[3])
			b(V(L,.45,.45),R*CF(0,3.5,0),rgb(95,225,255),Enum.Material.Neon) b(V(L,.7,.6),R*CF(0,2,0),INDIGO[2])
			for i=1,2 do kristalle((R*CF(-L/2+i*L/3,.5,0)).Position,.62,2) end
		else
			b(V(L,.7,1.2),R*CF(0,.35,0),WEISS) b(V(L,.5,.7),R*CF(0,4.4,0),GOLD) b(V(L,.35,.5),R*CF(0,1.3,0),GOLD)
			for i=1,4 do b(V(.5,2.9,.5),R*CF(-L/2+i*L/5,2.8,0),WEISS) b(V(.85,.85,.3),R*CF(-L/2+i*L/5,2.9,0)*CFrame.Angles(0,0,math.rad(45)),GOLDH) end
		end
	end
	local nr=0
	for _,st in D.zaunStuecke(g.Boden.Position.X,g.Boden.Position.Z,plaetze) do
		local a,c=V(st[1].X,.4,st[1].Z),V(st[2].X,.4,st[2].Z) local n=math.max(1,math.round((c-a).Magnitude/8))
		for k=0,n do nr+=1 local pos=a:Lerp(c,k/n) if not (st[3]=="Seite" and (k==0 or k==n)) then pfosten(pos,if st[3]=="Seite" then k else nr) end if k<n then feld(pos,a:Lerp(c,(k+1)/n),k) end end
	end
	-- Torbogen
	local z=-111
	for _,s in {-1,1} do local x=mx+s*8
		if look==2 then
			for k=0,7 do b(V(3+(if k==0 then .8 else 0),1.25,3+(if k==0 then .8 else 0)),CF(x+rng:NextNumber(-.1,.1),.62+k*1.25,z),GRAU[(k*3+s+1)%4+1]) end
			local l=b(V(1.2,1.5,1.2),CF(x,7.2,z+2.4),rgb(255,214,100),Enum.Material.Neon) licht(l,rgb(255,200,110),16) b(V(1.7,.35,1.7),CF(x,8.1,z+2.4),rgb(52,48,62)) b(V(1.5,.3,1.5),CF(x,6.35,z+2.4),rgb(52,48,62))
			deko("Blumenbusch",V(x+s*4,.3,z+1),1,0)
		elseif look==3 then
			b(V(4.2,1.4,4.2),CF(x,.7,z),INDIGO[3]) b(V(3,9,3),CF(x,5.9,z),INDIGO[1]) for _,h in {3.2,8.6} do b(V(3.2,.35,3.2),CF(x,h,z),rgb(95,225,255),Enum.Material.Neon) end
			kristalle(V(x+s*2.2,.3,z+1.6),1.5,5) kristalle(V(x,13.1,z),1.5,5)
		else
			b(V(4.4,1.2,4.4),CF(x,.6,z),GOLD) b(V(3.2,9.4,3.2),CF(x,5.6,z),WEISS) b(V(3.8,.6,3.8),CF(x,9.9,z),GOLD)
			b(V(1.9,5.4,.2),CF(x,5.9,z+1.65),BLAU) b(V(1,1,.25),CF(x,6.3,z+1.75)*CFrame.Angles(0,0,math.rad(45)),GOLDH)
			local q=b(V(2.8,2.8,2.8),CF(x,15,z),rgb(225,190,255),Enum.Material.Glass,.15) q.Shape=Enum.PartType.Ball b(V(2.6,.6,2.6),CF(x,13.5,z),GOLD)
			for i=1,3 do b(V(3.4-i*.7,1.1,.6),CF(x+s*(2.6+(3.4-i*.7)/2-.9),11.6-i*1.25,z)*CFrame.Angles(0,0,s*.25),if i==2 then GOLDH else WEISS) end -- Fluegel
		end
	end
	if look==2 then b(V(21,3.2,2.8),CF(mx,11.55,z+.95),rgb(118,72,42)) b(V(22,.7,3.4),CF(mx,13.4,z+.95),GRAU[3]) b(V(22,.6,3.4),CF(mx,9.75,z+.95),GRAU[2])
	elseif look==3 then b(V(20,3.4,2.8),CF(mx,11.55,z+.95),INDIGO[1]) for _,h in {9.8,13.3} do b(V(20.4,.35,3),CF(mx,h,z+.95),rgb(95,225,255),Enum.Material.Neon) end kristalle(V(mx,13.3,z),1.1,5)
	else b(V(20,3.2,2.8),CF(mx,11.55,z+.95),BLAU) b(V(21,.7,3.4),CF(mx,13.3,z+.95),GOLD) b(V(21,.6,3.4),CF(mx,9.8,z+.95),GOLD) local k=deko("Krone",V(mx,13.6,z+.9),1) end
	-- Innen und aussen
	local by=.9
	if look==2 then
		for i=1,9 do local s=if i%2==0 then 1 else -1 deko("Blumen",V(mx+s*26.3,.3,zv-3-i*(zv-zh-6)/10),.55,i) end
		for _,x in {-19,-12,12,19} do deko("Blumen",V(mx+x,.3,zv+2.4),.55,x) end
	elseif look==3 then
		local t=V(mx+13,by,zv-15)
		for i,s in {V(12,.12,8),V(8,.14,12),V(10.5,.13,10.5)} do b(s,CF(t+V(0,i*.01,0)),rgb(70,190,240)) end
		for i,s in {V(13.4,.1,9.4),V(9.4,.1,13.4),V(12,.1,12)} do b(s,CF(t-V(0,.02,0)),INDIGO[2]) end
		deko("Seerose",t+V(-2,0,2),.8,1) deko("Seerose",t+V(3,0,-2),.7,3) kristalle(t+V(6.5,-.1,-6),1.3,5) kristalle(V(mx-19,by,zh+5),1.6,5) kristalle(V(mx+20,by,zh+5),1.2,5)
	elseif look==4 then
		local t=V(mx,by,zh+10)
		b(V(13,.9,13),CF(t+V(0,.45,0)),WEISS) b(V(13.6,.4,13.6),CF(t+V(0,.2,0)),GOLD) b(V(11.4,.2,11.4),CF(t+V(0,.95,0)),rgb(80,200,250))
		b(V(2.4,4,2.4),CF(t+V(0,2.6,0)),WEISS) b(V(6.4,.8,6.4),CF(t+V(0,4.6,0)),GOLD) b(V(5.4,.3,5.4),CF(t+V(0,5,0)),rgb(120,220,255)) b(V(1.4,2,1.4),CF(t+V(0,6,0)),WEISS)
		local q=b(V(3,3,3),CF(t+V(0,8.4,0)),rgb(225,190,255),Enum.Material.Glass,.2) q.Shape=Enum.PartType.Ball
		for _,e in {V(2.9,0,0),V(-2.9,0,0),V(0,0,2.9),V(0,0,-2.9)} do b(V(.9,3.8,.9),CF(t+V(0,2.9,0)+e),rgb(150,230,255),Enum.Material.Glass,.35) end
		for i=1,9 do local s=rng:NextNumber(1.2,2.8) local q=b(V(s,s,s),CF(mx+rng:NextNumber(-21,21),rng:NextNumber(6,13),rng:NextNumber(zh+4,zv-4)),({rgb(255,190,235),rgb(180,225,255),rgb(220,195,255)})[i%3+1],Enum.Material.Glass,.55) q.Shape=Enum.PartType.Ball end
		for _,x in {-6.2,6.2} do for i=0,3 do b(V(.9,.1,7),CF(mx+x*.7,by+.02,zv-5-i*8),GOLDH) end end
	end
	F.Parent=g
	return #F:GetChildren()
end
local r=_G.baueLook(2,12)
return g.Name.." "..r.." "..tostring(g.GehegeFlaeche.Position)
