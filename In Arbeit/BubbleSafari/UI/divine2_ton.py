# Ton fuer den grossen DIVINE BREATH. Aufruf: python divine2_ton.py -> divine2/divine2.ogg
# Zeiten in ECHTEN Sekunden, passend zu FlugDaten.DEHNUNG_DIVINE + Lichtgott.lua:
# .6-1.6 Himmel wird Abend und dreht sich | .95 erster Strahl | 2.45-4.2 Lichtgott kommt | 3.5 er hebt die Figur | 5.2 Fluegel brechen hervor, 6.0 Fluegelschlag | 6.5-7.7 tief einatmen, 7.7-7.95 STILLE | 7.95 / 8.6 / 9.3 drei Atemstoesse, 9.3 = Blase fertig | 9.95 Fluegel werden Federn | 11.3 Landung | 12.35 Abschuss
import subprocess, os
import numpy as np
from spezialton import Spur, sichern, P2
GOTT,HEB,FLUE,OFFEN,ATEM,I1,I2,BUMM,ZER,LAND,FLUG=2.45,3.5,5.2,6.0,6.5,7.95,8.6,9.3,9.95,11.3,12.35
s=Spur(15.2,77); t=s.t; R=s.R; aus=[]; a=s.ab(BUMM); auf=t>=BUMM; f=s.ab(FLUG); los=t>=FLUG
tief=s.rau(28,120); mitte=s.rau(80,1100); hell=s.rau(1500,9500); luft=s.rau(300,2600); still=1-s.fen(7.62,7.7,7.9,7.95)
def glocke(z,fr,v,ab=.9): # grosse Kirchenglocke: Teiltoene wie bei echten Glocken
    x=s.ab(z); return v*(t>=z)*sum(g*np.sin(P2*fr*m*x+c)*np.exp(-x*ab*d) for m,g,d,c in ((.5,.55,.5,0),(1,1,.8,1),(1.2,.55,1,2),(1.5,.35,1.3,.4),(2,.6,1.6,3),(2.67,.22,2.4,1),(3.01,.2,3,2),(4.1,.12,4.5,0)))*(1-np.exp(-x*400))
