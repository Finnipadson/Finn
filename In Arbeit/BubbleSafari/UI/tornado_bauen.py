# Baut Texturen + Tonspur der BUBBLE-TORNADO-Animation (UI/tornado/). Aufruf im Ordner UI: python tornado_bauen.py
import numpy as np, wave, colorsys
from PIL import Image, ImageFilter
O="tornado/"; R=np.random.default_rng(23); P2=2*np.pi
def save(n,rgb,a):
    a=np.clip(a,0,1); h,w=a.shape; im=np.zeros((h,w,4),np.uint8)
    im[...,:3]=np.clip(rgb,0,1)*255 if np.ndim(rgb)==3 else np.array(rgb)*255
    im[...,3]=a*255; Image.fromarray(im).save(O+n+".png",optimize=True)
def netz(n):
    y,x=np.mgrid[0:n,0:n]; x=(x+.5)/n*2-1; y=(y+.5)/n*2-1; return x,y,np.hypot(x,y),np.arctan2(y,x)
def wolke(n,okt=5,start=3):
    s=np.zeros((n,n)); g=1
    for i in range(okt):
        k=start*2**i; s+=np.asarray(Image.fromarray(R.random((k+3,k+3)).astype(np.float32)).resize((n,n),Image.BICUBIC))*g; g*=.5
    s-=s.min(); return s/s.max()
# Schillerfarben in Schleife: Cyan, Blau, Lila, Pink, Gold, Mint
F=np.array([[.25,.95,1],[.4,.6,1],[.75,.42,1],[1,.42,.82],[1,.82,.36],[.5,1,.7]])
def schiller(p):
    p=np.mod(p,1)*len(F); i=np.floor(p).astype(int)%len(F); f=(p-np.floor(p))[...,None]; f=f*f*(3-2*f); return F[i]*(1-f)+F[(i+1)%len(F)]*f
W=(1,1,1)
glocke=lambda d,b: np.exp(-(d/b)**2)
# ---------- Haut der grossen Blase: zwei Lagen, die sich gegeneinander drehen (Bild fuellt den Kreis bis r=1) ----------
for n,seed in (("haut1",0),("haut2",1)):
    x,y,r,w=netz(512); a,b=wolke(512,4,2),wolke(512,4,3)
    u=x+.55*(a-.5)+.25*np.sin(3*y+4*b); v=y+.55*(b-.5)+.25*np.sin(3*x+4*a)
    dicke=.9*v+.5*np.sin(2.6*u+1.5*v+seed*2)+1.3*r**3+.6*a          # Schichtdicke -> Farbbaender
    band=.5+.5*np.sin(P2*dicke*1.5+seed)
    al=((.24+.6*band*(.35+.65*b))*(.5+.5*np.clip(r,0,1)**1.4)+.75*np.clip(r,0,1)**5)*np.clip((1-r)/.018,0,1)
    c=schiller(dicke*(.9 if seed else 1.1)+seed*.3); save(n,c,al*(1 if seed==0 else .85))
# Glanzlichter: Fenster-Spiegelung oben links, Sichel unten rechts, feiner heller Rand
x,y,r,w=netz(512); innen=np.clip((1-r)/.015,0,1)
def bogen(rad,br,wm,wb,k): d=np.angle(np.exp(1j*(w-wm))); return k*glocke(r-rad,br)*np.clip(1-(np.abs(d)/wb)**2,0,1)
g=bogen(.76,.055,-2.35,.42,1)+bogen(.62,.03,-2.3,.2,.6)+bogen(.86,.03,.8,.75,.6)+glocke(np.hypot(x+.36,y+.62),.06)*.9+.55*glocke(r-.975,.018)+.12*np.clip(r,0,1)**8
save("glanzlicht",W,g*innen)
# ---------- Kleine Blasen (3 Farbstimmungen) ----------
for k in range(3):
    x,y,r,w=netz(256); x*=1.06; y*=1.06; r=np.hypot(x,y); w=np.arctan2(y,x); d=.18*np.sin(2*w+k*2)+.5*r**2+k/3+.12*np.sin(4*y+3*x)
    al=((.1+.12*(.5+.5*np.sin(7*y+4*x+k)))*np.clip(r*1.6,0,1)**2+.95*np.clip(r,0,1)**6)*np.clip((1-r)/.035,0,1); c=schiller(d+w/P2*2)
    h=1.0*glocke(np.hypot((x+.36)*.8+(y+.4)*.5,(y+.4)*.95-(x+.36)*.45),.17)+.6*glocke(r-.72,.05)*np.clip(1-(np.abs(np.angle(np.exp(1j*(w-.8))))/.6)**2,0,1); h=np.clip(h,0,1)
    A=al+h*(1-al); save("mini%d"%(k+1),(c*(al*(1-h))[...,None]+h[...,None])/np.maximum(A,1e-4)[...,None],A)
