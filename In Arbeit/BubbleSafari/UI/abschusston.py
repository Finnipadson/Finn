# Abschusstoene fuer FlugTon.lua (T.ABSCHUSS). Aufruf: python abschusston.py -> flug/abschuss.wav/.ogg
# 14 Plaetze zu je 4 s, Reihenfolge wie GROSS in FlugTon.lua, danach 9 s Fahrtwind (0.5 s Rand + 8 s nahtlose Schleife + 0.5 s Rand).
# Spannung: 0 bis 0.40 s steigt sie an, bis 0.47 s bricht sie ab, dann Stille; der Abschuss liegt bei 0.55 s (FlugDaten.LADE). Abschuss: Schlag sofort bei 0, der Nachhall reicht in das Fluggeraeusch hinein.
import sys; sys.argv=sys.argv[:1]+["-"]
import numpy as np, wave, pathlib, subprocess
quelle=pathlib.Path(__file__).with_name("spezialton.py").read_text(encoding="utf-8")
exec(quelle[:quelle.index("def sichern")])
D=4; raus=[]
def slot(fn,pegel,hall=0,la=.4):
    s=Spur(D,70+len(raus)); x=[np.asarray(fn(s,c),float) for c in (0,1)]
    if hall: x=[v+hall*s.hall(v,la,120,7000) for v in x]
    x=np.array(x); x=np.tanh(x/np.abs(x).max()*1.5); raus.append(x/np.abs(x).max()*pegel*np.clip((D-.12-s.t)/.5,0,1))
def zu(s): return s.st(0,.4)**1.8*(1-s.we(.4,.47))           # Anstieg und Abbruch
def sog(s,f0,f1): return s.ton(f0*(f1/f0)**(s.st(0,.42)**1.5))
def auf(s,ab): return np.exp(-s.t*ab)*(1-np.exp(-s.t*1200))
def stoss(s,f,ab,tief=3): return s.bumm(0,f,1,ab,tief)
def whoosh(s,ab,lo=250,hi=3800): return s.rau(lo,hi)*np.exp(-s.t*ab)*(1-np.exp(-s.t*90))
# normal: Luft und Glasschimmer, weicher Plopp
slot(lambda s,c:(s.rau(500,3500)*.7+.25*sog(s,330,660)+.12*sog(s,660,1320))*zu(s),.5)
slot(lambda s,c:s.plopp(0,300,.8,.11)+.75*stoss(s,62,8,1.6)+.4*whoosh(s,4.5)+sum(s.glas(.05+.05*i,f,.07,3) for i,f in enumerate((784,1046.5,1318.5,1568)))+sum(s.plopp(z,f,.13,.04) for z,f in ((.12,620),(.2,820),(.31,700),(.45,980))),.72,.35,.35)
# overcharge: Brummen und Knistern steigen, dann Donnerschlag
slot(lambda s,c:(np.tanh(2*sog(s,70,420)+sog(s,141,850))*.5+s.knistern(40+300*s.st(0,.4))*.6+.12*sog(s,900,4200))*zu(s),.62)
slot(lambda s,c:stoss(s,44,3.6,3.4)*1.1+s.rau(700,9000)*auf(s,20)+s.rau(60,900)*auf(s,3.2)*.9+sum(s.zapp(z,v,.07,3000) for z,v in ((0,.7),(.05,.5),(.11+.02*c,.4),(.2,.3)))+s.rau(50,350)*np.exp(-((s.t-.4)/.17)**2)*.55+.25*s.knistern(260*np.exp(-s.t*2.5)),.92,.4,.55)
# tornado: kreisender Wind zieht hoch, dann Wirbelstoss
slot(lambda s,c:(s.rau(250,2600)*(.6+.4*np.sin(P2*np.cumsum(6+20*s.st(0,.42))/S+c*np.pi))+.2*sog(s,240,900)+sum(s.plopp(z,f,.25,.04) for z,f in zip(np.linspace(.05,.38,9),np.geomspace(400,1500,9))))*zu(s)**.8,.6)
slot(lambda s,c:stoss(s,50,5,2.6)+whoosh(s,2.6)*(.65+.35*np.sin(P2*np.cumsum(11*np.exp(-s.t*1.1)+2)/S+c*np.pi))*1.1+s.plopp(0,240,.5,.12)+sum(s.plopp(z,f,.12,.035) for z,f in zip(s.R.uniform(.05,1,16) if c==0 else s.R.uniform(.05,1,16),s.R.uniform(500,1500,16))),.85,.35,.45)
# cosmic: alles wird eingesogen (rueckwaerts), dann Warp mit tiefem Raum
slot(lambda s,c:(s.flaeche((110,164.8,220,277.2),c*2)*1.2+.5*s.rau(300,6000)*s.st(0,.42)**2+.2*sog(s,1600,220)+.15*sog(s,440,1760))*zu(s),.6)
slot(lambda s,c:stoss(s,36,2.2,4)*1.1+whoosh(s,3.2,200,5000)*.7+s.ton(90+900*np.exp(-s.t*7))*auf(s,3.5)*.35+s.flaeche((110,164.8,220,329.6,440),c*2)*auf(s,1.5)*.7+sum(s.glas(.04+.06*i,f,.08,2) for i,f in enumerate((880,1318.5,1760,2637))),.88,.55,.7)
# divine: Chor schwillt an, himmlische Stille, majestaetischer Schlag mit Chorhoehepunkt
def chor(s,fs,c): 
    x=sum(np.sin(m*(P2*f*(1+d)*s.t+.45*np.sin(P2*5.2*s.t+i))+i+c+m)/m for i,f in enumerate(fs) for d in (-.004,.003) for m in range(1,7))/(len(fs)*3)
    return s.filt(x,350,1100)+.4*s.filt(x,2200,3300)
