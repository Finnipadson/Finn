# Ton fuer das grosse OVERCHARGE (Gewitter). Aufruf: python overcharge2_ton.py -> overcharge/overcharge2.ogg
# Zeiten in ECHTEN Sekunden, passend zu FlugDaten.DEHNUNG + Unwetter.lua:
# .16 Funke | .42 Ueberschlag | .79 / 1.16 / 1.53 Einschlaege | 1.75-3.0 Boden reisst auf, Blitze in die Blase | 3.0-3.14 Sog | 3.14-3.35 STILLE | 3.35 Riesenblitz | 3.9-5.3 geladene Ruhe | 6.0 Abschuss | 6.1 / 6.2 / 6.3 Einschlaege
import sys, subprocess
import numpy as np
from spezialton import Spur, sichern, P2
Z=[.79,1.161,1.531]; SOG,STOPP,BUMM,ENDE,FLUG=3.0,3.14,3.35,5.25,6.0
s=Spur(9.0,77); t=s.t; R=s.R; aus=[]
vorn=1-s.we(STOPP-.03,STOPP); auf=t>=BUMM; a=s.ab(BUMM); f=s.ab(FLUG); los=t>=FLUG
tief=s.rau(28,130); mitte=s.rau(90,900); hell=s.rau(900,9000); grollen=s.rau(35,260)
def donner(z,v,lang):                         # Knall, Rollen, tiefer Druck
    x=s.ab(z); an=t>=z
    rollen=sum(g*np.exp(-((x-m)/b)**2) for m,b,g in ((.18,.09,.8),(.42,.16,.6),(.8,.25,.4)))
    return v*an*(hell*np.exp(-x*26)*.9+mitte*np.exp(-x*7/lang)*1.1+tief*np.exp(-x*2.4/lang)*1.2+grollen*rollen*.7)+s.bumm(z,40,v*.9,3.5/lang)
gewitter=sum(donner(z,v,1) for z,v in zip(Z,(.4,.55,.75)))+sum(s.zapp(z,v,.06) for z,v in zip(Z,(.12,.18,.26)))
wind=s.rau(180,900)*(.7+.3*np.sin(P2*.6*t))*(.05+.2*s.st(.2,2.8))*(t<STOPP)
regen=grollen*(.12+.35*s.st(.2,2.6))
kn=s.knistern(np.where(t<.4,0,np.where(t<SOG,10+130*s.st(.5,SOG)**2,np.where(t<BUMM,0,np.where(t<FLUG,45+60*s.st(ENDE,FLUG),120*np.exp(-f*2))))))
steig=s.filt(np.tanh(1.5*s.ton(70+60*s.st(.6,1.8)+520*s.st(1.8,SOG)**1.7)),60,2600)*(.04+.2*s.st(.8,SOG)**1.4)*(t<SOG+.1)
# Boden reisst auf: Knacken + dumpfe Stoesse, immer dichter
kr=np.sort(1.72+1.25*R.uniform(0,1,17)**.7)
boden=sum(s.bumm(z,R.uniform(48,80),R.uniform(.12,.3),14)+(t>=z)*s.rau(300,2600)*np.exp(-s.ab(z)*34)*R.uniform(.2,.5) for z in kr)
bl=np.cumsum(np.linspace(.3,.15,7))+1.75
treffer=sum(s.zapp(z,.12+.03*i,.06,2600) for i,z in enumerate(bl) if z<SOG)
sog=s.rau(700,6500)*.6*s.st(2.85,STOPP-.01)**2*(t<STOPP); 
riese=donner(BUMM,1.5,1.9)+np.tanh(2.6*np.sin(P2*(32*a+110*(1-np.exp(-a*11))/11)))*np.exp(-a*1.7)*auf*.95+sum(s.zapp(BUMM+z,v,.08,3200) for z,v in ((0,.6),(.08,.4),(.17,.32),(.3,.22)))
laden=(s.ton(110)+.6*s.ton(165.3)+.4*s.ton(220.6))*.06*s.fen(3.9,4.4,FLUG-.02,FLUG)+s.ton(180+900*s.st(ENDE,FLUG)**2)*.12*s.fen(ENDE,5.8,FLUG-.03,FLUG)+s.rau(600,5000)*.22*s.st(5.5,FLUG)**2*(t<FLUG)
nach=grollen*.22*s.fen(4.0,4.6,5.6,6)
schuss=donner(FLUG,1.05,1.3)+s.rau(300,3500)*los*np.exp(-f*3)*.5+s.bumm(FLUG,50,.8,4)
jagd=sum(donner(FLUG+z,v,1)+s.zapp(FLUG+z,v*.4,.06) for z,v in ((.1,.35),(.2,.4),(.3,.45)))
for c in range(2):
    vor=(gewitter+wind+regen+steig*(1-.25*c)+boden+treffer+sog+kn*(.12+.25*s.st(.5,2.8))+s.plopp(.1,620,.2)+s.zapp(.163,.14,.02)+s.zapp(.42,.3,.05))*vorn
    hinten=riese+laden+nach+schuss+jagd+kn*auf*.2
    hall=s.hall((gewitter+treffer)*.35,.5,120,3000)*vorn+s.hall(riese*.3+schuss*.25+jagd*.2,.6,120,3500)
    aus.append(vor*.85+hinten+.4*hall)
sichern(s,aus,"overcharge",(STOPP+.01,BUMM-.01),1.2)
import os; os.replace("overcharge/overcharge.wav","overcharge/overcharge2.wav")
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","overcharge/overcharge2.wav","-c:a","libvorbis","-q:a","6","overcharge/overcharge2.ogg"],check=True)