# ---------- Luftband: Bildhoehe laeuft am Strahl entlang, oben/unten nahtlos ----------
n=512; yy,xx=np.mgrid[0:n,0:256]; q=(xx+.5)/256*2-1; l=yy/n
f=np.zeros((n,256))
for i in range(16): m=R.uniform(-.75,.75); f+=R.uniform(.35,1)*glocke(q-m-.05*np.sin(P2*(l*R.integers(1,3)+R.random())),R.uniform(.015,.07))*(.55+.45*np.sin(P2*(l*R.integers(1,4)+R.random())))
al=np.clip(1-np.abs(q)**2.2,0,1)*(.2+.62*np.clip(f,0,1.2)); save("band",schiller(l+q*.42)*.8+.2,al)
# ---------- Bodenring, Regenbogenring, Luftwirbel, Lichtnetz (je 512) ----------
x,y,r,w=netz(512); wl=wolke(512,5,5)
sch=glocke(r-.86,.028)+.6*glocke(r-.76,.012)+.35*glocke(r-.8,.1)+.4*glocke(r-.68,.008)*(np.sin(w*24)>0)
save("bodenring",schiller(w/P2+r*.5)*.85+.15,sch*(.75+.25*np.sin(w*5+9*r)))
z=(r-.66)/.31; save("regenring",schiller(z*.98)*.8+.2,np.clip(np.sin(np.clip(z,0,1)*np.pi),0,1)**.8*(.55+.45*z)*.95)
st=np.zeros_like(r)
for i in range(46):
    r0,w0,la,k=R.uniform(.2,.95),R.uniform(0,P2),R.uniform(.5,2.4),R.uniform(.25,1); d=np.mod(w-w0,P2); p=np.clip(d/la,0,1); st+=k*glocke(r-(r0-.10*d/2.4*1.0),R.uniform(.006,.016))*np.sin(p*np.pi)*(d<la)
save("wirbel",(.9,.97,1),np.clip(st,0,1)*np.clip((1-r)/.08,0,1)*np.clip((r-.12)/.1,0,1))
p=np.stack([R.uniform(-1.05,1.05,(70)),R.uniform(-1.05,1.05,(70))],1); d=np.sort(np.stack([np.hypot(x-a+.05*(wl-.5),y-b+.05*(wl-.5)) for a,b in p]),0)
save("lichtnetz",schiller(wl*1.4+r)*.45+.55,glocke(d[1]-d[0],.028)*np.clip((1-r)/.4,0,1)*.9)
# ---------- Ton: 0-0.45 erste Blasen, 0.45 Wind, 1.0-1.8 Drehung, 2.25 Sog, 2.93 zusammengedrueckt, 2.98 POP, 3.2-3.7 letzte Blaeschen ----------
S=44100; N=int(5.4*S); t=np.arange(N)/S
def filt(sig,lo,hi):
    f=np.fft.rfftfreq(len(sig),1/S); return np.fft.irfft(np.fft.rfft(sig)*(1/(1+(lo/np.maximum(f,1))**4))*(1/(1+(f/hi)**4)),len(sig))
def st_(a,b): return np.clip((t-a)/(b-a),0,1)
def blub(z,t0,f,v,la=.07,pan=0):          # Seifenblasen-Plopp: Ton rutscht schnell nach oben
    n=int(la*5*S); i=int(t0*S); a=np.arange(n)/S; n=min(n,N-i)
    s=np.sin(P2*np.cumsum(f*(1+1.6*(1-np.exp(-a/la*1.6))))/S)*np.exp(-a/la*1.5)*(1-np.exp(-a*1500))*v; z[0,i:i+n]+=s[:n]*(1-.6*max(pan,0)); z[1,i:i+n]+=s[:n]*(1+.6*min(pan,0))
def glas(t0,f,v,ab=3): a=np.maximum(t-t0,0); return (t>=t0)*v*(1-np.exp(-a*900))*sum(g*np.sin(P2*f*m*a)*np.exp(-a*ab*d) for m,g,d in ((1,1,1),(2,.35,1.7),(2.76,.28,2.6),(5.4,.12,5)))
Z=np.zeros((2,N)); PENT=np.array([523.3,587.3,659.3,784,880])
for q in (.06,.11,.15,.2,.24,.29,.33,.38,.43): blub(Z,q,R.uniform(520,1000),.36,.045,R.uniform(-1,1))
for q in np.sort(R.uniform(.5,2.25,34)): blub(Z,q,R.uniform(420,900),.12+.06*q/2.2,.04,R.uniform(-1,1))
q,k=2.27,0                                  # Verschmelzung: immer schneller, immer hoeher
while q<2.925:
    x=(q-2.27)/.655; blub(Z,q,PENT[k%5]*2**(x*1.9-.35),.17+.2*x,.05-.022*x,(-1)**k*.6); q+=.062*(1-x)+.011; k+=1
