# Tonspuren der drei Spezialanimationen OVERCHARGE, BUBBLE TORNADO, COSMIC BUBBLE. Aufruf: python spezialton.py [overcharge|tornado|cosmic]
# Schichten je Spur: Umgebung, Atem, Energieaufbau, Spannung, Herzschlag, STILLE, Hauptschlag, Bass, Nachhall, kleine Schlussgeraeusche.
# Alle Zeiten = Zeittafel T in Overcharge.lua / Tornado.lua / Cosmic.lua (nicht einzeln verschieben!). DIVINE: divine_bauen.py
import numpy as np, wave, sys
S=44100; P2=2*np.pi
class Spur:
    def __init__(s,dauer,saat): s.N=int(dauer*S); s.D=dauer; s.t=np.arange(s.N)/S; s.R=np.random.default_rng(saat)
    def st(s,a,b): return np.clip((s.t-a)/(b-a),0,1)
    def we(s,a,b): x=s.st(a,b); return x*x*(3-2*x)
    def fen(s,a,b,c,d): return s.we(a,b)*(1-s.we(c,d))
    def ab(s,a): return np.maximum(s.t-a,0)
    def filt(s,x,lo,hi): f=np.fft.rfftfreq(len(x),1/S); return np.fft.irfft(np.fft.rfft(x)*(1/(1+(lo/np.maximum(f,1))**4))*(1/(1+(f/hi)**4)),len(x))
    def rau(s,lo,hi): x=s.filt(s.R.normal(0,1,s.N),lo,hi); return x/np.abs(x).max()
    def ton(s,f): return np.sin(P2*np.cumsum(f*np.ones(s.N))/S)
    def glas(s,t0,f,v,ab=3): a=s.ab(t0); return (s.t>=t0)*v*(1-np.exp(-a*1000))*sum(g*np.sin(P2*f*m*a)*np.exp(-a*ab*d) for m,g,d in ((1,1,1),(2,.35,1.7),(2.76,.28,2.6),(5.4,.12,5)))
    def plopp(s,t0,f,v,la=.06): a=s.ab(t0); return (s.t>=t0)*v*np.sin(P2*np.cumsum(f*(1+1.6*(1-np.exp(-a/la*1.6))))/S)*np.exp(-a/la*1.5)*(1-np.exp(-a*1500))
    def bumm(s,t0,f,v,ab,fall=3.2): a=s.ab(t0); return (s.t>=t0)*v*np.tanh(2.2*np.sin(P2*np.cumsum(f+f*fall*np.exp(-a*24))/S))*np.exp(-a*ab)*(1-np.exp(-a*700))
    def herz(s,t0,v): return s.bumm(t0,44,v,17,1.2)+s.bumm(t0+.0,88,v*.35,30,.6)
    def zapp(s,t0,v,la=.05,f=2400):   # elektrischer Ueberschlag: Knacken + schnell fallender rauer Ton
        a=s.ab(t0); an=(s.t>=t0)*np.exp(-a/la*1.4); return v*an*(.7*s.rau(2200,13000)*np.sign(np.sin(P2*113*a))+.35*np.sign(np.sin(P2*np.cumsum(f*(.35+.65*np.exp(-a*40)))/S)))
    def knistern(s,dichte): # dichte = Knackser je Sekunde (Kurve)
        kn=s.filt((s.R.random(s.N)<dichte/S)*s.R.normal(0,1,s.N)*s.R.uniform(.4,1.6,s.N),1200,11000); e=np.exp(-np.arange(int(.012*S))/(.0022*S)); kn=np.convolve(kn,e*s.R.normal(0,1,len(e)),"full")[:s.N]; return kn/np.abs(kn).max()
    def flaeche(s,fs,v=0,lfo=.35): return sum(np.sin(P2*f*(1+d*.004)*s.t+i*1.7+v+.6*np.sin(P2*lfo*s.t+i))/(1+i*.3) for i,f in enumerate(fs) for d in (-.4,.35))/len(fs)
    def hall(s,x,la,lo=250,hi=6500): n=int(la*4.5*S); h=s.filt(s.R.normal(0,1,n)*np.exp(-np.arange(n)/(la*S)),lo,hi); L=2**20; return np.fft.irfft(np.fft.rfft(x,L)*np.fft.rfft(h,L),L)[:s.N]/np.sqrt((h**2).sum())
