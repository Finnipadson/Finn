# Flugtoene fuer FlugTon.lua. Aufruf: python flugton.py -> flug/schleifen.wav (5 nahtlose Schleifen) und flug/einzel.wav (kurze Toene).
# Schleifen: Reihenfolge normal, overcharge, tornado, cosmic, divine; je 9 s = 0.5 s Rand + 8 s Schleife + 0.5 s Rand. Einzeltoene: je 2.5 s. Zeitfenster gleich wie in FlugTon.lua!
# Nahtlos, weil alles auf 8 s periodisch ist: Rauschen wird im Kreis gefiltert, Toene haben ganze Schwingungszahlen, einzelne Klaenge laufen hinten wieder vorn hinein.
import sys; sys.argv=sys.argv[:1]+["-"]
import numpy as np, wave, re, pathlib
quelle=pathlib.Path(__file__).with_name("spezialton.py").read_text(encoding="utf-8")
exec(quelle[:quelle.index("def sichern")])   # nur die Werkzeug-Klasse Spur
L=8
def kreis(dauer,fn):  # Klang laenger als die Schleife, Rest vorn dazulegen
    lang=Spur(dauer,int(fn.__code__.co_firstlineno)); x=fn(lang); n=L*S; y=np.zeros(n)
    for k in range(0,len(x),n): t=x[k:k+n]; y[:len(t)]+=t
    return y
