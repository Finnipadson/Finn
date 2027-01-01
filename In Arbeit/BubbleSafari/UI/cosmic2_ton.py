# Ton fuer die grosse COSMIC BUBBLE. Aufruf: python cosmic2_ton.py -> cosmic/cosmic2.ogg
# Zeiten in ECHTEN Sekunden, passend zu FlugDaten.DEHNUNG_COSMIC + Weltall.lua:
# .22 Stern | .6-.95 Himmel knackt, .97 bricht auf | 1.5-2.1 Planeten kommen | 2.2 Loch | 2.2-4.25 Sog waechst | 4.3-4.95 ZEIT STEHT | 4.95-5.35 alles hinein | 5.4-5.8 STILLE | 5.8 Urknall | 7-8.3 Galaxie | 7.69 Komet | 8.6-9.05 Anlauf, 9.05 Abschuss
import sys, subprocess
import numpy as np
from spezialton import Spur, sichern, P2
LOCH,STEHT,REIN,WEISS,BUMM,FLUG=2.2,4.3,4.95,5.35,5.8,9.05
s=Spur(12.2,45); t=s.t; R=s.R; aus=[]; a=s.ab(BUMM); auf=t>=BUMM; f=s.ab(FLUG); los=t>=FLUG
steht=1-s.we(STEHT-.03,STEHT+.04); still=1-s.we(WEISS+.02,WEISS+.06)
tief=s.rau(28,120); mitte=s.rau(80,1100); hell=s.rau(1500,9500); grollen=s.rau(35,240)
def glasbruch(z,v): # Himmel springt: harter Knack, viele kleine Splitter
    x=s.ab(z); return v*(t>=z)*(hell*np.exp(-x*22)+.5*mitte*np.exp(-x*14))+sum(s.glas(z+d,float(R.uniform(2200,6200)),v*.13*np.exp(-d*3),9) for d in R.uniform(0,.55,16))
