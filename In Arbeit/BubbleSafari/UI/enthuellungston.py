# Toene der Tierenthuellung fuer PetRevealSound.lua. Aufruf: python enthuellungston.py -> enthuellung/enthuellung.wav/.ogg
# 30 Plaetze zu je 5 s, Reihenfolge = PLATZ in PetRevealSound.lua, danach 9 s geheimnisvolle Umgebung (0.5 s Rand + 8 s nahtlose Schleife + 0.5 s Rand).
# spann3/4/5: Anstieg, bricht nach 1.2 / 1.8 / 2.6 s ab (danach kommt die Stille vor dem Platzen).
import sys; sys.argv=sys.argv[:1]+["-"]
import numpy as np, wave, pathlib, subprocess
quelle=pathlib.Path(__file__).with_name("spezialton.py").read_text(encoding="utf-8")
exec(quelle[:quelle.index("def sichern")])
D=5; raus=[]; namen=[]
def slot(name,fn,pegel,hall=0,la=.4):
    s=Spur(D,200+len(raus)); x=[np.asarray(fn(s,c),float) for c in (0,1)]
    if hall: x=[v+hall*s.hall(v,la,150,7000) for v in x]
    x=np.array(x); x=np.tanh(x/np.abs(x).max()*1.3); raus.append(x/np.abs(x).max()*pegel*np.clip((D-.15-s.t)/.6,0,1)); namen.append(name)
def hu(s,a,ab,an=600): t=s.ab(a); return (s.t>=a)*np.exp(-t*ab)*(1-np.exp(-t*an))
def noten(s,fs,dt,v,ab=2.2,ab0=0): return sum(s.glas(ab0+dt*i,f,v,ab) for i,f in enumerate(fs))
def zupf(s,t0,f,v,ab=5): a=s.ab(t0); return (s.t>=t0)*v*sum(np.sin(P2*f*m*a)*np.exp(-a*ab*m**.7)/m**1.2 for m in range(1,6))*(1-np.exp(-a*900))
def chor(s,fs,c): 
    x=sum(np.sin(m*(P2*f*(1+d)*s.t+.45*np.sin(P2*5.2*s.t+i))+i+c+m)/m for i,f in enumerate(fs) for d in (-.004,.003) for m in range(1,7))/(len(fs)*3)
    return s.filt(x,350,1100)+.4*s.filt(x,2200,3300)
def stimme(s,f,form,rauh=0,n=14): # Tierstimme: Obertoene durch zwei Formanten
    ph=P2*np.cumsum(f*np.ones(s.N))/S; x=sum(np.sin(m*ph+rauh*2.5*np.sin(ph*.5))/m**.7 for m in range(1,n))
    return sum(v*s.filt(x,lo,hi) for lo,hi,v in form)