def schlag(z,v): x=s.ab(z)-.1; return v*(s.rau(90,900)*np.exp(-(x/.09)**2)+s.rau(900,5000)*.35*np.exp(-((x-.03)/.1)**2)) # grosser Fluegelschlag
himmel=s.rau(60,420)*.5*s.fen(.55,1.2,1.9,3)+s.rau(500,3500)*.2*s.fen(.6,1.1,1.5,2.4)
strahl=s.rau(2500,10000)*.13*s.fen(.9,1.15,1.6,3.4)+s.bumm(.97,52,.4,3)
kommt=tief*.8*s.fen(GOTT-.1,GOTT+1.2,4.3,5.4)+s.bumm(GOTT+.15,34,.6,1.6)+s.bumm(GOTT+1.2,38,.5,2)
heben=s.ton(150+170*s.st(HEB,5.1))*.05*s.fen(HEB,HEB+.4,4.7,5.2)+s.rau(800,5000)*.1*s.fen(HEB,4.2,4.8,5.2)
zieht=s.rau(600,6000)*.34*s.st(FLUE,OFFEN-.05)**2*(t<OFFEN)
schlaege=schlag(OFFEN,1.5)+schlag(6.75,.5)+schlag(7.3,.4)+s.bumm(OFFEN+.05,44,.8,2.6)
ein=(luft*.5+s.rau(1500,7000)*.35*s.st(ATEM,7.6))*s.st(ATEM,7.62)**1.4*(t<7.72)+s.ton(70+50*s.st(ATEM,7.6))*.22*s.st(ATEM,7.6)**2*(t<7.7)
def stoss(z,v,la): x=s.ab(z); return v*(t>=z)*(luft*(1-np.exp(-x*30))*np.exp(-x/la)+s.rau(150,900)*.7*np.exp(-x/la*1.3))+s.bumm(z,50,.55*v,3)+schlag(z-.06,.45*v)
atem=stoss(I1,.75,.35)+stoss(I2,.95,.38)+stoss(BUMM,.8,.5)+s.rau(200,3000)*.25*s.fen(I1,8.1,9.1,9.5)
bass=np.tanh(2.6*np.sin(P2*(32*a+100*(1-np.exp(-a*8))/8)))*np.exp(-a*1.3)*auf*.95
knall=(mitte*np.exp(-a*4)*1.1+hell*np.exp(-a*11)*.55+tief*np.exp(-a*1.1)*.9)*auf
zerfall=s.rau(3000,11000)*.14*s.fen(ZER,ZER+.25,10.5,11.2)+s.rau(300,1500)*.1*s.fen(ZER,10.3,10.7,11.3)
landung=s.bumm(LAND,80,.3,9)+mitte*.2*np.exp(-s.ab(LAND)*18)*(t>=LAND)
anlauf=s.ton(165+700*s.st(11.75,FLUG)**2)*.09*s.fen(11.75,12.1,FLUG-.02,FLUG)+s.rau(600,5000)*.25*s.st(11.8,FLUG)**2*(t<FLUG)
schuss=(mitte*np.exp(-f*4)*.95+hell*np.exp(-f*9)*.5+tief*np.exp(-f*1.6)*.8+s.rau(300,3000)*np.exp(-f*2)*.35)*los+s.bumm(FLUG,46,.85,3.2)
for c in range(2):
    anf=s.plopp(.1,560,.16)+s.rau(500,2400)*.12*s.fen(.02,.07,.12,.16)+s.glas(.2,1174.7,.2,1.8)+s.glas(.4,1760,.12,3)
    # D-Dur, hell und feierlich; der Chor wird mit jedem Bild groesser
    boden=s.flaeche((73.4,110,146.8),c*2.1)*(.3*s.we(.8,1.8)+.25*s.we(GOTT,4))*(1-.6*s.we(6.4,7.6))*(t<7.75)
    c1=s.flaeche((146.8,220,293.7,370),c+2,.4)*.5*s.fen(.9,1.7,2.4,3.2)
    c2=s.flaeche((146.8,196,293.7,392,493.9),c*3+1,.5)*.75*s.fen(GOTT,3.9,5,5.7)
    c3=s.flaeche((146.8,220,293.7,370,440,587.3,740),c*2+5,.5)*1.05*(t>=OFFEN-.05)*(1-np.exp(-s.ab(OFFEN-.05)*5))*(1-s.st(6.5,7.6))
    c4=s.flaeche((196,246.9,293.7,392,493.9,587.3),c*4+2,.5)*.8*s.fen(I1,8.2,9.1,9.32)
    c5=(s.flaeche((146.8,220,293.7,370,440,587.3,740,880),c*3+3,.5)*(1-np.exp(-a*4))*np.exp(-a*.42)*1.15)*auf
    gl=glocke(1,293.7,.13)+glocke(GOTT+.3,146.8,.34,.6)+glocke(4,196,.2,.7)+glocke(OFFEN,220,.24,.7)+glocke(BUMM,146.8,.42,.5)+glocke(BUMM+.02,293.7,.2,.6)+glocke(11.35,440,.1)
    harfe=sum(s.glas(z,fr,.1,2.6) for z,fr in zip(np.linspace(5.25,5.98,12),(293.7,370,440,587.3,740,880,1174.7,1480,1760,2349,2960,3520)))+sum(s.glas(z,fr,.1,2.2) for z,fr in zip(np.linspace(9.5,10.9,14),(3520,2960,2349,1760,2217,1480,1760,1174.7,1480,880,1174.7,740,880,587.3)))
    fun=sum(s.glas(z,float(R.choice([1760,2349,2960,3520,4699])),.045,5) for z in np.concatenate([R.uniform(1,5,26),R.uniform(6,7.5,12),R.uniform(9.4,11.8,28)]))
    trocken=(anf+himmel+strahl+kommt+heben+zieht+schlaege+ein)*(t<7.75)
    weich=boden+c1+c2+c3+gl*.9+harfe+fun
    alles=trocken+weich*still+.45*s.hall(weich+anf+schlaege*.3,.9)*still+atem+c4+bass+knall+c5+zerfall+landung+anlauf+schuss+.5*s.hall(c4*.5+c5*.6+knall*.3+atem*.25+schuss*.3,.9)*(t>=I1)
    aus.append(alles)
os.makedirs("divine2",exist_ok=True); sichern(s,aus,"divine2",(7.74,7.92),2)
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","divine2/divine2.wav","-c:a","libvorbis","-q:a","6","divine2/divine2.ogg"],check=True)
