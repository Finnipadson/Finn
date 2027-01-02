# Ton fuer DIVINE BREATH "Baum aus Licht". Aufruf: python divine3_ton.py -> divine3/divine3.ogg
# Zeiten in echten Sekunden = T in Divine.lua: .3 Samen faellt | 1.7 Aufprall, kurze STILLE | 1.95 Wurzeln rasen | 2.9 Stamm bricht hoch | 3.7-6.05 Ast hebt die Figur durch die Wolken | 6.05 ueber den Wolken | 6.5 Blueten | 7.2 einatmen | 7.9-9.3 pusten | 9.3 Blase fertig | 9.9-10.35 Blueten-Sturm | 12-12.7 aufladen, Abschuss
import subprocess, os
import numpy as np
from spezialton import Spur, sichern, P2
SAMEN,BODEN,WURZ,STAMM,AST,OBEN,BLUE,ATEM,PUST,BUMM,STURM,ZUR,FLUG=.3,1.7,1.95,2.9,3.7,6.05,6.5,7.2,7.9,9.3,9.9,10.35,12.7
s=Spur(15.4,91); t=s.t; R=s.R; aus=[]; a=s.ab(BUMM); auf=t>=BUMM; f=s.ab(FLUG); los=t>=FLUG
tief=s.rau(28,120); mitte=s.rau(80,1100); hell=s.rau(1500,9500); luft=s.rau(300,2600)
still=(1-s.fen(1.72,1.77,1.9,1.95))*(1-s.fen(7.74,7.8,7.87,7.92))
def glocke(z,fr,v,ab=.9):
    x=s.ab(z); return v*(t>=z)*sum(g*np.sin(P2*fr*m*x+c)*np.exp(-x*ab*d) for m,g,d,c in ((.5,.55,.5,0),(1,1,.8,1),(1.2,.55,1,2),(1.5,.35,1.3,.4),(2,.6,1.6,3),(2.67,.22,2.4,1),(3.01,.2,3,2),(4.1,.12,4.5,0)))*(1-np.exp(-x*400))
def knarz(von,bis,n,v): # Holz: viele kurze, tiefe Knackser, die sich zu einem Knarzen verdichten
    y=np.zeros(s.N)
    for z in np.sort(R.uniform(von,bis,n)):
        x=s.ab(z); fr=R.uniform(130,620); y+=(t>=z)*R.uniform(.3,1)*np.sin(P2*fr*x*(1+.4*np.exp(-x*60)))*np.exp(-x*R.uniform(45,130))
    return v*y
