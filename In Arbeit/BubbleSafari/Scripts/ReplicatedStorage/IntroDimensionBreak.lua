-- Bubble Safari: IntroDimensionBreak (ModuleScript). Anfang der Enthuellung "Dimensionsbruch": die Blase wird in einen Riss gesaugt, dahinter kommt das Tier als Schatten naeher und bricht heraus.
-- Aus der ZIP des Users (andere KI, Prompt Konzepte/prompts-reveals/1-dimensionsbruch.txt). Bei uns geaendert (ctx.eigen = true): die echte Seifenblase und das echte, bewegte Tier werden
-- vom PetRevealController gefuehrt; das Modul liefert dafuer suck (0..1), mouth (Ort des Risses), pose (Mitte des Tiers), approach (0..1) und lit (Augen 0..1). Glasblase und Kugelaugen entfallen dann.
-- Der Riss selbst besteht aus gemalten Bildern (UI/szene_riss_bauen.py) statt aus Keilen: innen (violetter Sturm, HINTER dem Tier), rand (leuchtende Bruchkante), riss (erste Spruenge), splitter (Ausbruch).
local M = {Handover=4.4, Duration=5.6, Exit="leap",
 Cues={{.62,"freeze"},{1.6,"crack1"},{2,"crack2"},{2.4,"crack3"},{2.8,"presence"},{3.7,"inhale"},{4.25,"break"}}}
M.BILD={innen="rbxassetid://114065038164244",rand="rbxassetid://99786479056505",riss="rbxassetid://121100424299513",splitter="rbxassetid://129720399931778"}
local V,C,A = Vector3.new,CFrame.new,CFrame.Angles
local sin,cos,max = math.sin,math.cos,math.max
local function ease(t,a,b)
 local x=math.clamp((t-a)/(b-a),0,1)
 return x*x*(3-2*x)
end
local function pulse(t,a,d)
 return t<a and 0 or 1-ease(t,a,a+d)