def p(f): return round(f*L)/L
def sin(s,f,ph=0): return np.sin(P2*p(f)*s.t+ph)
def schwebe(s,n,ph,tief=.5): return 1-tief+tief*np.sin(P2*n/L*s.t+ph)
def schleifen():
    raus=[]
    def fertig(l,r,pegel):
        x=np.array([l,r]); x=np.tanh(x/np.sqrt((x**2).mean())*pegel); h=S//2; raus.append(np.concatenate([x[:,-h:],x,x[:,:h]],1))
    # normal: weiche Luft, leiser Glasschimmer, kleine Pops
    s=Spur(L,3); R=s.R
    pop=kreis(9,lambda q: sum(q.plopp(z,f,.05,.03) for z,f in zip(R.uniform(.1,7.9,11),R.uniform(700,1600,11))))
    luft=[s.rau(250,1300)*schwebe(s,3,c*1.4,.35)+.3*s.rau(1800,6000)*schwebe(s,5,c+1,.5) for c in (0,1)]
    schim=[sum(sin(s,f,c+i)*schwebe(s,2+i,i*2+c,.5) for i,f in enumerate((523.3,659.3,784,1046.5)))*.018 for c in (0,1)]
    fertig(luft[0]*.35+schim[0]+pop,luft[1]*.35+schim[1]+pop*.7,.16)
    # overcharge: Knistern, pulsierendes Brummen, kurze Entladungen
    s=Spur(L,5); R=s.R
    kn=s.knistern(90*(1+.8*np.sin(P2*7/L*s.t))); zp=kreis(9,lambda q: sum(q.zapp(z,.3,.05,f) for z,f in zip(np.sort(R.uniform(.2,7.8,13)),R.uniform(1500,3200,13))))
    br=np.tanh((sin(s,58)+.6*sin(s,116,.4)+.4*np.sign(sin(s,58,.2))+.3*sin(s,174.5))*1.4)*(.65+.35*np.sin(P2*6*s.t)); br=s.filt(br,40,1400)
    surr=s.filt(np.sign(sin(s,233)),400,4000)*.05*schwebe(s,20,0,.6)
    fertig(br*.3+kn*.35+zp+surr,br*.3+np.roll(kn,S//3)*.35+zp*.7+surr,.19)
    # tornado: kreisender Wind, Pfeifen, viele kleine Blasen
    s=Spur(L,7); R=s.R
    bl=[kreis(9,lambda q: sum(q.plopp(z,f,.055,.032) for z,f in zip(R.uniform(.05,7.95,34),R.uniform(500,1700,34)))) for _ in (0,1)]
    dreh=lambda c,n: .55+.45*np.sin(P2*n/L*s.t+c*np.pi)
    w=[s.rau(200,900)*dreh(c,18)*.5+s.rau(700,3200)*dreh(c,18)**2*.45+s.rau(60,220)*.25 for c in (0,1)]
    pf=[s.filt(s.rau(900,1500)*dreh(c,18),1000,1350)*.12*schwebe(s,3,c*2,.7) for c in (0,1)]
    fertig(w[0]+bl[0]+pf[0],w[1]+bl[1]+pf[1],.19)
    # cosmic: tiefer Raum, ferne Glocken, Sternimpulse
    s=Spur(L,9); R=s.R
    gl=[kreis(14,lambda q: sum(q.glas(z,f,.05,1.6) for z,f in zip(R.uniform(0,7.9,9),R.choice([880,1108.7,1318.5,1760,2217,2637],9)))) for _ in (0,1)]
    fl=[sum(sin(s,f*(1+d),i*1.7+c*2+d*900)*schwebe(s,1+i%4,i+c*1.5,.45)/(1+.25*i) for i,f in enumerate((55,82.4,110,164.8,220,277.2,329.6)) for d in (-.003,.003))/9 for c in (0,1)]
    fertig(fl[0]+s.rau(80,500)*.12+gl[0],fl[1]+s.rau(80,500)*.12+gl[1],.18)
    # divine: leiser Chor, goldene Glocken
    s=Spur(L,11); R=s.R
    form=lambda x: s.filt(x,350,1100)+.35*s.filt(x,2200,3200)
    ch=[form(sum(sum(np.sin(m*(P2*p(f*(1+d))*s.t+.5*np.sin(P2*p(5.1+.3*i)*s.t+i)*.5)+i+c+m)/m for m in range(1,7))*schwebe(s,1+i%3,i*2+c,.3) for i,f in enumerate((261.6,329.6,392,523.3,659.3)) for d in (-.004,.002,.005)))/14 for c in (0,1)]
    gl=[kreis(14,lambda q: sum(q.glas(z,f,.045,1.5) for z,f in zip(R.uniform(0,7.9,7),R.choice([1046.5,1318.5,1568,2093,2637],7)))) for _ in (0,1)]
    luft=s.rau(3000,9000)*.02
    fertig(ch[0]+gl[0]+luft,ch[1]+gl[1]+luft,.17)
    return np.concatenate(raus,1)
def einzel():
    D=2.5; raus=[]
    def slot(fn,pegel):
        s=Spur(D,50+len(raus)); x=np.array([fn(s,0),fn(s,1)]) if fn.__code__.co_argcount==2 else np.array([fn(s)]*2)
        x=x/np.abs(x).max()*pegel*np.clip((D-.15-s.t)/.25,0,1); raus.append(x)
    e=lambda s,t0,ab: (s.t>=t0)*np.exp(-s.ab(t0)*ab)
    slot(lambda s: s.plopp(.01,420,.9,.075)+.35*s.plopp(.055,760,.6,.04)+.12*s.rau(900,5000)*e(s,.01,45),.8)                       # plopp
    slot(lambda s: s.bumm(.01,85,.6,12,1.2)+.5*s.rau(300,3000)*e(s,.01,9)+sum(s.plopp(z,f,.2,.04) for z,f in ((.08,520),(.14,680),(.22,600),(.33,820))),.8) # landen
    slot(lambda s: .9*s.rau(1500,9000)*e(s,.01,40)+s.plopp(.01,900,.8,.03)+sum(s.glas(.02+.03*i,f,.06,7) for i,f in enumerate((1568,2093,2637))),.75)  # platzen
    slot(lambda s: s.zapp(.01,.8,.06,3000)+s.zapp(.07,.5,.04,2200)+.2*s.knistern(120*e(s,.01,6)),.75)                              # blitz
    slot(lambda s: s.bumm(.01,60,.7,9,2.6)+s.zapp(.01,.45,.09,1800)+.5*s.rau(500,5000)*e(s,.01,7),.85)                            # stoss
    slot(lambda s: s.bumm(.01,48,.9,6,3)+.6*s.rau(200,4000)*e(s,.01,8),.85)                                                      # knall
    slot(lambda s,c: s.rau(400,3500)*np.exp(-((s.t-.12)/.09)**2)*.6+s.plopp(.1,360,.6,.09)+sum(s.glas(.12+.035*i,f,.1,3) for i,f in enumerate((523.3,784,1046.5,1318.5)))*(1-.3*c),.75) # ring
    slot(lambda s: s.plopp(.01,300,.6,.09)+s.plopp(.12,520,.5,.05),.7)                                                             # blub
    slot(lambda s,c: s.rau(300,3000)*s.st(0,.1)**2*e(s,.1,9)*.4+s.bumm(.1,42,.8,4,1.8)+s.flaeche((440,554.4,659.3,880),c*2)*s.we(.08,.2)*np.exp(-s.t*2.4)*.7+sum(s.glas(.12+.04*i,f,.1,2.5) for i,f in enumerate((880,1318.5,1760,2637))),.8) # nova
    slot(lambda s,c: s.rau(2500,9000)*s.we(0,.12)*np.exp(-s.t*4)*.4+s.ton(2600-900*s.st(0,.6))*np.exp(-s.t*6)*.12+s.glas(.05,2637,.12,3),.6) # schnuppe
    slot(lambda s,c: s.rau(120,900)*(np.exp(-((s.t-.2)/.1)**2)+.35*np.exp(-((s.t-.5)/.16)**2))+.15*s.rau(1500,5000)*np.exp(-((s.t-.22)/.08)**2),.7) # schlag
    slot(lambda s,c: sum(s.glas(.01+.05*i,f,v,1.3) for i,(f,v) in enumerate(((523.3,.4),(784,.25),(1046.5,.25),(1568,.15),(2093,.1))))+s.flaeche((523.3,659.3,784,1046.5),c*2)*s.we(0,.25)*np.exp(-s.t*1.6)*.35,.8) # glocke
    slot(lambda s: s.plopp(.01,1000,.7,.028)+.2*s.rau(3000,9000)*e(s,.01,80),.6)                                                    # pop
    slot(lambda s: s.zapp(.01,.8,.05,2600)+s.bumm(.01,120,.3,20,2)+.3*s.knistern(160*e(s,.02,7)),.75)                              # reissen
    return np.concatenate(raus,1)
for name,x in (("schleifen",schleifen()),("einzel",einzel())):
    with wave.open(f"flug/{name}.wav","wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((np.clip(x,-1,1).T*32767).astype("<i2").tobytes())
    print(name,round(x.shape[1]/S,2),"s, Spitze",round(float(np.abs(x).max()),2))
    if name=="schleifen":
        for i in range(5):
            a=int((i*9+.5)*S); b=a+8*S; print(i,"Pegel",round(float(np.sqrt((x[:,a:b]**2).mean())),3),"Naht",round(float(np.abs(x[:,a]-x[:,b]).max()),6))
