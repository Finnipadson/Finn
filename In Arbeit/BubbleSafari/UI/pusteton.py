# Toene fuers normale Pusten (PusteTon.lua). Aufruf: python pusteton.py -> puste/puste.ogg. 6 Plaetze zu 6 s: schwach, normal, schnell, max, treffer (x3), jubel (x5-Abschuss).
# Zeiten = ZEIT in PusteFigur.lua: a = Stab oben, b = Pusten beginnt, l = Blase fertig, los = Abschuss. Danach uebernehmen FlugTon (spann_normal / los_normal). Alles glatt (siehe Furz-Falle in CLAUDE-NOTIZEN).
import sys; sys.argv=sys.argv[:1]+["-"]
import numpy as np, wave, pathlib, subprocess
quelle=pathlib.Path(__file__).with_name("spezialton.py").read_text(encoding="utf-8")
exec(quelle[:quelle.index("def sichern")])
D=6; raus=[]
def slot(fn,pegel,hall,la):
    s=Spur(D,500+len(raus)); x=[np.asarray(fn(s,c),float) for c in (0,1)]; x=np.array([v+hall*s.hall(v,la,250,8000) for v in x]); raus.append(x/np.abs(x).max()*pegel*np.clip((D-.12-s.t)/.5,0,1))
def ein(s,a,b): return s.rau(1100,5200)*s.st(a,b-.03)**1.4*(1-s.we(b-.07,b-.01))                      # Einatmen: wird heller, bricht vor dem Pusten ab
def pust(s,b,l,c,f0=290,f1=640):                                                                       # Pusten: Luft + weicher Ton, der mit der Blase hoeher wird
    x=s.st(b,l); h=s.fen(b,b+.09,l-.06,l+.1); f=f0*(f1/f0)**x*(1+.012*np.sin(P2*5*s.t))
    return h*(.6*s.rau(450,2600)*(1-.35*x)+.35*s.rau(2400,6500)*x+.2*s.ton(f)+.07*s.ton(2*f+3*c))
def blub(s,b,l,n): return sum(s.plopp(z,f,.09,.035) for z,f in zip(np.linspace(b+.12,l-.03,n),np.geomspace(430,1100,n)))
def glocke(s,t0,f,v): a=s.ab(t0); return (s.t>=t0)*v*(1-np.exp(-a*900))*sum(g*np.sin(P2*f*m*a+i)*np.exp(-a*d) for i,(m,g,d) in enumerate(((.5,.3,1.5),(1,1,1.8),(1.5,.25,2.6),(2,.5,3),(3,.2,5),(4.2,.1,8))))
def horn(s,t0,t1,f,v,c):                                                                              # weiches Blech fuer die Fanfare
    h=s.fen(t0,t0+.035,t1,t1+.3); hell=.5+.5*s.we(t0,t0+.12)
    return v*h*sum(np.sin(m*P2*f*(1+d)*s.t+m*c*.6)*hell**(m-1)/m**1.35 for m in range(1,9) for d in (-.0018,.0018))/2
def huster(s,z): return s.rau(600,3200)*s.fen(z,z+.03,z+.07,z+.13)+s.plopp(z+.05,520,.25,.04)
slot(lambda s,c:.7*ein(s,.2,.5)+huster(s,.65)+.9*huster(s,.95)+.15*s.ton(420-150*s.st(1.0,1.5))*s.fen(1.0,1.06,1.3,1.5),.34,.15,.2)
slot(lambda s,c:.7*ein(s,.3,.75)+pust(s,.75,1.85,c)+blub(s,.75,1.85,8),.42,.18,.25)
slot(lambda s,c:.6*ein(s,.1,.35)+pust(s,.35,.9,c)+blub(s,.35,.9,5),.42,.18,.25)
KLET=(523.3,587.3,659.3,784,880,1046.5,1174.7,1318.5,1568,1760,2093,2349.3,2637)
slot(lambda s,c:.75*glocke(s,0,1046.5,1)+.4*glocke(s,.09,1568,1)+.3*glocke(s,.18,2093,1)+.45*ein(s,.4,1.2)+.75*pust(s,1.2,2.95,c,290,870)
    +sum(s.glas(z,f,.1+.1*i/12,4) for i,(z,f) in enumerate(zip(1.25+1.65*np.linspace(0,1,13)**.8,KLET)))
    +.3*s.flaeche((261.6,392,523.3,659.3),c*2)*s.st(1.2,2.9)**1.5*(1-s.we(2.93,3.05))+.25*s.rau(5000,12000)*s.st(1.4,2.92)**2*(1-s.we(2.93,3.0)),.72,.35,.5)
slot(lambda s,c:.7*glocke(s,0,1318.5,1)+.6*glocke(s,.08,1760,1)+sum(s.glas(z,f,.08,4) for z,f in ((.16,2637),(.22,3520))),.5,.3,.4)
FAN=((0,.1,392),(.12,.1,523.3),(.24,.1,659.3))
def jubel(s,c):
    x=sum(horn(s,z,z+d,f,.55,c)+horn(s,z,z+d,f/2,.3,c) for z,d,f in FAN)+sum(horn(s,.38,1.25,f,v,c) for f,v in ((261.6,.3),(392,.34),(523.3,.36),(659.3,.36),(784,.5)))
    x=x+sum(s.glas(.38+.05*i,f,.12,2.5) for i,f in enumerate((1046.5,1318.5,1568,2093,2637)))
    knall=sum(s.rau(1200,9000)*(s.t>=z)*np.exp(-s.ab(z)*45)*.55+s.plopp(z,360,.4,.05) for z in (.02+.02*c,.2))      # Konfetti-Kanonen
    riesel=s.knistern(90*(s.t>.1)*np.exp(-s.ab(.1)*1.6))*.12*np.exp(-s.ab(.1)*1.2)                                 # Papier rieselt
    return x+knall+riesel
slot(jubel,.74,.32,.55)
x=np.concatenate(raus,1); pathlib.Path("puste").mkdir(exist_ok=True)
with wave.open("puste/puste.wav","wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((np.clip(x,-1,1).T*32767).astype("<i2").tobytes())
for i,n in enumerate(("schwach","normal","schnell","max","treffer","jubel")):
    y=x[0][i*D*S:(i+1)*D*S]; print(n,"RMS je .25 s:"," ".join("%.3f"%np.sqrt((y[int(k*.25*S):int((k+1)*.25*S)]**2).mean()) for k in range(16)))
subprocess.run("ffmpeg -v error -y -i puste/puste.wav -c:a libvorbis -q:a 5 puste/puste.ogg",shell=True,check=True); print("ok",x.shape[1]/S)
