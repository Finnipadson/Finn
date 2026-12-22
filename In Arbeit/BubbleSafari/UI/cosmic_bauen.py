# Baut Texturen + Tonspur der COSMIC-BUBBLE-Animation (UI/cosmic/). Aufruf im Ordner UI: python cosmic_bauen.py
import numpy as np, wave
from PIL import Image, ImageDraw, ImageFilter
O="cosmic/"; R=np.random.default_rng(11); P2=2*np.pi
def save(n,rgb,a):
    a=np.clip(a,0,1); h,w=a.shape; im=np.zeros((h,w,4),np.uint8)
    im[...,:3]=(np.clip(rgb,0,1)*255) if np.ndim(rgb)==3 else np.array(rgb)*255
    im[...,3]=a*255; Image.fromarray(im).save(O+n+".png",optimize=True)
def netz(n):
    y,x=np.mgrid[0:n,0:n]; x=(x+.5)/n*2-1; y=(y+.5)/n*2-1; return x,y,np.hypot(x,y),np.arctan2(y,x)
def wolke(n,okt=5,start=3):   # weiches Rauschen 0..1
    s=np.zeros((n,n)); g=1
    for i in range(okt):
        k=start*2**i; q=Image.fromarray(R.random((k+3,k+3)).astype(np.float32)).resize((n,n),Image.BICUBIC); s+=np.asarray(q)*g; g*=.55
    s-=s.min(); return s/s.max()
def punkte(n,liste):          # liste: x,y,radius(px),staerke,farbe -> rgb*a Summe
    b=np.zeros((n,n,4))
    for px,py,r,k,f in liste:
        w=int(r*5)+2; x0,x1,y0,y1=max(0,int(px)-w),min(n,int(px)+w+1),max(0,int(py)-w),min(n,int(py)+w+1)
        if x0>=x1 or y0>=y1: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]; d=np.hypot(xx-px,yy-py); a=k*(np.exp(-(d/r)**2)+.25*np.exp(-(d/(r*2.4))**2))
        b[y0:y1,x0:x1,:3]+=a[...,None]*np.array(f); b[y0:y1,x0:x1,3]+=a
    return b
def spar(b): a=b[...,3]; return b[...,:3]/np.maximum(a,1e-4)[...,None],a
W=(1,1,1); GOLD=np.array([1,.86,.55]); ROSA=np.array([1,.45,.85]); VIOL=np.array([.62,.35,1]); BLAU=np.array([.35,.62,1]); WEISS=np.array([1,.97,.92])
# ---------- Galaxie: drei Bilder, die auf verschiedenen Hoehen liegen ----------
N=1024; x,y,r,w=netz(N); ARME=3
def spirale(breite,versatz=0,wind=4.3): # Naehe zu einem Arm, logarithmische Spirale
    ph=ARME*(w+versatz-wind*np.log(np.maximum(r,.02)+.12)); return np.exp((np.cos(ph)-1)/breite)
rausch=wolke(N,6,4); r2=wolke(N,6,6)
huelle=np.clip((1-r)*3.2,0,1)*np.clip(r/.1,0,1)
arm=(.75*spirale(.2)+.6*spirale(.75))*(.35+1.1*rausch)*huelle*np.exp(-r*.7)
staub=np.clip(spirale(.06,.17)*r2*1.5,0,.8)*huelle      # dunkle Staubbahnen neben den Armen
def verlauf(r):
    k=np.clip(r,0,1)[...,None]; a=GOLD+(ROSA-GOLD)*np.clip(k/.33,0,1); b=ROSA+(VIOL-ROSA)*np.clip((k-.33)/.25,0,1); c=VIOL+(BLAU-VIOL)*np.clip((k-.58)/.3,0,1)
    return np.where(k<.33,a,np.where(k<.58,b,c))