slot(lambda s,c:(chor(s,(261.6,329.6,392,523.3),c)*1.3+.35*s.rau(2500,9000)*s.st(0,.42)**2+.2*s.flaeche((130.8,196,261.6),c))*zu(s)**.7,.6)
slot(lambda s,c:stoss(s,41,2.6,2.6)*1.05+whoosh(s,5,120,1600)*1+chor(s,(261.6,329.6,392,523.3,659.3,784),c)*np.exp(-s.t*1.15)*(1-np.exp(-s.t*22))*1.25+sum(s.glas(.02+.05*i,f,.16,1.4) for i,f in enumerate((523.3,784,1046.5,1568,2093))),.95,.5,.75)
# Impulse im Flug
slot(lambda s,c:s.knistern(200*s.st(0,.03)*np.exp(-s.t*5))*.4+stoss(s,58,7,3.2)+s.rau(900,9000)*auf(s,26)*.8+s.rau(80,1200)*auf(s,5)*.6+s.zapp(0,.5,.08,2600),.85,.3,.35)   # ueberschall
slot(lambda s,c:stoss(s,34,3,3.4)*1.1+s.flaeche((82.4,164.8,247),c*2)*auf(s,2)*.6+s.ton(120+700*np.exp(-s.t*9))*auf(s,5)*.3+whoosh(s,5,300,4000)*.4,.82,.5,.6)                      # warp
slot(lambda s,c:stoss(s,46,3.4,2)*.8+whoosh(s,6,120,1500)*.8+chor(s,(392,523.3,659.3,784),c)*np.exp(-s.t*1.6)*(1-np.exp(-s.t*14))+sum(s.glas(.02+.05*i,f,.12,1.6) for i,f in enumerate((784,1046.5,1568,2093))),.82,.45,.6) # burst
slot(lambda s,c:whoosh(s,3.4)*(.6+.4*np.sin(P2*np.cumsum(9*np.exp(-s.t)+2)/S+c*np.pi))+stoss(s,60,8,2)*.6,.75,.3,.35)                                                            # wirbel
# Fahrtwind
s=Spur(8,91); w=[]
for c in (0,1):
    x=s.rau(180,1500)*(1+.25*np.sin(P2*3/8*s.t+c*1.7))+.45*s.rau(1500,6500)*(1+.4*np.sin(P2*5/8*s.t+c+1))+.4*s.rau(40,160)
    w.append(np.tanh(x/np.sqrt((x**2).mean())*.17))
w=np.array(w); h=S//2; print("Naht",round(float(np.abs(w[:,0]-w[:,-1]).max()),4))
raus.append(np.concatenate([w[:,-h:],w,w[:,:h]],1))
x=np.concatenate(raus,1)
with wave.open("flug/abschuss.wav","wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((np.clip(x,-1,1).T*32767).astype("<i2").tobytes())
r=lambda a,b: float(np.sqrt((x[0][int(a*S):int(b*S)]**2).mean()))
for i in range(14): print(i,"0-.4:%.2f .3-.4:%.2f .48-.55:%.3f 1-2:%.2f"%(r(4*i,4*i+.4),r(4*i+.3,4*i+.4),r(4*i+.48,4*i+.55),r(4*i+1,4*i+2)))
subprocess.run("ffmpeg -v error -y -i flug/abschuss.wav -c:a libvorbis -q:a 5 flug/abschuss.ogg",shell=True,check=True)
