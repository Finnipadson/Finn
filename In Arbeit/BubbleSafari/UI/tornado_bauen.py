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
# Ton: siehe spezialton.py
L_=["haut1","haut2","glanzlicht","mini1","mini2","mini3","band","bodenring","regenring","wirbel","lichtnetz"]
V=Image.new("RGBA",(6*300,2*300),(70,120,110,255))
for i,n in enumerate(L_): V.alpha_composite(Image.open(O+n+".png").resize((290,290)),(i%6*300,i//6*300))
for n in ("haut1","haut2","glanzlicht"): V.alpha_composite(Image.open(O+n+".png").resize((290,290)),(1500,300))
V.convert("RGB").save(O+"tornado_vorschau.png")