kern=np.exp(-(r/.13)**2)+.5*np.exp(-(r/.27)**2)
fa=verlauf(r+.12*(rausch-.5)); al=arm*1.25*(1-staub)+kern
save("gal_arme",(fa*(arm*1.25*(1-staub))[...,None]+(WEISS*.6+GOLD*.4)*kern[...,None])/np.maximum(al,1e-4)[...,None],al)
neb=spirale(.7,-.12)*np.clip(rausch*1.7-.45,0,1)*np.clip((1-r)*2.4,0,1)*np.clip(r/.2,0,1); m=np.clip(r2*2.2-.6,0,1)[...,None]
save("gal_nebel",VIOL*m+BLAU*(1-m)+.1,neb*.95)
l=[]
for i in range(1500):   # Sterne haeufen sich auf den Armen
    q=R.beta(1.4,1.9)*.95+.04; a=(R.integers(0,ARME)*P2/ARME+4.3*np.log(q+.12)+R.normal(0,.2+.1*(R.random()<.3)))if R.random()<.8 else R.uniform(0,P2)
    f=[WEISS,BLAU*.5+.5,GOLD,ROSA*.4+.6][R.integers(0,4)]; g=R.random()**7
    l.append(((q*np.cos(a)+1)*N/2,(q*np.sin(a)+1)*N/2,1.1+3.6*g,.55+.6*g,f))
save("gal_sterne",*spar(punkte(N,l)))
# Dunkler Weltraum hinter der Galaxie (Rand bleibt durchsichtig)
x,y,r,w=netz(256); save("tiefe",W,.8*np.clip((1-r)/.38,0,1)**1.2)
# Stern mit Strahlenkreuz
s=np.exp(-(r/.09)**2)+.4*np.exp(-(r/.25)**2)
for a in (0,np.pi/2): u,v=x*np.cos(a)+y*np.sin(a),-x*np.sin(a)+y*np.cos(a); s+=.9*np.exp(-(v/.022)**2)*np.clip(1-np.abs(u),0,1)**3
save("stern",W,s*np.clip((1-r)*4,0,1))
# Nebelwolke
x,y,r,w=netz(256); save("nebel",W,np.clip(wolke(256,5,3)*1.7-.42,0,1)*np.clip(1-r,0,1)**1.1)
# Glutring um den dunklen Kern
x,y,r,w=netz(512); st=np.asarray(Image.fromarray(R.random((64,40)).astype(np.float32)).resize((400,512),Image.BICUBIC)); st=np.concatenate([st,st[:,:112]],1)
wi=((w/P2+.5)*360+r*150)%360; ri=(np.clip(r,0,.999)*160).astype(int); str_=wolke(512,6,10)
bahn=np.clip((r-.36)/.05,0,1)*np.clip((1-r)/.6,0,1)**1.7*(.65+.35*np.sin(w*2-9*r)+.35*np.sin(w*5-17*r))
ring=np.exp(-((r-.42)/.03)**2)*1.1; a=np.clip(bahn*(.5+.9*str_),0,1)+ring
k=np.clip((r-.42)/.35,0,1)[...,None]; save("glutring",(1-k)*np.array([1,.93,1])+k*np.array([.68,.3,1]),a)
# Planetenring (Saturn) und Sternenstaubring um die Blase
x,y,r,w=netz(256); z=(r-.55)/.42; save("saturn",W,((z>0)&(z<1))*(.45+.4*np.sin(z*19)+.25*np.sin(z*43))*np.clip(np.minimum(z,1-z)*12,0,1)*(np.abs(z-.62)>.04))
def staubring(n,anz,b,gr,seed):
    l=[]
    for i in range(anz):
        a=R.uniform(0,P2); q=.86+R.normal(0,b); 
        if q>.97: continue
        g=R.random()**5; f=[WEISS,BLAU*.4+.6,VIOL*.6+.4,ROSA*.5+.5,GOLD][R.integers(0,5)]; l.append(((q*np.cos(a)+1)*n/2,(q*np.sin(a)+1)*n/2,gr*(1+2.4*g),.5+.6*g,f))
    return spar(punkte(n,l))