def kurve(s,p): return np.interp(s.t,[a for a,_ in p],[b for _,b in p])
gummi=lambda s,f0,f1,a,b: s.ton(f0*(f1/f0)**s.we(a,b)) # glatt, KEIN Flattern: tiefe Toene mit 15-70 Hz Flattern klingen wie ein Furz
slot("beule",lambda s,c:s.plopp(0,300,.6,.1)+s.plopp(.07,470,.35,.07)+.25*s.bumm(0,95,.8,18,.8)+.3*s.rau(700,3500)*hu(s,0,20)+noten(s,(1174.7,),.1,.05,6,.05),.5,.25,.3)
slot("dehnen",lambda s,c:(.3*gummi(s,330,880,0,.75)+.16*gummi(s,495,1320,0,.75)+.5*s.rau(900,5200)*s.st(0,.7))*s.st(0,.65)**1.4*(1-s.we(.7,.8))+sum(s.glas(z,f,.05,6) for z,f in ((.3,1318.5),(.45,1568),(.58,2093))),.36,.3,.4)
slot("herz",lambda s,c:s.herz(0,.9)+s.herz(.21,.6),.8,.15,.4)
slot("pop",lambda s,c:s.plopp(0,330,1,.09)+s.plopp(.012,520,.5,.05)+.5*s.rau(1200,8000)*hu(s,0,38)+sum(s.plopp(z,f,.2,.035) for z,f in zip(s.R.uniform(.05,.6,14),s.R.uniform(600,1700,14)))+s.bumm(0,90,.4,14,1),.7,.3,.35)
slot("popgross",lambda s,c:s.plopp(0,250,.9,.12)+s.bumm(0,42,1.1,3.2,3)+.6*s.rau(700,8000)*hu(s,0,14)+.4*s.rau(150,900)*hu(s,0,4)+sum(s.plopp(z,f,.18,.035) for z,f in zip(s.R.uniform(.05,.9,20),s.R.uniform(500,1700,20)))+noten(s,(1046.5,1568,2093,3136),.03,.1,2),.9,.45,.6)
slot("lande_klein",lambda s,c:s.bumm(0,105,.8,20,1)+.3*s.rau(300,2500)*hu(s,0,28)+.3*s.bumm(.05,120,.5,26,.8),.5,.12,.2)
slot("lande_gross",lambda s,c:s.bumm(0,38,1.2,4,2.6)+.7*s.rau(60,500)*hu(s,0,5)+.35*s.rau(600,4000)*hu(s,0,9)+sum(.25*s.bumm(z,130,.6,30,.8) for z in s.R.uniform(.15,.8,9)),.95,.35,.5)
slot("schritt",lambda s,c:s.bumm(0,46,1,8,1.8)+.35*s.rau(80,700)*hu(s,0,10)+.12*s.rau(900,3500)*hu(s,.02,14),.75,.2,.35)
slot("wusch",lambda s,c:s.rau(350,3200)*np.exp(-((s.t-.22)/.11)**2)*(.7+.3*np.sin(P2*3*s.t+c)),.4,.15,.3)
slot("portal",lambda s,c:(s.rau(250,1800)*(.75+.25*np.sin(P2*np.cumsum(2+4*s.st(0,1))/S+c*2))+.45*s.ton(65+35*s.st(0,1.2))+.35*s.flaeche((110,164.8,233,311),c*2)+.25*s.ton(200+700*s.st(0,1.1)**2))*s.we(0,.9)*(1-s.we(2.2,3.6)),.65,.4,.6)
slot("glas",lambda s,c:sum(s.glas(z,f,v,7) for z,f,v in zip(np.sort(s.R.uniform(0,.35,26)),s.R.uniform(1500,5200,26),s.R.uniform(.05,.25,26)))+.7*s.rau(2500,11000)*hu(s,0,20)+s.bumm(0,60,.7,7,2),.7,.4,.5)
def anstieg(s,e,c,fs,hell): 
    k=s.st(0,e)**1.7*(1-s.we(e-.03,e+.03)); return (s.flaeche(fs,c*2)*1.1*(1+.35*np.sin(P2*np.cumsum(5+16*s.st(0,e))/S))+.35*s.rau(500,6000)*s.st(0,e)**2+sum(.16*s.ton(f*2**(s.st(0,e)*1.5)) for f in hell))*k
