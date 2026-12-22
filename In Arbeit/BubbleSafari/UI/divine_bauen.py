# Baut Texturen + Tonspur der DIVINE-BREATH-Animation (UI/divine/). Aufruf im Ordner UI: python divine_bauen.py [bilder|ton]
import sys, numpy as np, wave
from PIL import Image
O="divine/"; R=np.random.default_rng(77); P2=2*np.pi; WAS=sys.argv[1] if len(sys.argv)>1 else "alles"
def save(n,rgb,a):
    a=np.clip(a,0,1); h,w=a.shape; im=np.zeros((h,w,4),np.uint8)
    im[...,:3]=np.clip(rgb,0,1)*255 if np.ndim(rgb)==3 else np.array(rgb)*255
    im[...,3]=a*255; Image.fromarray(im).save(O+n+".png",optimize=True)
def netz(n): y,x=np.mgrid[0:n,0:n]; x=(x+.5)/n*2-1; y=(y+.5)/n*2-1; return x,y,np.hypot(x,y),np.arctan2(y,x)
glocke=lambda d,b: np.exp(-(d/b)**2)
F=np.array([[1,.9,.55],[1,.72,.86],[.8,.68,1],[.6,.93,1],[1,1,.86],[1,.82,.4]])           # Gold, Rosa, Violett, Cyan, Creme, Gold
def schiller(p): p=np.mod(p,1)*len(F); i=np.floor(p).astype(int)%len(F); f=(p-np.floor(p))[...,None]; f=f*f*(3-2*f); return F[i]*(1-f)+F[(i+1)%len(F)]*f
GOLD=np.array([1,.8,.32]); HELL=np.array([1,.96,.78])
def gold(a): a=np.clip(a,0,1)[...,None]; return GOLD*(1-a**2)+HELL*a**2                   # helle Linienmitte, goldener Rand
def strecke(x,y,a,b): d=np.subtract(b,a); q=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/(d@d),0,1); return np.hypot(x-a[0]-q*d[0],y-a[1]-q*d[1])
pt=lambda r,w: (r*np.cos(w),r*np.sin(w))
def stern(x,y,n,r,w0,sp=.42):                                                              # gefuellter kleiner Stern am Ursprung
    d=np.hypot(x,y); w=np.mod(np.arctan2(y,x)-w0,P2/n)-P2/n/2; k=np.abs(w)/(P2/n/2); return np.clip((r*(sp+(1-sp)*k**2.2)-d)/(.12*r),0,1)
