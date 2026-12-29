# Sog und Knall fuer PERFEKT und MAX (PusteTon.lua, WUCHT). Aufruf im Ordner UI: python pustewucht.py -> puste/wucht.ogg. 4 Plaetze zu 4.5 s: sog_max, knall_max, sog_perfekt, knall_perfekt.
# Zeiten = ZEIT in PusteFigur.lua + Blitze in PusteWucht.lua (1.48 und 2.53 s bei MAX). Der Sog bricht bei "voll" ab: danach ist Stille bis zum Knall.
import sys; sys.argv=sys.argv[:1]+["-"]
import numpy as np, wave, pathlib, subprocess
q=pathlib.Path(__file__).with_name("spezialton.py").read_text(encoding="utf-8"); exec(q[:q.index("def sichern")])
D=4.5; raus=[]; E=np.exp
def slot(fn,pegel,hall,la):
    s=Spur(D,900+len(raus)); x=[np.asarray(fn(s,c),float) for c in (0,1)]; x=np.array([v+hall*s.hall(v,la,180,7000) for v in x]); raus.append(np.tanh(1.5*x/np.abs(x).max())/np.tanh(1.5)*pegel*np.clip((D-.12-s.t)/.5,0,1))
def sog(s,a,l,v,c): # Wind, der heller und lauter wird und ploetzlich abbricht
    k=s.st(a,l); aus=1-s.we(l-.02,l+.07); boe=1+.3*np.sin(P2*(1.3*s.t+2.2*k*k)+c*1.4)
    return v*aus*boe*(s.rau(260,1500)*k**1.2*(1-.4*k)+s.rau(900,4200)*k**2+.6*s.rau(3000,9000)*k**3+.22*s.ton(150+430*k**2)*k**2+.12*s.ton(225+645*k**2)*k**2)
def donner(s,t0,v,c): # Knacken, dann rollendes Grollen
    a=s.ab(t0); an=s.t>=t0; roll=sum(g*E(-((a-z)/.14)**2) for z,g in ((.12,1),(.36,.7),(.62,.8),(.95,.45),(1.3,.25)))
    return an*v*(s.rau(1500,11000)*E(-a*38)*.9+s.zapp(t0,.25,.05)+s.rau(90,620)*roll*(1-E(-a*60)))
def knall(s,v,c,gross):
    a=s.t; z=.012*c
    x=s.bumm(.0,58 if gross else 74,1.5,3.6 if gross else 6)+s.bumm(.0,120,.7,8)+s.rau(700,11000)*E(-a*30)*1.2+s.rau(160,2200)*E(-a*(3 if gross else 6))*1.1+s.rau(110,700)*s.we(0,.15)*E(-a*(1.5 if gross else 3.5))*(1.2 if gross else .6)   # letzter Teil: rollt durch die Schlucht
    welle=s.rau(300,3800)*s.we(.02,.12)*E(-s.ab(.12)*(2.2 if gross else 4))*(.8+.3*np.sin(P2*7*a+c*2))*.6                         # Druckwelle zieht vorbei
    brett=sum(s.plopp(t,f,.16,.03) for t,f in zip(np.sort(s.R.uniform(.25,1.5,9 if gross else 4)),s.R.uniform(260,900,9)))        # Bretter und Steine prasseln
    glanz=sum(s.glas(.05+.06*i,f,.12,2.4) for i,f in enumerate((1046.5,1568,2093,2637,3136)[:5 if gross else 3]))
    return v*(x+welle+brett+glanz)
slot(lambda s,c:sog(s,.35,2.95,1,c)+donner(s,.12,.5,c)*.6+donner(s,1.48,.8,c)*(1-s.we(2.93,3.03))+donner(s,2.53,.9,c)*(1-s.we(2.93,3.03)),.72,.16,.25)
slot(lambda s,c:knall(s,1,c,True),.92,.3,.6)
slot(lambda s,c:sog(s,.3,1.85,1,c),.5,.14,.25)
slot(lambda s,c:knall(s,1,c,False),.72,.22,.35)
x=np.concatenate(raus,1); pathlib.Path("puste").mkdir(exist_ok=True)
with wave.open("puste/wucht.wav","wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((np.clip(x,-1,1).T*32767).astype("<i2").tobytes())
n=int(D*S)
for i,k in enumerate(("sog_max","knall_max","sog_perfekt","knall_perfekt")):
    y=x[0][i*n:(i+1)*n]; print(k,"RMS je .25 s:"," ".join("%.2f"%np.sqrt((y[int(j*.25*S):int((j+1)*.25*S)]**2).mean()) for j in range(18)))
subprocess.run("ffmpeg -v error -y -i puste/wucht.wav -c:a libvorbis -q:a 5 puste/wucht.ogg",shell=True,check=True)