def heran(z,la,v,lo,hi): x=np.clip((t-z)/la,0,1); return v*s.rau(lo,hi)*np.sin(np.pi*x)**2*(x<1) # etwas Grosses zieht vorbei
knacks=sum(s.filt((t>=z)*hell*np.exp(-s.ab(z)*60),900,9000)*v for z,v in ((.6,.25),(.7,.3),(.79,.38),(.87,.48),(.93,.6)))
bruch=glasbruch(.97,.75)+s.bumm(.97,42,.75,3.2)+grollen*np.exp(-s.ab(.97)*2)*(t>=.97)*.5
planeten=heran(1.35,.9,.5,40,300)+heran(1.55,.8,.3,60,420)+heran(1.7,.7,.22,90,600)
herz=sum(s.herz(z,v) for z,v in ((2.45,.3),(2.85,.38),(3.2,.46),(3.52,.54),(3.8,.6),(4.05,.68)))
oeffnen=s.bumm(LOCH,38,.7,3.5)+s.ton(420*2**(-2.6*s.st(LOCH-.25,LOCH+.1)))*.12*s.fen(LOCH-.25,LOCH-.1,LOCH,LOCH+.15)
lade=s.st(LOCH,STEHT)
brumm=np.tanh(2.3*s.ton(31+32*lade**2))*lade**1.5*.45*(1+.3*np.sin(P2*np.cumsum(2.5+12*lade)/48000))*(t<STEHT+.1)
sog=(s.rau(220,1200)*.4+s.rau(900,5200)*.42*lade)*lade**1.6*(t<STEHT+.1)
stuecke=sum(s.bumm(z,float(R.uniform(60,120)),float(R.uniform(.06,.16)),20)+(t>=z)*mitte*np.exp(-s.ab(z)*26)*R.uniform(.1,.26) for z in np.sort(LOCH+.2+1.7*R.uniform(0,1,18)**.8)) # Holz und Steine reissen sich los
hinein=(s.rau(700,6500)*.5+s.ton(340*2**(-3.2*s.st(REIN,WEISS)))*.2+grollen*.5)*s.st(REIN-.02,WEISS-.01)**2*(t<WEISS)
bass=np.tanh(3*np.sin(P2*(28*a+110*(1-np.exp(-a*8))/8)))*np.exp(-a*1.15)*auf*1.15
knall=(mitte*np.exp(-a*3.6)*1.5+hell*np.exp(-a*13)*.7+tief*np.exp(-a*.95)*1.05+grollen*np.exp(-a*1.3)*.5)*auf
wellen=s.rau(120,800)*auf*sum(v*np.exp(-((a-m)/.08)**2) for m,v in ((.2,.6),(.42,.42),(.66,.28)))
anlauf=s.ton(165+700*s.st(8.5,FLUG)**2)*.1*s.fen(8.5,8.9,FLUG-.02,FLUG)+s.rau(600,5000)*.25*s.st(8.55,FLUG)**2*(t<FLUG)
schuss=(mitte*np.exp(-f*4)*.95+hell*np.exp(-f*9)*.5+tief*np.exp(-f*1.6)*.8+s.rau(300,3000)*np.exp(-f*2)*.35)*los+s.bumm(FLUG,46,.85,3.2)
for c in range(2):
    anf=s.plopp(.1,560,.16)+s.rau(500,2400)*.12*s.fen(.02,.07,.12,.16)+s.glas(.22,1318.5,.24,1.6)+s.glas(.42,1975.5,.12,3)
    raum=s.flaeche((55,82.4,110,146.8),c*2.1)*(.34*s.we(.95,1.9)+.3*s.we(2.4,4)); staunen=s.flaeche((220,329.6,440,554.4),c+2,.3)*.4*s.fen(1,1.7,2.2,3)
    unheil=s.flaeche((155.6,164.8,220,233.1,311.1),c+1,.21)*.34*s.we(2.3,4.2)**1.4
    gl=sum(s.glas(z,float(R.choice([1760,2093,2637,3136,3520])),.05,6) for z in np.sort(R.uniform(1.1,4.2,34)))
    vor=(anf+knacks+bruch*(1-.15*c)+planeten+oeffnen+raum+staunen+unheil+herz+brumm+sog+stuecke+gl)*steht
    zeit=s.herz(4.62,.8)+s.flaeche((880,1318.5),c)*.035*s.fen(4.36,4.5,4.8,4.97)
    chor=(s.flaeche((220,277.2,329.6,440,554.4,659.3,880),c*3+1,.5)*(1-np.exp(-a*3.5))*np.exp(-a*.5)*1.05+s.flaeche((293.7,369.9,440,587.3,739.9,1174.7),c*2+4,.4)*.6*s.fen(7,7.5,8.5,10.5))*auf
    werden=sum(s.glas(z,fr,.12,2.2) for z,fr in zip(np.linspace(6,7.15,12),(554.4,659.3,880,1108.7,1318.5,1760,1108.7,1318.5,1760,2217,2637,3520)))
    fun=sum(s.glas(z,float(R.choice([1760,2217,2637,3520])),.055,4) for z in R.uniform(6.3,8.8,30)); komet=s.rau(1800,8000)*.1*s.fen(7.1,7.4,7.6,7.72)+s.glas(7.69,1760,.24,1.6)+s.glas(7.74,2637,.1,2.2)
    hall=.4*s.hall(anf+knacks+bruch*.5+gl+herz*.3+stuecke*.5,.6)*(1-s.we(STEHT+.05,STEHT+.45))+.25*s.hall(zeit,.4)*still
    aus.append(vor+zeit+(hinein)*still+hall+bass+knall+wellen+chor+werden+fun+komet+anlauf+schuss+.5*s.hall(chor*.5+werden+fun+komet+knall*.35+schuss*.3,.8))
sichern(s,aus,"cosmic",(WEISS+.1,BUMM-.01),2)
import os; os.replace("cosmic/cosmic.wav","cosmic/cosmic2.wav")
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","cosmic/cosmic2.wav","-c:a","libvorbis","-q:a","6","cosmic/cosmic2.ogg"],check=True)