def um(r,w,n,w0=0): q=P2/n; d=np.mod(w-w0+q/2,q)-q/2; return r*np.cos(d),r*np.sin(d)       # Muster n-mal um die Mitte wiederholen
def L(d,b): return np.maximum(glocke(d,b),.33*glocke(d,b*4))                               # Linie mit weichem Schein
def flecht(r,w,m,h,n,b): return np.maximum.reduce([L(r-(m+h*np.sin(n*w+k*P2/3)),b) for k in range(3)])
if WAS!="ton":
    # ---------- Kristallfeder: Bild oben = Kiel, unten = Spitze ----------
    H,B=512,192; yy,xx=np.mgrid[0:H,0:B]; l=(yy+.5)/H; q=(xx+.5)/B*2-1
    br=.9*np.sin(np.pi*np.clip(l,0,1)**1.25)**.62*(.35+.65*np.clip(l/.45,0,1))+.02; k=np.abs(q)/br; inn=np.clip((1-k)/.05,0,1)
    rand=glocke(1-k,.09)*(k<1.02); barb=.5+.5*np.sin(P2*(l*26-np.abs(q)*3.4)); fac=.5+.5*np.sign(q)*np.clip(np.abs(q)/.05,0,1)
    a=inn*(.26+.2*barb*k+.16*fac)+.8*rand+.28*glocke(k-.55,.05)*inn; kiel=glocke(q,.045*(1.25-l))*np.clip((.95-l)/.1,0,1); glz=glocke(np.hypot((q+.3)/.16,(l-.62)/.12),1)*.65*inn
    c=schiller(l*.9+k*.45+.05*fac)*.92+.08; c=c*(1-rand[...,None]*.55)+HELL*rand[...,None]*.55; g=np.clip(kiel+glz,0,1)[...,None]; c=c*(1-g)+HELL*g
    save("feder",c,np.clip(a+kiel+glz,0,1)*np.clip(l/.02,0,1)*np.clip((1-l)/.012,0,1))
    # ---------- Portal: drei verzierte Ringe (1024) ----------
    x,y,r,w=netz(1024)
    a=L(r-.965,.006)+L(r-.935,.003)+L(r-.72,.004)+flecht(r,w,.83,.052,14,.0045)
    u,v=um(r,w,28); a+=stern(u-.83,v,4,.03,0,.3)+np.clip((.011-np.hypot(u-.95,v*1.0))/.004,0,1)
    u,v=um(r,w,56); a+=np.clip((.008-np.hypot(u-.7,v))/.003,0,1)*.9+L(np.maximum(np.abs(u-.9)-.012,0)+np.abs(v),.0025)
    u,v=um(r,w,14,P2/28); a+=L(np.hypot(u-.735,v)-.03,.003)*(u>.72)
    save("portal1",gold(a),a*np.clip((1-r)/.02,0,1)*np.clip((r-.6)/.05,0,1))
    x,y,r,w=netz(768); a=L(r-.95,.007)+L(r-.62,.005)+.8*L(r-.9,.003)
    for j in range(12): a=np.maximum(a,L(strecke(x,y,pt(.9,j*P2/12),pt(.9,(j+5)*P2/12)),.0035)*.85*(r>.24))
    u,v=um(r,w,12); a+=L(np.hypot(u-.9,v)-.045,.004)+stern(u-.9,v,8,.03,0,.4)+stern(u-.76,v,4,.026,0,.3)
    save("portal2",gold(a),a*np.clip((1-r)/.02,0,1))
    a=L(r-.94,.008)+L(r-.42,.006)
    for j in range(2): u,v=um(r,w,16,j*P2/32); a+=L(np.hypot((u-.66)/1.9,v)-.1,.0045)*(.9 if j==0 else .5)
    u,v=um(r,w,16); a+=stern(u-.86,v,6,.03,0,.4)+np.clip((.016-np.hypot(u-.5,v))/.005,0,1); u,v=um(r,w,32); a+=L(np.maximum(np.abs(u-.36)-.04,0)+np.abs(v),.003)
    save("portal3",gold(a),a*np.clip((1-r)/.02,0,1))
    # Portalmitte: weissgoldenes Licht mit feinen Strahlen
    s=sum(g*np.sin(w*n+p) for n,g,p in ((7,.5,1),(13,.4,2),(23,.35,.4),(41,.2,5))); a=np.clip(1.15*np.exp(-(r/.34)**1.6)+.5*np.exp(-(r/.6)**2)*(.6+.4*s),0,1)*np.clip((1-r)/.3,0,1); save("mitte",np.clip(HELL*(1-.2*r[...,None])+a[...,None]*.1,0,1),a)
    # ---------- Bodensiegel, Heiligenschein, Umlaufring, Verzierung auf der Blase ----------
    x,y,r,w=netz(1024); a=L(r-.96,.006)+L(r-.9,.003)+L(r-.5,.004)+L(r-.2,.004)+flecht(r,w,.58,.035,8,.0035)
    for j in range(8): a=np.maximum(a,L(strecke(x,y,pt(.9,j*P2/8),pt(.9,(j+3)*P2/8)),.0045)*(r>.2))
    u,v=um(r,w,8); a+=L(np.hypot(u-.78,v)-.055,.004)+stern(u-.78,v,8,.042,0,.4)+L(np.hypot((u-.34)/1.8,v)-.07,.004); u,v=um(r,w,32); a+=np.clip((.01-np.hypot(u-.93,v))/.004,0,1)+stern(x,y,8,.17,0,.35)*(r<.18)/32
    save("siegel",gold(a),a*np.clip((1-r)/.02,0,1))
    x,y,r,w=netz(512); a=L(r-.93,.014)+L(r-.7,.01)+flecht(r,w,.815,.06,10,.008); u,v=um(r,w,20); a+=stern(u-.815,v,4,.045,0,.3); save("halo",gold(a),np.clip(a,0,1)*np.clip((1-r)/.03,0,1))
    x,y,r,w=netz(1024); a=L(r-.965,.005)+L(r-.86,.004)+.22*((r>.86)&(r<.965))*(.6+.4*np.sin(w*3)); u,v=um(r,w,36); a+=stern(u-.912,v,4,.032,0,.3); u,v=um(r,w,36,P2/72); a+=np.clip((.011-np.hypot(u-.912,v))/.004,0,1); save("umlauf",gold(a),np.clip(a,0,1)*np.clip((1-r)/.02,0,1))
    for n,seed in (("zier1",0),("zier2",1)):                                                # Ranken auf einer Kugel gezeichnet
        x,y,r,w=netz(768); z=np.sqrt(np.clip(1-r**2,1e-4,1)); lon=np.arctan2(x,z); lat=np.arcsin(np.clip(y,-1,1)); a=0*r; bb=.012/np.maximum(z,.35)**.5
        for m in ((-.62,0,.62) if seed==0 else (-.95,-.3,.34,.96)):
            for k in (0,1): a=np.maximum(a,L(lat-(m+.13*np.sin(lon*6+k*np.pi+seed)),bb*.8))
            q=np.pi/6; u=np.mod(lon+seed*.2+q/2,q)-q/2; a=np.maximum(a,stern(u*np.cos(lat),lat-m,8 if seed else 4,.075,0,.35)); a=np.maximum(a,.8*L(np.hypot(u*np.cos(lat),lat-m)-.1,bb*.6))
        save(n,gold(a),np.clip(a,0,1)*np.clip((1-r)/.02,0,1)*.95)
    # ---------- Goldblase, Stern, Lichtsaeule, Goldband ----------
    x,y,r,w=netz(256); x*=1.06; y*=1.06; r=np.hypot(x,y); w=np.arctan2(y,x); al=(.16*np.clip(r*1.6,0,1)**2+.95*np.clip(r,0,1)**5)*np.clip((1-r)/.035,0,1); c=schiller(.2*np.sin(2*w)+.35*r**2+.12*np.sin(4*y+3*x)+.05)*.45+GOLD*.6
    h=np.clip(glocke(np.hypot((x+.36)*.8+(y+.4)*.5,(y+.4)*.95-(x+.36)*.45),.18)+.7*glocke(r-.72,.05)*np.clip(1-(np.abs(np.angle(np.exp(1j*(w-.8))))/.6)**2,0,1),0,1); A=al+h*(1-al); save("goldmini",(c*(al*(1-h))[...,None]+h[...,None])/np.maximum(A,1e-4)[...,None],A)
    x,y,r,w=netz(256); d=np.abs(x)**.5+np.abs(y)**.5; X,Y=(x+y)/2**.5,(x-y)/2**.5; e=np.abs(X*1.9)**.5+np.abs(Y*1.9)**.5; a=np.clip((1-d)*2.6,0,1)**1.3+.7*np.clip((1-e)*2.6,0,1)**1.3+.9*np.exp(-(r/.16)**2)+.22*np.exp(-(r/.4)**2); a*=np.clip((1-r)/.1,0,1); save("stern",gold(a**.5)*.5+.5*HELL,a)
    H,B=512,256; yy,xx=np.mgrid[0:H,0:B]; l=(yy+.5)/H; q=(xx+.5)/B*2-1; s=np.zeros(B)
    for i in range(18): s+=R.uniform(.2,1)*glocke(q[0]-R.uniform(-.75,.75),R.uniform(.015,.09))
    a=(.55*np.exp(-(q/.5)**2)+.4*np.exp(-(q/.2)**2)+.16*s*np.exp(-(q/.55)**2))*np.clip((1-np.abs(q))/.3,0,1)*np.clip(l/.06,0,1)*np.clip((1-l)/.1,0,1); save("saeule",HELL*np.ones((H,B,1)),a*.9)
    f=np.zeros((H,B))
    for i in range(15): f+=R.uniform(.35,1)*glocke(q-R.uniform(-.7,.7)-.07*np.sin(P2*(l*R.integers(1,3)+R.random())),R.uniform(.012,.05))*(.55+.45*np.sin(P2*(l*R.integers(1,4)+R.random())))
    save("goldband",schiller(l+q*.3)*.35+GOLD*.65+.05,np.clip(1-np.abs(q)**2,0,1)*(.16+.75*np.clip(f,0,1.2)))
    LI=["feder","portal1","portal2","portal3","mitte","siegel","halo","umlauf","zier1","zier2","goldmini","stern","saeule","goldband"]; V=Image.new("RGBA",(7*300,600),(70,100,130,255))
    for i,n in enumerate(LI):
        im=Image.open(O+n+".png"); im.thumbnail((290,290)); V.alpha_composite(im,(i%7*300,i//7*300))
    V.convert("RGB").save(O+"divine_vorschau.png")
if WAS!="bilder":
    # ---------- Ton: 0.12 Glocke, .5 Platzen, .6 Portal, .9 Chor, 1.4 Erhebung, 2.2/2.85 Fluegel, 3.15 Atem, 3.85 Stille, 4.0/4.27/4.55 Impulse, 4.8 Zerfall, 5.85 Schulterblase ----------
    S=44100; D=8.0; N=int(D*S); t=np.arange(N)/S; st=lambda a,b: np.clip((t-a)/(b-a),0,1); we=lambda x: x*x*(3-2*x)
    def filt(s,lo,hi): f=np.fft.rfftfreq(len(s),1/S); return np.fft.irfft(np.fft.rfft(s)*(1/(1+(lo/np.maximum(f,1))**4))*(1/(1+(f/hi)**4)),len(s))
    def glas(t0,f,v,ab=3): a=np.maximum(t-t0,0); return (t>=t0)*v*(1-np.exp(-a*1200))*sum(g*np.sin(P2*f*m*a)*np.exp(-a*ab*d) for m,g,d in ((1,1,1),(2.0,.4,1.6),(2.76,.3,2.4),(5.4,.14,4.5)))
    def pop(t0,f,v,la): a=np.maximum(t-t0,0); return (t>=t0)*v*np.sin(P2*np.cumsum(f*(1+1.6*(1-np.exp(-a/la*1.6))))/S)*np.exp(-a/la*1.5)*(1-np.exp(-a*1500))
    def bumm(t0,f,v,ab): a=np.maximum(t-t0,0); return (t>=t0)*v*np.tanh(2.2*np.sin(P2*np.cumsum(f+f*3.2*np.exp(-a*24))/S))*np.exp(-a*ab)*(1-np.exp(-a*700))
    FO=((800,130,1),(1200,170,.6),(2850,260,.22),(3700,320,.12)); m2f=lambda m: 440*2**((m-69)/12)
    def chor(noten,h,c,hell=1):                                                              # "Aah"-Chor: mehrere leicht verstimmte Stimmen mit Vibrato
        s=np.zeros(N)
        for m in noten:
            for v in range(4):
                f=m2f(m)*2**((R.normal(0,7))/1200); ph=np.cumsum(f*(1+.0045*np.sin(P2*R.uniform(4.6,5.8)*t+R.uniform(0,6))*st(.9,1.8)))/S; pan=.5+.5*np.sin(v*1.9+m+c*np.pi)*.7
                for k in range(1,int(min(22,5200/f))+1): s+=pan*(sum(g*np.exp(-((f*k-F0)/B0)**2) for F0,B0,g in FO)*hell+.16/k)*k**-.45*np.sin(P2*(ph*k)+R.uniform(0,6))
        return s/np.sqrt(len(noten)*4)*h
    aus=[]
    for c in range(2):
        rs=R.normal(0,1,N); lu=filt(rs,250,1800); lu/=np.abs(lu).max(); hoch=filt(rs,2500,9000); hoch/=np.abs(hoch).max(); tief=filt(rs,30,160); tief/=np.abs(tief).max()
        ein=lambda a,b,d,e: we(st(a,b))*(1-we(st(d,e))); vor=1-.93*we(st(3.82,3.9))*(t<4.0)       # kurzer Atemstillstand vor dem ersten Impuls
        ch=chor((50,57,62,66),ein(.8,1.7,2.15,2.5)*.5,c,.7)+chor((47,54,62,66,71),ein(2.05,2.6,3.05,3.35)*.75,c)+chor((45,57,64,69,73),ein(2.95,3.75,3.84,3.95)*.95,c)
        ch+=chor((43,55,62,67,71),ein(3.98,4.03,4.24,4.36)*.8,c)+chor((45,57,64,69,73,76),ein(4.24,4.3,4.5,4.6)*.95,c)+chor((38,50,57,62,66,69,74,78,81),ein(4.53,4.6,4.95,6.9)*1.45,c)
        ch/=3.6
        glock=glas(.12,2349,.42,2.2)+glas(.13,1174.7,.16,2)+glas(.5,2960,.26,3)+sum(glas(.52+i*.035,f,.11,4) for i,f in enumerate((1760,2349,2960,3520,4699)))+glas(5.82,2793.8,.3,2.4)+glas(5.83,1396.9,.12,2)
        wind=lu*(.32*ein(.6,1.3,1.4,2.4)+.5*glocke(t-2.72,.24)+.8*glocke(t-2.88,.1)+.45*ein(3.15,3.75,3.78,3.88)+.75*glocke(t-4.1,.12)+.3*ein(4.6,4.7,4.8,6))
        flirr=hoch*(.05*ein(.8,1.6,3.8,3.9)+.14*ein(3.2,3.8,3.8,3.9)+.16*np.exp(-np.maximum(t-4.57,0)*1.6)*(t>4.57))
        steig=sum(np.sin(P2*np.cumsum(f*2**(st(3.1,3.85)*1.0))/S+c+i) for i,f in enumerate((220,277.2,329.6)))/3*st(3.1,3.82)**2*(1-we(st(3.82,3.88)))*.2
        fluegel=bumm(2.86,42,.95,2.6)+tief*np.exp(-np.maximum(t-2.86,0)*2)*(t>2.86)*.7+sum(glas(2.88+i*.03,m2f(m),.1,1.6) for i,m in enumerate((62,66,71,74,78)))
        harfe=sum(glas(q,m2f(m),.07,3.4) for q,m in zip(np.linspace(1.4,2.2,11),(62,66,69,74,78,81,86,90,93,98,102)))+sum(glas(2.25+i*.045,m2f(m),.06,4) for i,m in enumerate((71,74,78,83,86,90,95,98,102)))
        imp=pop(4.0,300,.55,.1)+bumm(4.0,58,.6,6)+pop(4.27,360,.62,.11)+bumm(4.27,52,.72,5)+pop(4.55,210,.95,.17)+pop(4.56,430,.5,.09)+bumm(4.55,36,1.25,1.9)+tief*np.exp(-np.maximum(t-4.55,0)*2.4)*(t>4.55)*.9+lu*np.exp(-np.maximum(t-4.55,0)*9)*(t>4.55)*.5
        kl=sum(glas(4.02+i*.02,m2f(m),.1,3) for i,m in enumerate((67,71,74)))+sum(glas(4.29+i*.02,m2f(m),.11,3) for i,m in enumerate((69,73,76,81)))+sum(glas(4.57+i*.03,m2f(m),.15,1.5) for i,m in enumerate((74,78,81,86,90,93,98)))
        R2=np.random.default_rng(5+c); zer=sum(glas(q,m2f(R2.choice((86,90,93,95,98,102,105))),.05,6)+pop(q,R2.uniform(700,1500),.07,.03) for q in np.sort(R2.uniform(4.85,5.75,26)))+sum(glas(q,m2f(R2.choice((86,90,93,98))),.03,6) for q in R2.uniform(.9,3.8,22))
        sub=np.sin(P2*np.cumsum(36.7+18*st(1.4,3.85))/S)*(.3*ein(.7,2.2,3.82,3.9))
        trocken=ch+glock+(wind+flirr+steig+sub)*vor+fluegel+harfe+imp+kl+zer
        hw=int(2.6*S); h=filt(R.normal(0,1,hw)*np.exp(-np.arange(hw)/(.62*S)),300,6500); LL=2**19; hall=lambda s: np.fft.irfft(np.fft.rfft(s,LL)*np.fft.rfft(h,LL),LL)[:N]/np.sqrt((h**2).sum())
        aus.append(trocken+.45*hall(ch+glock*1.2+harfe*1.3+kl+zer+fluegel*.25+imp*.2)*(1-.8*we(st(3.8,3.88))*(t<4.0)))
    s=np.array(aus); s=np.tanh(s*.85); s/=np.abs(s).max(); s*=.93*np.clip((D-t)/1.3,0,1)
    with wave.open(O+"divine.wav","wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((s.T*32767).astype("<i2").tobytes())
    print("Pegel je 0.2 s:",[round(float(np.sqrt((s[0][int(k*.2*S):int((k*.2+.2)*S)]**2).mean())),2) for k in range(40)])
