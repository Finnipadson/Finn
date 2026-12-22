# Toene fuers Trainingsgeraet (TrainingsGeraet.lua). Aufruf: python trainingston.py -> training/training.ogg. 4 Plaetze zu 3 s: pusten, glocke, feld, aufwerten. Alles glatt (siehe Furz-Falle in CLAUDE-NOTIZEN.md).
import sys; sys.argv=sys.argv[:1]+["-"]
import numpy as np, wave, pathlib, subprocess
quelle=pathlib.Path(__file__).with_name("spezialton.py").read_text(encoding="utf-8")
exec(quelle[:quelle.index("def sichern")])
D=3; raus=[]
def slot(fn,pegel,hall,la):
    s=Spur(D,400+len(raus)); x=[np.asarray(fn(s,c),float) for c in (0,1)]; x=np.array([v+hall*s.hall(v,la,200,8000) for v in x]); raus.append(x/np.abs(x).max()*pegel*np.clip((D-.12-s.t)/.5,0,1))
glo=lambda s,t0,f,v: sum(g*v*(s.t>=t0)*(1-np.exp(-s.ab(t0)*900))*np.sin(P2*f*m*s.ab(t0)+i)*np.exp(-s.ab(t0)*d) for i,(m,g,d) in enumerate(((.5,.35,1.4),(1,1,1.7),(1.19,.4,2.2),(1.5,.3,2.6),(2,.55,3),(2.74,.28,4.5),(3.76,.16,7),(5.4,.1,11))))
slot(lambda s,c:s.rau(700,4200)*s.fen(0,.07,.2,.42)*(.85+.15*np.sin(P2*3*s.t+c))+.12*s.ton(420+260*s.st(0,.35))*s.fen(.02,.12,.22,.4)+sum(s.plopp(z,f,.09,.04) for z,f in ((.2,700),(.27,880),(.33,1040))),.5,.12,.2)
slot(lambda s,c:glo(s,0,880,1)+.25*glo(s,.001,1318.5,1)+.15*s.rau(3000,9000)*np.exp(-s.t*60)+sum(s.glas(z,f,.06,3) for z,f in ((.1,2093),(.18,2637),(.26,3136))),.8,.35,.5)
slot(lambda s,c:s.glas(0,1046.5,.5,9)+s.glas(.03,1568,.3,9)+s.plopp(0,620,.2,.03),.4,.15,.25)
slot(lambda s,c:s.rau(400,5000)*s.st(0,.45)**2*(1-s.we(.45,.5))*.5+s.plopp(.48,300,.7,.1)+sum(s.glas(.5+.07*i,f,.34,2.4) for i,f in enumerate((523.3,659.3,784,1046.5,1318.5,1568)))+.5*s.flaeche((261.6,392,523.3,659.3),c*2)*s.fen(.5,.65,1.3,2.5)+.4*glo(s,.92,1046.5,1),.8,.4,.6)
x=np.concatenate(raus,1); pathlib.Path("training").mkdir(exist_ok=True)
with wave.open("training/training.wav","wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((np.clip(x,-1,1).T*32767).astype("<i2").tobytes())
subprocess.run("ffmpeg -v error -y -i training/training.wav -c:a libvorbis -q:a 5 training/training.ogg",shell=True,check=True); print("ok",x.shape[1]/S)