fall=s.ton(1250-800*s.st(SAMEN,BODEN)**1.5+14*np.sin(P2*6*t))*.05*s.fen(SAMEN,.6,1.5,1.69)*(t<BODEN)
tropf=s.plopp(BODEN,420,.34,.09)+s.bumm(BODEN,62,.45,7)
wurzel=s.bumm(WURZ,40,.8,2.4)+s.rau(250,3500)*.34*s.fen(WURZ,2.05,2.5,3.1)+s.rau(40,300)*.55*s.fen(WURZ,2.2,2.75,3.1)+knarz(2,2.9,70,.16)
stamm=s.bumm(STAMM,34,1.1,1.7)+s.bumm(STAMM+.03,70,.5,5)+(mitte*.8*np.exp(-s.ab(STAMM)*3)+hell*.3*np.exp(-s.ab(STAMM)*9))*(t>=STAMM)+tief*.8*s.fen(STAMM,3.1,5.3,6)+knarz(2.9,5.2,150,.15)+sum(s.bumm(z,R.uniform(70,130),.16,14) for z in R.uniform(3.1,3.9,9))
ast=s.bumm(AST,56,.5,5)+knarz(AST,AST+.5,46,.2)
steigt=s.rau(300,4500)*.42*s.we(3.9,5.9)**1.5*(1-s.we(OBEN-.1,OBEN+.25))+s.ton(110+220*s.st(3.9,OBEN)**1.5)*.06*s.fen(3.9,4.4,5.8,OBEN)
wolke=s.rau(150,1800)*.35*s.fen(5.7,OBEN,OBEN+.1,7)
ein=(luft*.5+s.rau(1500,7000)*.35*s.st(ATEM,7.75))*s.st(ATEM,7.76)**1.4*(t<7.8)+s.ton(70+50*s.st(ATEM,7.75))*.2*s.st(ATEM,7.75)**2*(t<7.8)
x=s.ab(PUST); atem=(luft*(1-np.exp(-x*20))*(.75*np.exp(-x/.5)+.34)*(t>=PUST)*(1-s.we(9.1,9.4))+s.rau(150,900)*.4*s.fen(PUST,8,9,9.35))+s.bumm(PUST,50,.45,3)
faeden=s.ton(293.7*(1+s.st(PUST,BUMM)**2))*.05*s.fen(8,8.5,9.2,9.3)+s.rau(3000,10000)*.16*s.st(PUST,BUMM)**2*(t<BUMM)
bass=np.tanh(2.6*np.sin(P2*(32*a+100*(1-np.exp(-a*8))/8)))*np.exp(-a*1.3)*auf*.95
knall=(mitte*np.exp(-a*4)*1.05+hell*np.exp(-a*11)*.5+tief*np.exp(-a*1.1)*.9)*auf
sturm=s.rau(700,6500)*.42*s.fen(9.55,10.25,ZUR,11.1)+s.rau(200,900)*.25*s.fen(9.6,10.2,10.4,11)
anlauf=s.ton(165+700*s.st(12,FLUG)**2)*.09*s.fen(12,12.3,FLUG-.02,FLUG)+s.rau(600,5000)*.25*s.st(12.05,FLUG)**2*(t<FLUG)
schuss=(mitte*np.exp(-f*4)*.95+hell*np.exp(-f*9)*.5+tief*np.exp(-f*1.6)*.8+s.rau(300,3000)*np.exp(-f*2)*.35)*los+s.bumm(FLUG,46,.85,3.2)
for c in range(2):
    anf=s.plopp(.1,560,.16)+s.glas(.3,1174.7,.16,1.8)+s.glas(.72,1760,.1,2.4)+s.glas(1.15,1480,.1,2.4)+s.glas(BODEN,880,.26,2)+s.glas(BODEN+.01,1318.5,.14,2.4)
    boden=s.flaeche((73.4,110,146.8),c*2.1)*(.14*s.we(.3,1.2)+.3*s.we(WURZ,2.8)+.16*s.we(STAMM,4))*(1-.6*s.we(7,7.75))*(t<7.85)
    c1=s.flaeche((146.8,220,293.7),c+2,.4)*.45*s.fen(WURZ,2.6,3.3,4)
    c2=s.flaeche((196,246.9,293.7,392,493.9),c*3+1,.5)*.85*s.fen(3.3,4.4,5.2,6)
    c2b=s.flaeche((220,277.2,329.6,440,554.4),c*3+4,.5)*.9*s.fen(4.9,5.7,5.95,6.2)
    c3=s.flaeche((146.8,220,293.7,370,440,587.3,740),c*2+5,.5)*1.1*(t>=OBEN)*(1-np.exp(-s.ab(OBEN)*6))*(1-s.st(7,7.75))
    c4=s.flaeche((196,246.9,293.7,392,493.9,587.3),c*4+2,.5)*.8*s.fen(PUST,8.3,9.1,9.32)
    c5=(s.flaeche((146.8,220,293.7,370,440,587.3,740,880),c*3+3,.5)*(1-np.exp(-a*4))*np.exp(-a*.42)*1.15)*auf
    gl=glocke(STAMM,146.8,.3,.6)+glocke(OBEN,146.8,.3,.6)+glocke(OBEN+.02,293.7,.2,.7)+glocke(BUMM,146.8,.42,.5)+glocke(BUMM+.02,293.7,.2,.6)+glocke(ZUR+.15,440,.12)
    D=(293.7,370,440,587.3,740,880,1174.7,1480,1760,2349,2960,3520)
    wurzeln=sum(s.glas(z,fr,.07,3) for z,fr in zip(np.linspace(WURZ,2.85,14),(D+(2349,3520))))
    blueten=sum(s.glas(z,fr*(1+.002*c),.1,2.4)+s.plopp(z,fr*.5,.05,.03) for z,fr in zip(np.linspace(BLUE,7.55,20),D+tuple(q*1.0 for q in D[4:])))
    ranken=sum(s.glas(z,D[i%8+2],.06,3) for i,z in enumerate(np.linspace(4,5.8,16)))
    regen=sum(s.glas(z,fr,.1,2.2) for z,fr in zip(np.linspace(9.6,11.4,16),(3520,2960,2349,1760,2217,1480,1760,1174.7,1480,880,1174.7,740,880,587.3,740,440)))
    fun=sum(s.glas(z,float(R.choice([1760,2349,2960,3520,4699])),.04,5) for z in np.concatenate([R.uniform(.5,1.5,6),R.uniform(6.1,7.6,14),R.uniform(9.4,12,26)]))
    trocken=(anf+fall+tropf+wurzel+stamm+ast+steigt+wolke+ein)*still*(t<7.9)
    weich=boden+c1+c2+c2b+c3+gl*.9+wurzeln+blueten+ranken+regen+fun
    alles=trocken+weich*still+.42*s.hall(weich+anf+stamm*.12+wurzel*.1,.9)*still+atem+faeden+c4+bass+knall+c5+sturm+anlauf+schuss+.5*s.hall(c4*.5+c5*.6+knall*.3+atem*.2+schuss*.3,.9)*(t>=PUST)
    aus.append(alles)
os.makedirs("divine3",exist_ok=True); sichern(s,aus,"divine3",(7.81,7.89),2)
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","divine3/divine3.wav","-c:a","libvorbis","-q:a","6","divine3/divine3.ogg"],check=True)