end
function M.new(ctx)
 local speed=ctx.short and 2 or 1
 local self={Handover=M.Handover/speed,Duration=M.Duration/speed,Exit=M.Exit,Cues={}}
 for i,v in ipairs(M.Cues) do self.Cues[i]={v[1]/speed,v[2]} end
 local h,w,l=ctx.petHeight,ctx.petWidth,ctx.petLength
 local stage,q=ctx.stage,math.clamp(ctx.quality,.3,1)
 local s=max(h,w*.84,l*.65)
 local rx,ry=max(.76*w,.56*s),.81*s
 local origin=stage*C(0,ry+.1*s,-.55*l)
 local primary,accent=ctx.color,ctx.color2
 local white=Color3.new(1,1,1)
 local void=Color3.fromRGB(14,6,36)
 local neon=Enum.Material.Neon
 local root=Instance.new("Folder")
 root.Name="DimensionBreak"
 root.Parent=ctx.parent
 local rng=Random.new(327)
 local function part(name,color,kind)
  local p=Instance.new(kind or "Part")
  p.Name=name
  p.Anchored=true
  p.CanCollide=false
  p.CanTouch=false
  p.CanQuery=false
  p.CastShadow=false
  p.Material=neon
  p.Color=color
  p.Transparency=1
  p.Parent=root
  return p
 end
 local function ball(name,color)
  local p=part(name,color)
  p.Shape=Enum.PartType.Ball
  return p
 end
 -- Bild als stehende Flaeche: Beam zwischen zwei Attachments, Vorderseite zur Kamera
 local function traeger() local p=part("Riss",void) p.Size=V(.05,.05,.05) p.CFrame=origin return p end
 local vorn,hinten=traeger(),traeger() -- eigener Traeger fuer den Sturm, sonst zeichnet Roblox ihn ueber den Rand
 local function bild(name,color,glow,bright,halter)
  local a,b=Instance.new("Attachment"),Instance.new("Attachment")
  local e=Instance.new("Beam")
  e.Texture=M.BILD[name]
  e.TextureMode=Enum.TextureMode.Stretch
  e.TextureLength,e.TextureSpeed=1,0
  e.FaceCamera,e.Segments,e.LightInfluence=false,1,0
  e.LightEmission,e.Brightness=glow,bright
  e.Color=ColorSequence.new(color)
  e.Transparency=NumberSequence.new(1)
  e.Enabled=false
  e.Attachment0,e.Attachment1=a,b
  a.Parent,b.Parent,e.Parent=halter,halter,halter
  return {a=a,b=b,e=e,s=0,halter=halter}
 end
 local function zeig(o,cf,breit,hoch,alpha)
  alpha=math.clamp(alpha,0,1)
  local an=alpha>.01 and breit>.02
  if o.e.Enabled~=an then o.e.Enabled=an end
  if not an then return end
  local r=o.halter.CFrame:ToObjectSpace(cf)
  o.a.CFrame,o.b.CFrame=r*C(-breit/2,0,0),r*C(breit/2,0,0)
  o.e.Width0,o.e.Width1=hoch,hoch
  if math.abs(o.s-alpha)>.01 then o.s=alpha o.e.Transparency=NumberSequence.new(1-alpha) end
 end
 local VIOLETT=Color3.fromRGB(176,84,255)

 local innen=bild("innen",white,0,1.25,hinten)
 local rand,schein=bild("rand",VIOLETT,1,3,vorn),bild("rand",VIOLETT:Lerp(accent,.5),1,1.6,vorn)
 local risse={bild("riss",VIOLETT,1,3,vorn),bild("riss",VIOLETT:Lerp(accent,.35),1,2.4,vorn)}
 local scherben={bild("splitter",VIOLETT,1,2.4,vorn),bild("splitter",VIOLETT:Lerp(white,.35),1,2,vorn),bild("splitter",VIOLETT:Lerp(accent,.4),1,1.8,vorn)}
 local bubble=ball("Film",accent)
 bubble.Material=Enum.Material.Glass
 bubble.Reflectance=.42
 local glint=ball("Reflection",white)
 local chips,eyes,events,lights={},{},{},{}
 for i=1,math.floor(8*q)+3 do
  local tint=i%2==0 and primary or accent
  local p=part("Cut glass",tint:Lerp(void,.56),"WedgePart")
  p.Material=Enum.Material.Glass
  p.Reflectance=.22
  local d=s*rng:NextNumber(.034,.12)
  p.Size=V(.35*d,d,1.85*d)
  local edge=part("Bevel",tint:Lerp(white,.48))
  edge.Size=V(.36*d,.075*d,2.1*d)
  chips[i]={p,edge,d,rng:NextNumber(-.53,.65),rng:NextNumber(4,10),i%2==0 and 1 or -1}
 end
 local model=ctx.silhouette
 local oldPivot,oldParent,offset
 local eyeCenter=0
 local eyeY,eyeX,eyeZ=.74*h,.155*w,.51*l
 if model then
  oldPivot,oldParent=model:GetPivot(),model.Parent
  local box,size=model:GetBoundingBox()
  offset=box:ToObjectSpace(oldPivot)
  local head=model:FindFirstChild("Head",true)
  if head and head:IsA("BasePart") then
   local pos=box:PointToObjectSpace(head.Position)
   eyeCenter=pos.X
   eyeY=h*.5+pos.Y
   eyeX=.21*head.Size.X
   eyeZ=head.Size.Z*.5-pos.Z
  end
  model.Parent=nil
 end
 for i=1,(ctx.eigen and 0 or 2) do eyes[i]={ball("Eye glow",ctx.eyeColor),part("Iris",ctx.eyeColor)} end
 local hosts={}
 local function burst(at,tex,count,life,depth,velocity,color,scale)
  local host=hosts[depth] or part("Mist source",void)
  hosts[depth]=host
  host.Size=V(rx*1.35,ry*1.2,.03*s)
  host.CFrame=origin*C(0,0,depth*s)
  local e=Instance.new("ParticleEmitter")
  e.Enabled=false
  e.Texture="rbxasset://textures/particles/"..tex..".dds"
  e.Color=ColorSequence.new(color,color:Lerp(void,.55))
  e.Size=NumberSequence.new(scale*s,.025*s)
  e.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.35),NumberSequenceKeypoint.new(.65,.62),NumberSequenceKeypoint.new(1,1)})
  e.LightEmission=tex=="smoke_main" and .28 or .95
  e.Lifetime=NumberRange.new(life*.72,life)
  e.Speed=NumberRange.new(velocity*s*.4,velocity*s)
  e.SpreadAngle=Vector2.new(180,180)
  e.Rotation=NumberRange.new(-180,180)
  e.RotSpeed=NumberRange.new(-65,65)
  e.TimeScale=1
  e.LockedToPart=tex=="smoke_main" and depth<.04
  e.Parent=host
  table.insert(events,{at,e,math.floor(count*q),host})
 end
 for _,at in ipairs({.82,1.6,2,2.4,4.25}) do
  burst(at,"fire_sparks_main",at>4 and 58 or 19,.54,.12,.87,accent,.052)
  burst(at,"smoke_main",9,.78,.04,.22,primary,.34)
 end
 for i=0,3 do burst(2.54+i*.34,"smoke_main",13,1.35,-.25+i*.12,.085,primary,.55) end
 for i=1,(q>.5 and 2 or 1) do
  local light=Instance.new("PointLight")
  light.Shadows=false
  light.Color=i==1 and primary or accent
  light.Range=math.min(60,s*1.65)
  light.Parent=hosts[i==1 and .12 or .04]
  lights[i]=light
 end
 local dust={}
 for i=1,math.floor(11*q) do
  local p=ball("Infall",i%2==0 and primary or accent)
  p.Size=V(.019,.019,.019)*s
  dust[i]=p
 end
 local result={exit=stage}
 local dead=false
 local function release()
  if model then
   model:PivotTo(oldPivot)
   model.Parent=oldParent
   model=nil
  end
 end
 function self:destroy()
  if dead then return end
  dead=true
  release()
  root:Destroy()
 end
 local aspect=max(.18,ctx.aspect)
 local dist=max(ry*1.18,rx*1.25/aspect, .67*l/aspect)/math.tan(math.rad(26))+.65*l
 local start=stage:PointToObjectSpace(ctx.bubbleCenter)
 local travel=ctx.calm and .35 or 1
 function self:step(time,dt,kamera) -- kamera: Ort der Kamera (die echte kann kurz woanders stehen)
  if dead then return result end
  local t=time*speed
  local open=ease(t,1.6,1.73)*.19+ease(t,2,2.14)*.26+ease(t,2.4,2.8)*.55
  local close=ease(t,4.42,5.57)
  local hit=pulse(t,4.25,.32)
  local jolt=pulse(t,1.6,.19)+pulse(t,2,.21)+pulse(t,2.4,.24)
  local pull=ease(t,3.7,4.14)
  local bulge=ease(t,4.1,4.25)*(1-ease(t,4.25,4.45))
  local fade=1-ease(t,5.2,5.59)
  local k=.012+open*(1-close)+.14*ease(t,4.18,4.25)*hit
  local mid=origin*C(0,0,bulge*s*.27)
  local zoom=ease(t,.52,2.77)
  local target=start:Lerp(V(0,ry,0),zoom)
  local distance=max(dist,ctx.bubbleSize*2.35/math.min(1,aspect))
  distance=distance+(dist-distance)*zoom+dist*travel*(.13*(1-zoom)+.06*ease(t,4.14,4.25)*(1-ease(t,4.25,4.4)))
  local cam=V(target.X+sin(zoom*math.pi)*s*.23*travel,max(.12*s,target.Y+.09*s-.16*s*zoom),target.Z+distance)
  result.camera=stage*CFrame.lookAt(cam,target)
  result.fov=55-3*zoom*travel
  result.shake=ctx.calm and 0 or s*(.012*jolt+.042*hit)*(1-ease(t,4.25,4.4))
  result.dark=.6*ease(t,.87,2.8)*(1-ease(t,4.26,5.42))
  result.flash=(ctx.calm and .14 or .82)*pulse(t,4.25,.18)
  local suck=ease(t,.82,1.58)
  result.bubble=1-ease(t,.55,.63)
  local b=ctx.bubbleSize*(1-.996*suck)
  bubble.Size=V(b,b,b*(1+suck))
  bubble.CFrame=C(ctx.bubbleCenter:Lerp(origin.Position,suck))
  bubble.Transparency=ctx.eigen and 1 or 1-(1-result.bubble)*(1-suck)*.48
  result.suck,result.mouth=suck,origin.Position
  glint.CFrame=bubble.CFrame*C(-.21*b,.29*b,.35*b)
  glint.Size=V(.18*b,.078*b,.055*b)
  glint.Transparency=ctx.eigen and 1 or math.min(1,result.bubble+suck)
  for _,ev in ipairs(events) do
   if not ev[5] and t>=ev[1] then
    ev[5]=true
    ev[2]:Emit(ev[3])
   end
   if t>=ev[1]+ev[2].Lifetime.Max and not ev[6] then ev[2]:Clear() ev[6]=true end
  end
  for depth,host in pairs(hosts) do
   if depth<.04 then
    host.CFrame=origin*A(0,0,(t-2.5)*(.5+depth))*C(.23*s,0,depth*s)
   end
  end
  for _,light in ipairs(lights) do light.Brightness=(open*1.3+jolt+pull+hit*5)*fade end
  -- Der Sturm liegt hinter dem Tier, wird aber von der Kamera aus genau hinter den Rand gelegt (gleiches Bild, nur weiter weg)
  local auge=kamera or workspace.CurrentCamera.CFrame.Position
  local weit=mid.Position-auge
  local tief=.8*s+.75*l
  local f=1+tief/max(1,weit.Magnitude)
  local bx,by=rx*3.3*k,ry*3.1*k -- die Oeffnung fuellt gut die Haelfte des Bilds
  local puls=1+.012*sin(t*23)*(1-close)+.03*jolt
  local da=ease(t,1.6,1.75)*fade*(1-close)
  hinten.CFrame=mid.Rotation+auge+weit*f
  zeig(innen,hinten.CFrame,bx*f,by*f,da)
  zeig(rand,mid*C(0,0,.01*s),bx*puls,by*puls,da)
  zeig(schein,mid*C(0,0,-.02*s)*A(0,0,2.1),bx*1.3*puls,by*1.3*puls,da*(.12+.35*pull+.3*jolt))
  -- Vorher: Spruenge in der Luft, die mit jedem Knacken weiter aufspringen
  local wuchs=.2*ease(t,.8,.95)+.3*ease(t,1.6,1.72)+.35*ease(t,2,2.12)+.4*ease(t,2.4,2.52)
  local riss=(1-ease(t,2.55,3.1))*ease(t,.78,.86)
  for i,o in ipairs(risse) do
   local g=s*2.6*wuchs*(i==1 and 1 or .72)
   zeig(o,mid*C(0,0,(.03+.02*i)*s)*A(0,0,i*2.3),g,g,riss*(i==1 and 1 or .7*ease(t,1.6,1.7)))
  end
  -- Ausbruch: drei Kraenze aus Glas fliegen auf die Kamera zu
  for i,o in ipairs(scherben) do
   local x=math.clamp((t-4.22-.05*i)/(.75+.12*i),0,1)
   local raus=1-(1-x)^2.4
   local g=s*(1.1+(2.6+.7*i)*raus)
   zeig(o,origin*C(0,0,(.1+.35*i*raus)*s)*A(0,0,i*1.9+raus*.25*(i%2==0 and -1 or 1)),g,g,x>0 and x<1 and (1-x)^1.3*ease(x,0,.06) or 0)
  end
  local approach=ease(t,2.8,3.69)
  local pose=origin*C(.028*s*sin(approach*6.28),h*.5-ry-.1*s+.07*h*math.abs(sin(approach*6.28)),.53*l-.69*s*(1-approach)+bulge*.22*s)
  if t>=4.4 then release()
  elseif model and t>=2.8 then
   model:PivotTo(pose*offset)
   model.Parent=ctx.parent
  end
  local lit=ease(t,3.08,3.45)*(1-ease(t,4.25,4.4))
  result.pose,result.approach,result.lit,result.open=pose,approach,lit,t>=2.8
  for i,pair in ipairs(eyes) do
   local side=i*2-3
   for j,p in ipairs(pair) do
    local m=j==1 and 1.65 or 1
    p.Size=V(eyeX*1.22*m,h*.062*m*(1-.62*pull),s*.026*m)
    p.CFrame=pose*C(eyeCenter+side*eyeX,eyeY-h*.5,eyeZ+.019*s)*A(0,0,side*(.13+.11*pull))
    p.Transparency=1-lit*(j==1 and .31 or 1)
   end
  end
  for i,c in ipairs(chips) do
   local p,e,d,y,spin,side=table.unpack(c)
   local age=max(0,t-1.6-(i%3)*.4)
   local fly=math.clamp((t-4.25)*(.96+.04*(i%5)),0,1.4)
   local drift=age*1.3+i
   local far=i%3==0
   local radius=(far and .55 or .96)+.13*sin(drift)+.24*pulse(age,.001,.34)
   local x=side*(rx*radius*(1-.16*pull)+fly*max(rx*1.45,dist*.53*aspect))
   local z=(far and -.29 or .13)*s+.08*s*cos(drift)+fly*(dist+l)*1.32
   local cf=origin*C(x,s*(y+.08*cos(drift)+fly*(.5+y)-.72*fly*fly),z)*A(age*spin*.41+fly*5,i+age+fly*spin,drift)
   local alpha=ease(age,0,.08)*(1-ease(fly,.84,1.17))*fade
   p.CFrame=cf
   e.CFrame=cf*C(.18*d,0,0)*A(-.496,0,0)
   p.Transparency=1-.84*alpha
   e.Transparency=1-alpha
  end
  for i,p in ipairs(dust) do
   local u=ease(t,3.54+.026*i,4.14+.008*i)
   local angle=i*2.4+u*.86
   p.CFrame=origin*C(rx*cos(angle)*1.32*(1-u),ry*sin(angle)*(1-u),s*(.47-.7*u))
   p.Transparency=1-math.sin(math.pi*u)
  end
  if t>=M.Duration then self:destroy() end
  return result
 end
 return self
end
return M