slot("spann3",lambda s,c:anstieg(s,1.2,c,(196,293.7,392),(392,587)),.5,.2,.3)
slot("spann4",lambda s,c:anstieg(s,1.8,c,(146.8,220,311.1,440),(311,622))+.3*s.ton(65+45*s.st(0,1.8))*s.st(.3,1.7)**2*(1-s.we(1.77,1.83)),.56,.25,.4)
slot("spann5",lambda s,c:(chor(s,(196,261.6,392,523.3),c)*1.6*s.st(.3,2.6)**1.4+.35*s.rau(2500,9000)*s.st(1,2.6)**2.4+sum(s.glas(z,f,.05,5) for z,f in zip(np.linspace(.3,2.5,26)**1,np.tile((1046.5,1318.5,1568,2093),7)[:26])))*(1-s.we(2.57,2.63)),.6,.25,.4)
slot("puls",lambda s,c:s.bumm(0,74,.8,7,1.5)+noten(s,(587.3,880),.02,.2,4)+.25*s.rau(500,4000)*hu(s,0,9,40),.55,.3,.4)
# Belohnung: je seltener, desto reicher
slot("lohn1",lambda s,c:zupf(s,0,523.3,.5)+zupf(s,.11,659.3,.5)+zupf(s,.22,784,.6)+noten(s,(1046.5,),.1,.12,3,.22),.5,.25,.35)
slot("lohn2",lambda s,c:sum(zupf(s,.09*i,f,.5) for i,f in enumerate((523.3,659.3,784,1046.5)))+noten(s,(1568,2093,2637),.07,.09,3,.27),.55,.3,.4)
slot("lohn3",lambda s,c:sum(zupf(s,.085*i,f,.45,4) for i,f in enumerate((440,554.4,659.3,880,1108.7)))+.5*s.flaeche((220,329.6,440,554.4),c*2)*s.fen(.2,.5,1.4,3)+noten(s,(1760,2217,2637,3520),.09,.09,2.4,.35),.62,.4,.5)
slot("lohn4",lambda s,c:sum(zupf(s,.08*i,f,.42,3.4) for i,f in enumerate((392,466.2,587.3,784,932.3,1174.7)))+.8*s.flaeche((98,196,293.7,392,466.2,587.3),c*2)*s.fen(.1,.45,2,3.8)+s.bumm(.4,49,.6,3,2)+noten(s,(1568,1864.7,2349.3,3136),.1,.1,2,.45),.72,.5,.6)
slot("lohn5",lambda s,c:chor(s,(261.6,329.6,392,523.3,659.3,784),c)*1.7*s.fen(.05,.4,2.4,4.3)+sum(zupf(s,.14*i,f,.5,2.6) for i,f in enumerate((523.3,659.3,784,1046.5,1318.5,1568)))+s.bumm(0,65.4,.6,2.4,1.5)+noten(s,(2093,2637,3136,4186),.12,.1,1.6,.7),.84,.55,.7)
slot("lohn6",lambda s,c:chor(s,(220,277.2,329.6,440,554.4,659.3,880),c)*1.7*s.fen(.05,.6,2.8,4.5)+.6*s.flaeche((55,110,164.8,220,277.2),c*2)*s.fen(0,.3,2.6,4.4)+sum(zupf(s,z,f,.5,2.4) for z,f in ((0,440),(.12,554.4),(.24,659.3),(.36,880),(.72,1108.7),(.84,1318.5),(.96,1760)))+s.bumm(0,55,.8,2,1.6)+s.bumm(.72,55,.6,2,1.6)+noten(s,(2217,2637,3520,4435),.1,.1,1.4,1),.9,.6,.8)
# Tierlaute (eigene, erfundene Rufe)
slot("fiep",lambda s,c:stimme(s,kurve(s,((0,900),(.06,1500),(.13,1250),(.2,1100),(.26,1750),(.36,1350))),((900,3200,1),(3000,6000,.4)),0,6)*(s.fen(0,.02,.1,.15)+s.fen(.2,.23,.32,.4)),.45,.15,.25)
def floete(s,p,hauch=.05): f=kurve(s,p)*(1+.006*np.sin(P2*5.5*s.t)*s.st(.1,.3)); return s.ton(f)+.22*s.ton(2*f)+.07*s.ton(3*f)+hauch*s.rau(1200,5000)
slot("ruf",lambda s,c:floete(s,((0,440),(.09,587),(.2,560),(.24,587),(.34,784),(.6,740)))*(s.fen(0,.03,.14,.22)+s.fen(.23,.28,.42,.68))+noten(s,(1568,2349),.09,.05,4,.3),.46,.3,.4)
slot("vogel",lambda s,c:stimme(s,kurve(s,((0,620),(.05,980),(.16,700),(.22,640),(.3,1080),(.5,820)))*(1+.03*np.sin(P2*28*s.t)),((700,2100,1),(2400,4600,.55)),.05,8)*(s.fen(0,.02,.12,.18)+1.1*s.fen(.22,.25,.42,.55)),.48,.25,.35)
# Bruellen = Hornstoss + Windstoss + dumpfer Schlag, alles glatt (vorher Schnarrton 60-118 Hz: klang wie ein Furz)
def horn(s,p): f=kurve(s,p)*(1+.007*np.sin(P2*4.6*s.t)*s.st(.35,.7)); return sum(s.ton(m*f)*g*(s.st(0,.12+.05*m)) for m,g in ((1,1),(2,.55),(3,.3),(4,.14),(5,.06)))
slot("bruell",lambda s,c:(.55*horn(s,((0,165),(.16,220),(.8,220),(1.3,196)))+.4*horn(s,((0,247),(.16,329.6),(.8,329.6),(1.3,293.7)))+.55*s.rau(500,3600)*s.fen(0,.18,.35,1.1))*s.fen(0,.09,.75,1.45)+s.bumm(0,58,.55,5,1.4)+noten(s,(880,1318.5,1760),.07,.05,2.6,.18),.72,.45,.6)
slot("zauber",lambda s,c:(stimme(s,kurve(s,((0,330),(.25,494),(.7,440),(1.3,587)))*(1+.015*np.sin(P2*6*s.t)),((400,1500,1),(1800,3500,.4)),0,7)+.4*np.sin(P2*np.cumsum(kurve(s,((0,660),(.25,988),(.7,880),(1.3,1175))))/S+c))*s.fen(0,.2,.8,1.5)+noten(s,(1318.5,1760,2349),.16,.06,3,.1),.48,.5,.7)
slot("tick",lambda s,c:zupf(s,0,1318.5,.5,26)+s.plopp(0,900,.2,.02),.3)
slot("stempel",lambda s,c:s.bumm(0,48,1.1,4.5,2.4)+.5*s.rau(100,900)*hu(s,0,9)+noten(s,(196,293.7,392),0,.2,2.4),.85,.35,.5)
slot("karte",lambda s,c:.35*s.rau(1500,7000)*np.exp(-((s.t-.1)/.07)**2)+noten(s,(1046.5,1568),.06,.16,4,.05)+s.plopp(.03,520,.25,.05),.42,.25,.3)
slot("augen",lambda s,c:(s.flaeche((92.5,130.8,185),c*2)+.4*s.ton(740+8*np.sin(P2*5*s.t))+.3*s.ton(1108+9*np.sin(P2*4*s.t+c)))*s.fen(0,.25,.8,2.2)+s.bumm(0,41,.7,3,1),.6,.5,.7)
assert len(namen)==30,len(namen)
s=Spur(8,77); w=[]; P=lambda f: round(f*8)/8
for c in (0,1):
    x=sum(np.sin(P2*P(f)*s.t+i+c*1.3)*(.6+.4*np.sin(P2*k/8*s.t+i*2+c)) for i,(f,k) in enumerate(((110,1),(164.75,2),(220,3),(246.9,1),(329.6,2))))/5+.5*s.rau(120,700)*(.7+.3*np.sin(P2*2/8*s.t+c))
    for z in (1.1,2.7,3.6,5.2,6.5): x=x+s.glas(z+.13*c,float(s.R.choice([1318.5,1760,1975.5])),.05,5)
    w.append(x/np.abs(x).max()*.3)
w=np.array(w); h=S//2; print("Naht",round(float(np.abs(w[:,0]-w[:,-1]).max()),4))
raus.append(np.concatenate([w[:,-h:],w,w[:,:h]],1))
x=np.concatenate(raus,1); x=np.where(np.isfinite(x),x,0)
with wave.open("enthuellung/enthuellung.wav","wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((np.clip(x,-1,1).T*32767).astype("<i2").tobytes())
r=lambda a,b: float(np.sqrt((x[0][int(a*S):int(b*S)]**2).mean()))
for i,n in enumerate(namen): print(i,n,*("%.2f"%r(D*i+a,D*i+b) for a,b in ((0,.1),(.1,.5),(.5,1.2),(1.2,2.6),(2.7,4.8))))
subprocess.run("ffmpeg -v error -y -i enthuellung/enthuellung.wav -c:a libvorbis -q:a 5 enthuellung/enthuellung.ogg",shell=True,check=True)
