-- NUR PROBE (29.12.2026), nicht im Spiel: Seifenblasen-Look (ersetzt Kristall) im Testspiel (Server): _G.blasenLook(plaetze)
--BLASENLOOK
local p=game.Players:GetPlayers()[1] or game.Players.PlayerAdded:Wait()
for i=1,40 do if p:GetAttribute("Grundstueck") then break end task.wait(.5) end
task.wait(4)
local D=require(game.ReplicatedStorage.Daten)
local DEKO=game.ServerStorage.BS_Deko
local V,CF,rgb=Vector3.new,CFrame.new,Color3.fromRGB
local g=workspace.Map.Grundstuecke["Grundstueck"..p:GetAttribute("Grundstueck")]
_G.blasenLook=function(plaetze)
	local alt=g:FindFirstChild("Probe") if alt then alt:Destroy() end
	local F=Instance.new("Folder") F.Name="Probe"
	local rng=Random.new(5)
	local x1,x2,zh,zv,mx=D.gehegeRahmen(g.Boden.Position.X,g.Boden.Position.Z,plaetze)
	g.GehegeFlaeche.Size=V(x2-x1,.4,zv-zh) g.GehegeFlaeche.CFrame=CF(mx,.7,(zh+zv)/2)
	g.Zaun:ClearAllChildren() g.Torbogen.Transparency=1
	local PINK,WEISS,TUERKIS,TUEH,GELB=rgb(238,84,150),rgb(246,244,250),rgb(38,170,200),rgb(110,215,232),rgb(250,196,60)
	local BL={rgb(200,170,255),rgb(150,215,255),rgb(255,175,225)}
	local function b(size,cf,farbe,mat,tr) local q=Instance.new("Part") q.Anchored=true q.CanCollide=false q.Size=size q.CFrame=cf q.Color=farbe q.Material=mat or Enum.Material.SmoothPlastic q.Transparency=tr or 0 q.CastShadow=size.Y>1 q.Parent=F return q end
	local function blase(pos,d,i)
		local q=b(V(d,d,d),CF(pos),BL[i%3+1],Enum.Material.Glass,.35) q.Shape=Enum.PartType.Ball q.Reflectance=.12
		b(V(.16,.12,.05)*d*1.4,CF(pos+V(d*.2,d*.24,d*.38)),rgb(255,255,255)) -- Glanzpunkt vorne
	end
	local function ring(cf,r,dicke,n,farbe,film)
		for i=0,n-1 do local w=i/n*math.pi*2 b(V(2*math.pi*r/n*1.12,dicke,dicke),cf*CFrame.Angles(0,0,w)*CF(0,r,0),farbe) end
		if film then local f=b(V(.12,r*1.9,r*1.9),cf*CFrame.Angles(0,math.pi/2,0),BL[2],Enum.Material.Glass,.45) f.Shape=Enum.PartType.Cylinder end
	end
	local function pfosten(pos,nr,dreh)
		b(V(2.8,.7,2.8),CF(pos+V(0,.35,0)),TUERKIS)
		for k=0,4 do b(V(1.9,.9,1.9),CF(pos+V(0,1.15+k*.9,0)),if k%2==0 then PINK else WEISS) end
		b(V(2.5,.5,2.5),CF(pos+V(0,5.4,0)),GELB)
		if nr%2==0 then blase(pos+V(0,6.75,0),2.4,nr//2) else ring(CF(pos+V(0,7.2,0))*CFrame.Angles(0,dreh,0),1.25,.5,8,PINK,true) end
	end
	local function feld(a,c,nr,dreh)
		local d=c-a local L=d.Magnitude local R=CF((a+c)/2)*CFrame.Angles(0,dreh,0)
		b(V(L,.6,.9),R*CF(0,.3,0),TUERKIS) b(V(L,.55,.7),R*CF(0,4.2,0),TUERKIS) b(V(L,.22,.72),R*CF(0,4.58,0),TUEH)
		for _,x in {-L/5,L/5} do ring(R*CF(x,2.25,0),1.28,.38,8,WEISS) end
		blase((R*CF(0,2.3,0)).Position,1,nr)
	end
	local nr=0
	for _,st in D.zaunStuecke(g.Boden.Position.X,g.Boden.Position.Z,plaetze) do
		local a,c=V(st[1].X,.4,st[1].Z),V(st[2].X,.4,st[2].Z) local n=math.max(1,math.round((c-a).Magnitude/8)) local s=st[3]=="Seite" local dreh=if s then math.pi/2 else 0
		for k=0,n do nr+=1 local pos=a:Lerp(c,k/n) if not (s and (k==0 or k==n)) then pfosten(pos,if s then k else nr,dreh) end if k<n then feld(pos,a:Lerp(c,(k+1)/n),k,dreh) end end
	end
	local z=-111
	for _,s in {-1,1} do local x=mx+s*8
		b(V(4.4,1.2,4.4),CF(x,.6,z),TUERKIS)
		for k=0,5 do b(V(3.1,1.4,3.1),CF(x,1.9+k*1.4,z),if k%2==0 then PINK else WEISS) end
		b(V(3.8,.5,3.8),CF(x,9.8,z),GELB)
		blase(V(x+s*.6,15.3,z+.9),3.4,s+2) blase(V(x-s*2.6,14.6,z+1.3),1.8,s+3)
		local c=DEKO.Blumenbusch:Clone() c.CFrame=CF(x+s*4.4,.3+c.Size.Y/2,z+1) c.CanCollide=false c.Parent=F
		for i=1,5 do blase(V(x+s*rng:NextNumber(1.5,3),rng:NextNumber(.8,1.4),z+2.6+rng:NextNumber(0,1)),rng:NextNumber(.9,1.6),i) end
	end
	b(V(20,3.2,2.8),CF(mx,11.6,z+.95),TUERKIS) b(V(21,.6,3.4),CF(mx,13.4,z+.95),WEISS) b(V(21,.5,3.4),CF(mx,9.85,z+.95),WEISS)
	-- grosser Seifenring auf dem Tor
	ring(CF(mx,17.6,z+.9),3.1,.95,14,PINK,true) b(V(1.3,1.2,1.3),CF(mx,14.1,z+.9),GELB)
	for i=1,8 do blase(V(mx+rng:NextNumber(-20,20),rng:NextNumber(7,13),rng:NextNumber(zh+4,zv-6)),rng:NextNumber(1.2,2.6),i) end
	F.Parent=g return #F:GetChildren()
end
return _G.blasenLook(16)