for q in (3.16,3.25,3.31,3.42,3.5,3.63,3.78): blub(Z,q,R.uniform(600,1150),.15,.04,R.uniform(-1,1))
rs=[R.normal(0,1,N) for _ in range(2)]; zu=1-st_(2.925,2.965); auf_=t>=2.98; a=np.maximum(t-2.98,0); aus=[]
hw=int(1.5*S); 
for c in range(2):
    stark=st_(.42,2.1)**1.7*(1-.35*st_(2.25,2.6)); tempo=np.cumsum(1+7.5*st_(.6,2.1)**1.5-2*st_(2.3,2.9))/S   # Umdrehungen: Wind schwillt je Umlauf an und wandert
    um=.62+.38*np.sin(P2*tempo*.55+c*np.pi*.8)
    wi=filt(rs[c],180,750)*(1-.5*st_(.8,2.1)); wi/=np.abs(wi).max(); wh=filt(rs[c],700,3200)*st_(.7,2.1); wh/=np.abs(wh).max(); hh=filt(rs[c],3200,9000)*st_(1.2,2.25)**2; hh/=np.abs(hh).max()
    wind=(.75*wi+.7*wh+.22*hh)*stark*um*zu
    schw=filt(rs[1-c],350,2600); schw/=np.abs(schw).max(); schw=schw*(glocke(t-1.28,.13)+.8*glocke(t-1.6,.1))*.75                       # Koerperdrehung: zwei Schwuenge
    bass=np.tanh(1.8*np.sin(P2*np.cumsum(38+26*st_(1,2.9))/S))*st_(1,2.2)**1.5*.3*zu
    auftrieb=sum(np.sin(P2*np.cumsum(f*2**(st_(2.3,2.93)*.9))/S+c+i) for i,f in enumerate((330,494,659)))/3*st_(2.3,2.92)**2*.2*zu
    fun=sum(glas(q,float(R.choice([1568,1760,2093,2349,2637,3136])),.035,8) for q in np.sort(np.r_[R.uniform(.05,.5,6),R.uniform(.9,2.8,24)]))*zu
    pop=(np.tanh(2.4*np.sin(P2*np.cumsum(70+230*np.exp(-a*26)+110*np.exp(-((a-.05)/.03)**2))/S))*np.exp(-a*7.5)*.95+np.sin(P2*np.cumsum(420*(1+1.8*(1-np.exp(-a*32))))/S)*np.exp(-a*17)*.7+filt(rs[c],900,7000)/3*np.exp(-a*24)*.5+wi*np.exp(-a*3.2)*.5)*auf_
    klang=sum(glas(2.98+i*.028,f,.2,2.1) for i,f in enumerate((523.3,784,1046.5,1318.5,1568,2093)))+glas(3.2,3136,.07,2.6)
    h=R.normal(0,1,hw)*np.exp(-np.arange(hw)/(.33*S)); h=filt(h,400,7000); L=2**19; hall=lambda s: np.fft.irfft(np.fft.rfft(s,L)*np.fft.rfft(h,L),L)[:N]/np.sqrt((h**2).sum())
    aus.append(Z[c]+wind*.9+schw+bass+auftrieb+fun+pop+klang+.3*hall(Z[c]*.8+fun)*np.where(auf_,1,zu)+.4*hall(klang+pop*.3))
s=np.array(aus); s=np.tanh(s*.95); s/=np.abs(s).max(); s*=.92*np.clip((5.4-t)/.9,0,1)
with wave.open(O+"tornado.wav","wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(S); f.writeframes((s.T*32767).astype("<i2").tobytes())
print("Pegel je 0.2 s:",[round(float(np.sqrt((s[0][int(k*.2*S):int((k*.2+.2)*S)]**2).mean())),2) for k in range(27)])
L_=["haut1","haut2","glanzlicht","mini1","mini2","mini3","band","bodenring","regenring","wirbel","lichtnetz"]
V=Image.new("RGBA",(6*300,2*300),(70,120,110,255))
for i,n in enumerate(L_): V.alpha_composite(Image.open(O+n+".png").resize((290,290)),(i%6*300,i//6*300))
for n in ("haut1","haut2","glanzlicht"): V.alpha_composite(Image.open(O+n+".png").resize((290,290)),(1500,300))
V.convert("RGB").save(O+"tornado_vorschau.png")