save("staub_a",*staubring(1024,1500,.035,1.2,1)); save("staub_b",*staubring(1024,420,.05,2,2))
# ---------- Sternenkarte: drei Ringe, die sich gegeneinander drehen ----------
def karte(fn):
    z=Image.new("L",(2048,2048)); fn(ImageDraw.Draw(z)); z=z.resize((1024,1024),Image.LANCZOS); a=np.asarray(z,float)/255
    return np.clip(a+.7*np.asarray(z.filter(ImageFilter.GaussianBlur(4)),float)/255+.5*np.asarray(z.filter(ImageFilter.GaussianBlur(11)),float)/255,0,1)
def kreis(d,q,b,a=255): d.ellipse([1024-q,1024-q,1024+q,1024+q],outline=a,width=b)
def pol(q,a): return (1024+q*np.cos(a),1024+q*np.sin(a))
def sternchen(d,p,g,z=4,a=255):
    d.polygon([(p[0]+(g if i%2==0 else g*.28)*np.cos(i*np.pi/z),p[1]+(g if i%2==0 else g*.28)*np.sin(i*np.pi/z)) for i in range(2*z)],fill=a)
def aussen(d):
    kreis(d,960,7); kreis(d,880,4)
    for i in range(120): a=i/120*P2; d.line([pol(960,a),pol(960-(52 if i%10==0 else 26),a)],fill=230,width=6 if i%10==0 else 3)
    for i in range(12): sternchen(d,pol(840,(i+.5)/12*P2),30 if i%3==0 else 17)
def bilder(d):
    kreis(d,770,3,200)
    for s in range(7):      # Sternbilder: verbundene Punkte in je einem Sektor
        a0=s/7*P2; n=R.integers(4,7); p=[pol(R.uniform(500,740),a0+.1+(i+R.uniform(0,.6))/n*.72) for i in range(n)]
        d.line(p,fill=190,width=4)
        if n>4: d.line([p[1],p[3]],fill=150,width=3)
        for i,q in enumerate(p): sternchen(d,q,26 if i==1 else 15)
    for i in range(70): q=pol(R.uniform(470,760),R.uniform(0,P2)); d.ellipse([q[0]-4,q[1]-4,q[0]+4,q[1]+4],fill=190)
def innen(d):
    kreis(d,440,6); kreis(d,405,3); kreis(d,210,4)
    for i in range(8): a=i/8*P2; d.line([pol(210,a),pol(405,a)],fill=150,width=3); sternchen(d,pol(405,a),24)
    q=[pol(395,i*3/8*P2) for i in range(9)]; d.line(q,fill=200,width=4)
    for i in range(5): a=i/5*P2; p=pol(310,a+.2); d.ellipse([p[0]-14,p[1]-14,p[0]+14,p[1]+14],outline=255,width=4)
for n,f in (("karte_a",aussen),("karte_b",bilder),("karte_c",innen)): save(n,W,karte(f))
# ---------- Ton: eine Spur. 0.22 Lichtpunkt, 0.55 Einatmen, 1.25 Sog, 2.10 alles hinein, 2.34-2.50 STILLE, 2.50 Urknall, 4.36 letzter Stern ----------
S=44100; N=int(6.2*S); t=np.arange(N)/S
def filt(sig,lo,hi):
    F=np.fft.rfft(sig); f=np.fft.rfftfreq(len(sig),1/S); return np.fft.irfft(F*(1/(1+(lo/np.maximum(f,1))**4))*(1/(1+(f/hi)**4)),len(sig))
def st(a,b): return np.clip((t-a)/(b-a),0,1)
def glas(t0,f,v,ab=2.2):  # glasklarer Ton
    a=np.maximum(t-t0,0); return (t>=t0)*v*(1-np.exp(-a*900))*sum(g*np.sin(P2*f*m*a)*np.exp(-a*ab*d) for m,g,d in ((1,1,1),(2.0,.35,1.7),(2.76,.3,2.6),(5.4,.16,5)))
def flaeche(fs,seed,lfo=.3):
    s=np.zeros(N)
    for i,f in enumerate(fs):
        for v in (-.4,.35): s+=np.sin(P2*f*(1+v*.004)*t+i*1.7+seed+.6*np.sin(P2*lfo*t+i))*(1/(1+i*.35))
    return s/len(fs)