def sichern(sp,aus,name,still,aus_ab):
    s=np.tanh(np.array(aus)*.95); s/=np.abs(s).max(); s*=.94*np.clip((sp.D-sp.t)/aus_ab,0,1)
    with wave.open(f"{name}/{name}.wav","wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((s.T*32767).astype("<i2").tobytes())
    r=lambda a,b: float(np.sqrt((s[0][int(a*S):int(b*S)]**2).mean()))
    print(name,"Pegel je 0.1 s:"," ".join(f"{k/10:.1f}:{r(k*.1,k*.1+.1):.2f}" for k in range(int(sp.D*10)-3)),"| Stille",round(r(*still),4))

def overcharge():
    # .14 Funke, .36 Ueberschlag + Fehlerton, .58/.80/1.02 Pulse, 1.15 Kontrollverlust, 1.75 alles hinein, 1.85-2.00 STILLE, 2.00 Knall, 2.58/2.76/2.90 Schritte, 3.02 letzter Funke
    s=Spur(4.6,21); t=s.t; aus=[]; vorn=1-s.we(1.83,1.855); auf=t>=2.0; a=s.ab(2.0)
    kn=s.knistern(np.where(t<.36,0,np.where(t<1.76,12+150*s.st(.4,1.75)**2,np.where(t<2,0,210*np.exp(-a*2.4)*(t<3.0)))))
    fr=64+90*s.st(.5,1.15)+420*s.st(1.1,1.8)**1.6; ph=P2*np.cumsum(fr)/S; brumm=np.tanh(s.filt(np.sin(ph)+.55*np.sin(2*ph+.3)+.4*np.sin(3.01*ph)+.25*np.sign(np.sin(ph*.5)),60,3000)*1.2*(1+.4*np.sin(P2*np.cumsum(14+34*s.st(.5,1.75))/S)))*(.05*s.st(.4,.6)+.27*s.st(.55,1.78)**1.4)*(t<1.86)
    pfeif=(s.ton(1700+3300*s.st(1.1,1.78)**1.3+260*np.sin(P2*9*t))+.5*s.ton(2570+4700*s.st(1.1,1.78)**1.3))*.045*s.fen(1.1,1.5,1.76,1.8)     # hoch und unangenehm, aber leise
    fehler=np.sign(np.sin(P2*np.where(t<.42,740,494)*t))*((t>.38)&(t<.47))*.1*(np.sin(P2*60*t)>-.3)
    fehler=s.filt(fehler,200,3500)
    atem=s.rau(500,2600)*(.16*s.fen(.02,.08,.12,.15)+.22*s.fen(.46,.52,.55,.6)+.16*s.fen(.66,.72,.75,.8)+.14*s.fen(.88,.94,.97,1.02))
    puls=sum(s.bumm(z,f,v,8)+s.zapp(z,v*.32,.06) for z,f,v in ((.58,44,.34),(.80,49,.44),(1.02,55,.56)))
    boden=sum(s.zapp(z,.2,.05,1800)+s.bumm(z,60,.18,18) for z in (1.2,1.33,1.45,1.55,1.65,1.72)); wack=s.ton(52+16*np.sin(P2*6.5*t))*.24*s.fen(1.12,1.3,1.74,1.84)
    sogx=s.rau(700,6500)*.5*s.st(1.72,1.84)**2*(t<1.85); herz=s.herz(1.765,.5)
    knall=(s.rau(900,9000)*np.exp(-a*24)*.9+s.rau(90,900)*np.exp(-a*5.5)*1.5+s.rau(30,140)*np.exp(-a*1.9)*1.1)*auf
    donner=s.rau(60,500)*auf*(np.exp(-((a-.24)/.08)**2)*.8+np.exp(-((a-.42)/.12)**2)*.5)
    bass=np.tanh(2.8*np.sin(P2*(33*a+105*(1-np.exp(-a*12))/12)))*np.exp(-a*2.7)*auf*1.05
    blitze=sum(s.zapp(2+z,v,.07,3000) for z,v in ((0,.6),(.07,.45),(.15,.4),(.26,.3)))+np.sign(np.sin(P2*100*t))*s.rau(1500,7000)*np.exp(-a*4.5)*auf*.4
    schluss=sum(s.bumm(z,70,v,26,1) for z,v in ((2.6,.2),(2.77,.24),(2.92,.17)))+s.rau(400,1800)*(.1*s.fen(2.46,2.52,2.6,2.7)+.08*s.fen(3.12,3.2,3.3,3.5))+s.zapp(3.02,.3,.035,3400)+s.glas(3.03,2349,.07,6)
    blubb=np.sin(P2*(150*a+9*np.sin(P2*5.5*a)))*np.exp(-a*3)*auf*.2*(a>.12)
    for c in range(2):
        vor=(kn*(.1+.3*s.st(.5,1.7))*(t<1.8)+brumm+pfeif*(1-.4*c)+fehler+atem+s.plopp(.1,620,.2)+s.zapp(.14,.16,.02)+s.zapp(.36,.34,.05)+puls+boden+wack+sogx+herz)*vorn
        nach=bass+knall+donner+blitze+kn*auf*.45+blubb+schluss
        aus.append(vor*(.8+.9*(1-s.we(.42,.7)))+.3*s.hall(vor*.4,.14)*vorn+nach+.42*s.hall(knall*.5+blitze+schluss*.6,.42))
    sichern(s,aus,"overcharge",(1.87,1.995),.9)

def tornado():
    # .1-.3 erste Blasen, .48 huscht vorbei, .6 Wirbel, 1.3-2.2 Naturgewalt, 2.2 Auge (Wind gedaempft), 2.66-3.05 Stillstand mit Glaston, 3.05 Sog rueckwaerts, 3.34 gepresst, 3.40 POP, 3.72 Landung, 3.96 letzte Blase
    s=Spur(5.8,33); t=s.t; R=s.R; aus=[]; a=s.ab(3.4); auf=t>=3.4; vorn=1-s.we(3.365,3.395); PENT=(523.3,587.3,659.3,784,880)
    bl=[(z,R.uniform(520,1000),.26,.045) for z in (.09,.14,.18,.23,.28)]+[(z,R.uniform(420,900),.05+.05*z,.04) for z in np.sort(R.uniform(.7,2.2,30))]
    q,k=3.07,0
    while q<3.33: x=(q-3.07)/.27; bl.append((q,PENT[k%5]*2**(x*1.9-.35),.14+.2*x,.045-.02*x)); q+=.026*(1-x)+.009; k+=1
    bl+=[(z,R.uniform(600,1150),.12,.04) for z in (3.55,3.62,3.7,3.83)]
    kraft=.24*s.we(.55,.9)+.24*s.we(.8,1.35)+.6*s.we(1.25,2.0); zu=1-.9*s.we(2.18,2.32); ruhe=1-s.we(2.655,2.675); tp=np.cumsum(.8+7*s.st(.6,2.0)**1.4)/S
    laub=s.rau(3500,12000)*(.5+.5*np.sign(np.sin(P2*23*t)))*.07*s.fen(1.3,1.7,2.15,2.25)
    husch=s.rau(900,5000)*.42*np.exp(-((t-.5)/.035)**2)
    for c in range(2):
        um=.6+.4*np.sin(P2*tp*.5+c*np.pi*.8); dumpf=s.rau(60,320); mitte=s.rau(180,900); hoch=s.rau(800,3600)*s.st(.8,2)
        wind=(.8*mitte+.75*hoch+.2*s.rau(3200,9000)*s.st(1.3,2)**2)*kraft*um*zu+dumpf*(.45*kraft+.12*s.we(2.2,2.35))*(1-.35*s.we(2.2,2.35))
        bass=np.tanh(1.8*s.ton(34+20*s.st(1.2,2.2)))*(.34*s.we(1.25,2.0)*(1-.8*s.we(2.2,2.35)))
        schwung=s.rau(350,2600)*sum(v*np.exp(-((t-m)/.07)**2) for m,v in ((.66,.18),(1.24,.3),(1.44,.36),(1.62,.42),(1.78,.46),(1.95,.42),(2.1,.3)))
        auge=s.flaeche((293.7,440,587.3,740),c*2.1)*.17*s.fen(2.2,2.42,2.62,2.67)
        funk=sum(s.glas(z,float(R.choice([1568,1760,2093,2349,2637])),.028,8) for z in R.uniform(.7,2.6,20))
        warm=(wind+bass+schwung+laub+auge+funk)*ruhe
        still=s.glas(2.68,2093,.3,1.3)*(1-s.we(2.98,3.06))+s.rau(600,2500)*.05*s.fen(2.7,2.8,2.95,3.03)
        rueck=(s.rau(500,5500)*.75+dumpf*.5)*s.st(3.05,3.36)**1.6*(t<3.4)*(t>3.04)+sum(np.sin(P2*np.cumsum(f*2**(s.st(3.05,3.36)*1.2))/S+c+i) for i,f in enumerate((330,494,659)))/3*s.st(3.05,3.35)*.2*(t<3.4)
        blasen=sum(s.plopp(z,f,v*(1+(.4 if (i+c)%2 else -.4)),la) for i,(z,f,v,la) in enumerate(bl))
        pop=(np.tanh(2.6*np.sin(P2*np.cumsum(52+250*np.exp(-a*24)+90*np.exp(-((a-.05)/.03)**2))/S))*np.exp(-a*4.6)*1.1+np.sin(P2*np.cumsum(380*(1+1.8*(1-np.exp(-a*30))))/S)*np.exp(-a*15)*.65+s.rau(900,7000)*np.exp(-a*20)*.6+s.rau(120,900)*np.exp(-a*4)*.8+s.rau(30,120)*np.exp(-a*2.6)*.7)*auf
        klang=sum(s.glas(3.4+i*.026,f,.15,1.9) for i,f in enumerate((523.3,784,1046.5,1318.5,1568,2093)))
        land=s.bumm(3.72,62,.3,16,1)+s.rau(300,1500)*(.12*np.exp(-((t-3.72)/.05)**2)+.1*s.fen(3.42,3.5,3.6,4.1))
        ende=s.plopp(3.96,900,.34,.045)+s.glas(3.965,2793.8,.08,5)
        aus.append((warm+still+rueck+husch)*vorn*.85+blasen*np.where(t<3.4,vorn,1)+pop+klang+land+ende+.35*s.hall(blasen*.7+funk+still*1.2,.3)*np.where(auf,1,vorn)+.45*s.hall(klang+pop*.35+land*.4+ende,.45))
    sichern(s,aus,"tornado",(3.392,3.4),1.1)

def cosmic():
    # .20 Stern, .38 blinzelt, .60 Welt veraendert sich, .75.. Herzschlag, 1.4-2.4 schwarzes Loch, 2.42 Zeit steht, 2.62 ein Herzschlag, 2.85 alles hinein, 3.15 Atem, 3.28-3.40 STILLE, 3.40 Urknall, 4.58 Komet im Kern, 4.65 zurueck
    s=Spur(7.2,45); t=s.t; R=s.R; aus=[]; a=s.ab(3.4); auf=t>=3.4; steht=1-s.we(2.40,2.47); still=1-s.we(3.26,3.285)
    for c in range(2):
        anf=s.plopp(.1,560,.16)+s.rau(500,2400)*.12*s.fen(.02,.07,.12,.16)+s.glas(.2,1318.5,.24,1.6)+s.glas(.38,1975.5,.12,3)+s.glas(.44,2637,.1,3)
        raum=s.flaeche((55,82.4,110,146.8),c*2.1)*(.3*s.we(.42,1.2)+.3*s.we(1.3,2.3)); unheil=s.flaeche((155.6,164.8,220,233.1,311.1),c+1,.21)*.3*s.we(.8,2.2)**1.4
        herz=sum(s.herz(z,v) for z,v in ((.86,.34),(1.18,.4),(1.5,.46),(1.8,.52),(2.08,.58),(2.32,.62)))
        fr=33+30*s.st(1.3,2.4)**2; tief=np.tanh(2.2*s.ton(fr))*s.st(1.2,2.38)**1.6*.42*(1+.3*np.sin(P2*np.cumsum(3+12*s.st(1.4,2.4))/S))
        sog=(s.rau(250,1200)*.35+s.rau(900,5200)*.4*s.st(1.7,2.4))*s.st(1.35,2.4)**1.7
        gl=sum(s.glas(z,float(R.choice([1760,2093,2637,3136,3520])),.02+.028*z,7) for z in np.sort(R.uniform(.7,2.38,30)))
        vor=(anf+raum+unheil+herz+tief+sog+gl)*steht
        zeit=s.herz(2.62,.7)+s.flaeche((880,1318.5),c)*.025*s.fen(2.45,2.6,2.8,2.95)
        hinein=(s.rau(700,6000)*.34+s.ton(300*2**(-3*s.st(2.86,3.1)))*.14)*s.st(2.84,3.09)**2*(t<3.1)
        atem=s.rau(700,3200)*.2*s.fen(3.13,3.22,3.24,3.28)+s.glas(3.12,3520,.05,2)
        bass=np.tanh(3*np.sin(P2*(29*a+96*(1-np.exp(-a*9))/9)))*np.exp(-a*1.55)*auf*1.1
        knall=(s.rau(80,1300)*np.exp(-a*4.5)*1.4+s.rau(1500,9000)*np.exp(-a*15)*.6+s.rau(28,110)*np.exp(-a*1.2)*.9)*auf
        wellen=s.rau(120,700)*auf*sum(v*np.exp(-((a-m)/.07)**2) for m,v in ((.17,.5),(.34,.35),(.52,.22)))
        chor=(s.flaeche((220,277.2,329.6,440,554.4,659.3,880),c*3+1,.5)*(1-np.exp(-a*5))*np.exp(-a*.62)*.9+s.flaeche((293.7,369.9,440,587.3,739.9,1174.7),c*2+4,.4)*.55*s.fen(4.1,4.4,4.9,6.6))*auf
        werden=sum(s.glas(z,f,.1,2.4) for z,f in zip(np.linspace(3.5,4.15,12),(554.4,659.3,880,1108.7,1318.5,1760,1108.7,1318.5,1760,2217,2637,3520)))
        fun=sum(s.glas(z,float(R.choice([1760,2217,2637,3520])),.05,4) for z in R.uniform(3.7,5.1,22)); komet=s.rau(1800,8000)*.1*s.fen(4.2,4.4,4.5,4.6)+s.glas(4.58,1760,.24,1.6)+s.glas(4.62,2637,.1,2.2)
        ende=s.glas(4.88,1318.5,.1,2.4)+s.bumm(4.9,58,.12,18,1)
        aus.append((vor+zeit+hinein+atem)*still+.4*s.hall(anf+gl+herz*.3,.5)*(1-s.we(2.45,2.75))+.25*s.hall(zeit,.4)*still+bass+knall+wellen+chor+werden+fun+komet+ende+.5*s.hall(chor*.5+werden+fun+komet+knall*.35+ende,.75))
    sichern(s,aus,"cosmic",(3.3,3.395),1.5)
if __name__=="__main__":
  for n in (sys.argv[1:] or ["overcharge","tornado","cosmic"]): {"overcharge":overcharge,"tornado":tornado,"cosmic":cosmic}[n]()