rs=R.normal(0,1,N); aus=[]
bis=(1-st(2.27,2.34))
for c in range(2):
    v=glas(.22,1318.5,.5,1.5)+glas(.40,1975.5,.13,3)+glas(.47,2637,.1,3)
    pad=flaeche([55,82.4,110,164.8,220,246.9],c*2.1)*st(.5,2.2)**1.3*.55
    fr=36+44*st(1.0,2.27)**2; tief=np.tanh(2.2*np.sin(P2*np.cumsum(fr)/S))*st(.8,2.25)**1.8*.62*(1+.25*np.sin(P2*np.cumsum(3+13*st(1.2,2.27))/S))
    wind=filt(np.roll(rs,c*911),250,1100)*st(.6,1.6)*(1-st(1.5,2.2))+filt(np.roll(rs,c*911),900,5200)*st(1.3,2.27)**2; wind=wind/np.abs(wind).max()*.5
    gl=sum(glas(q,R.choice([1760,2093,2637,3136,3520]),.05+.05*(q-1.2),7) for q in np.sort(R.uniform(1.25,2.25,26)))
    vor=(v+pad+tief+wind+gl)*bis
    a=np.maximum(t-2.5,0); an=t>=2.5
    bass=np.tanh(3*np.sin(P2*(31*a+88*(1-np.exp(-a*10))/10))*np.exp(-a*1.9))*an
    knall=(filt(np.roll(rs,c*1300),100,1300)*np.exp(-a*6)*2+filt(np.roll(rs,c*1300),1500,9000)*np.exp(-a*18)*.5)*an
    chor=flaeche([220,277.2,329.6,440,554.4,659.3,880],c*3+1,.5)*(1-np.exp(-a*7))*np.exp(-a*.95)*an*.75
    fun=sum(glas(q,R.choice([1108.7,1318.5,1760,2217,2637,3520]),.13*np.exp(-(q-2.5)*.9),4) for q in np.sort(2.55+R.exponential(.55,34)) if q<4.3)
    ende=glas(4.36,1760,.34,1.7)+glas(4.42,2637,.13,2.2)
    h=R.normal(0,1,int(1.9*S))*np.exp(-np.arange(int(1.9*S))/(.42*S)); h=filt(h,300,6500); L=2**19
    def hall(s): q=np.fft.irfft(np.fft.rfft(s,L)*np.fft.rfft(h,L),L)[:N]; return q/np.sqrt((h**2).sum())
    s=(vor+.4*hall(v+gl)*bis)+(1.0*bass+knall+chor+fun+ende)+.45*hall(chor*.5+fun+ende+knall*.35)
    aus.append(s)
s=np.array(aus); s=np.tanh(s*.95); s/=np.abs(s).max(); s*=.92*np.clip((6.2-t)/1.1,0,1)
with wave.open(O+"cosmic.wav","wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((s.T*32767).astype("<i2").tobytes())
print("Pegel je 0.2 s:",[round(float(np.sqrt((s[0][int(k*.2*S):int((k*.2+.2)*S)]**2).mean())),2) for k in range(30)],"Stille",float(np.sqrt((s[0][int(2.36*S):int(2.49*S)]**2).mean())))
# Vorschau
L_=["gal_arme","gal_nebel","gal_sterne","glutring","stern","nebel","saturn","tiefe","staub_a","staub_b","karte_a","karte_b","karte_c"]
V=Image.new("RGBA",(7*300,2*300),(20,18,44,255))
for i,n in enumerate(L_): V.alpha_composite(Image.open(O+n+".png").resize((290,290)),(i%7*300,i//7*300))
q=Image.new("RGBA",(290,290),(12,10,30,255))
for n in ("gal_nebel","gal_arme","gal_sterne"): q.alpha_composite(Image.open(O+n+".png").resize((290,290)))
V.paste(q,(1800,300)); V.convert("RGB").save(O+"cosmic_vorschau.png")
