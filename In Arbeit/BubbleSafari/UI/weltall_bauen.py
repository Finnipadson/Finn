# Bilder der grossen COSMIC BUBBLE (UI/weltall/): aus den Bildern des Users (Konzepte/blasen-cosmic) ausgeschnitten, dazu gemalte Teile. Aufruf im Ordner UI: python weltall_bauen.py
import sys, numpy as np
sys.path.append("../../HighlightCutter/.venv/Lib/site-packages"); import cv2 # OpenCV liegt nur dort
from PIL import Image, ImageDraw
Q="../Konzepte/blasen-cosmic/bild-"; O="weltall/"; G=np.random.default_rng(5)
def lade(n): return np.asarray(Image.open(Q+n+".webp").convert("RGB")).astype(float)
def save(n,rgb,a):
    a=np.clip(a,0,1); c=np.clip(rgb,0,255) if np.ndim(rgb)==3 else np.ones(a.shape+(3,))*np.array(rgb)
    i=Image.fromarray(np.dstack([c,a*255]).astype(np.uint8)); i.save(O+n+".png",optimize=True); print(n,i.size)
def ss(x,a,b): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def netz(h,w): y,x=np.mgrid[0:h,0:w]; return (x+.5)/w*2-1,(y+.5)/h*2-1
def gross(t,w,h): return cv2.resize(t.astype(np.float32),(w,h),interpolation=cv2.INTER_LANCZOS4)
# Licht auf Schwarz: Deckkraft = Helligkeit, Farbe wieder voll
def licht(q,gr,dicht=1.15,rund=True,grau=False):
    q=np.clip(gross(q,gr,gr),0,255); mx=q.max(2); a=np.clip((mx-7)/248*dicht,0,1); x,y=netz(gr,gr)
    a*=(1-ss(np.hypot(x,y),.95,1)) if rund else ss(1-np.maximum(abs(x),abs(y)),0,.05)
    c=np.clip(q/np.maximum(mx[...,None]/255,.05),0,255); return (np.ones_like(c)*255 if grau else c),a
L=lade("06-lichtteile")
def mitte(cx,cy,r): return L[cy-r:cy+r,cx-r:cx+r]
c,a=licht(mitte(298,270,254),1024); x,y=netz(1024,1024); r=np.hypot(x,y)
innen=125/254; a*=ss(r,innen-.035,innen-.005)
# Faeden behalten ihre Schattierung (sonst flaches Pink), innen weissgold, aussen violett
def faeden(q,innen_gold): # q = Originalfarben, innen_gold = 0..1 je Punkt
    h=q.max(2,keepdims=True)/255; g=innen_gold[...,None]; gold=np.array((255,140,24.))*(1-h**2)+np.array((255,222,130.))*h**2
    return np.clip((q*(1-g*.92)+gold*h*g*.92)/np.maximum(h**.45,.12),0,255)
q0=np.clip(gross(mitte(298,270,254),1024,1024),0,255); save("scheibe",faeden(q0,1-ss(r,.56,.86)),a)                                # Gluthscheibe, Loch in der Mitte leer
c,a=licht(mitte(866,262,256),1024,1.25); save("galaxie",c,a)
c,a=licht(mitte(1399,261,230),1024,1.3); save("ringbunt",c,a); save("ring",(255,255,255),a)
x,y=netz(1024,1024); ab=abs(np.hypot(x,y)-.95)*512; save("bahn",(255,214,110),np.clip(2.1-ab,0,1)+.28*np.exp(-ab/5)) # duenne Planetenbahn
c,a=licht(mitte(1404,705,170),256,1.2); save("stern",c,a)
c,a=licht(L[530:900,640:1140],512,1.1,False); save("nebel",c,a*.95)
# Lichtstrom: Faeden der Scheibe abgerollt, laeuft in Laufrichtung (Bildhoehe) nahtlos
P=mitte(298,270,254).astype(np.float32); w,v=np.meshgrid(np.linspace(0,1,256),np.linspace(0,2*np.pi,1024,endpoint=False)); rr=(.53+.42*w)*254
q=cv2.remap(P,(254+rr*np.cos(v)).astype(np.float32),(254+rr*np.sin(v)).astype(np.float32),cv2.INTER_CUBIC); q=np.clip(q,0,255); mx=q.max(2); k=np.abs(w*2-1)
h=cv2.GaussianBlur(mx,(0,0),1); h=h-.62*cv2.GaussianBlur(np.vstack([h]*3),(0,0),26)[len(h):2*len(h)]; h=np.clip((h-4)/110,0,1); f=np.array([[np.interp(w[0],(0,.3,.55,1),[c[i] for c in ((255,206,110),(255,150,50),(236,70,220),(120,50,255))]) for i in range(3)]]).transpose(0,2,1) # feste Farben, sonst gruene und rote Schlieren
save("strom",np.clip(f*(.75+.25*h[...,None])+70*h[...,None]**3,0,255),h**.9*(1-ss(k,.5,1)))
# Himmel: Streifen ueber 180 Grad (zweimal rundum), Hoehe -12 bis 50 Grad, 4 Stuecke
t=lade("07-weltall"); n=70; u=np.linspace(0,1,n)[None,:,None]; t2=t[:,n:].copy(); t2[:,-n:]=t[:,-n:]*(1-u)+t[:,:n]*u # rechter Rand geht in den linken ueber
NACHT=np.array((9,7,38.)); st=gross(t2[150:727],4096,1024); weich=cv2.GaussianBlur(st,(0,0),2.2); st=np.clip(weich+(st-weich)*1.5,0,255)
def sterne(bild,anzahl,rand): # scharfe kleine Sterne dazu
    h,b=bild.shape[:2]
    for _ in range(anzahl):
        X,Y=int(G.integers(rand,b-rand)),int(G.integers(rand,h-rand)); s=G.uniform(.5,1.25) if G.random()<.93 else G.uniform(1.5,2.3); f=np.array(((255,255,255),(200,215,255),(255,210,250))[G.integers(3)]); m=6
        yy,xx=np.mgrid[-m:m+1,-m:m+1]; g=np.exp(-(xx**2+yy**2)/(2*s*s))*G.uniform(.45,1); bild[Y-m:Y+m+1,X-m:X+m+1]=np.maximum(bild[Y-m:Y+m+1,X-m:X+m+1],g[...,None]*f)
    return bild
o=ss(np.linspace(0,1,1024),0,.22)[:,None,None]; st=NACHT+(st-NACHT)*o; un=1-ss(np.linspace(0,1,1024),.86,1)[:,None,None]; st=np.array((40,18,92.))+(st-np.array((40,18,92.)))*un # oben Nacht, unten violetter Dunst
st=sterne(st,1500,8)
for i in range(4): save(f"all{i+1}",st[:,i*1024:(i+1)*1024],np.ones((1024,1024)))
z=np.ones((1024,1024,3))*NACHT; save("zenit",sterne(z,420,8),np.ones((1024,1024)))
# Loch im Himmel: gezackte Scherbenkante, innen das All, Rand weissgold
N=1024; k=34; wi=np.sort((np.arange(k)+G.uniform(-.42,.42,k))/k*2*np.pi); ra=np.where(np.arange(k)%2==0,G.uniform(.66,.95,k),G.uniform(.5,.74,k)); pu=[(N/2+N/2*b*np.cos(a),N/2+N/2*b*np.sin(a)) for a,b in zip(wi,ra)]
m=Image.new("L",(N*2,N*2)); ImageDraw.Draw(m).polygon([(p[0]*2,p[1]*2) for p in pu],fill=255); m=np.asarray(m.resize((N,N),Image.LANCZOS))/255.
d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5); da=cv2.distanceTransform((m<=.5).astype(np.uint8),cv2.DIST_L2,5); q=sterne(gross(t[150:727,520:1097],N,N).copy(),260,8)
rand=(1-ss(d,5,9))*m; c=q*(1-rand[...,None])+np.array((255,236,190))*rand[...,None]; schein=.55*np.exp(-da/9)*(1-m); c=c*(m[...,None]>.02)+np.array((255,214,140))*(m[...,None]<=.02); save("riss",c,np.maximum(m,schein)*(1-ss(np.maximum(*map(abs,netz(N,N))),.95,1)))
# Farbkarte der Modelle: 16 x 16 Felder zu 32 px; oben rechts (x 256-512, y 0-256) Taghimmel mit Wolken fuer die Scherben
K=Image.new("RGB",(512,512),(30,20,60)); z=ImageDraw.Draw(K)
def feld(i,f): z.rectangle((i%8*32,i//8*32,i%8*32+31,i//8*32+31),fill=tuple(int(v) for v in f))
def reihe(ab,dunkel,hell,n=8):
    for i in range(n): feld(ab+i,np.array(dunkel)+(np.array(hell)-np.array(dunkel))*i/(n-1))
reihe(0,(62,18,128),(190,104,255)); reihe(8,(18,92,170),(120,226,255)); reihe(16,(150,48,12),(255,176,62)); reihe(24,(196,214,255),(255,255,255)) # lila, Eis, orange, Schnee
reihe(32,(62,38,26),(128,84,52)); reihe(40,(66,150,44),(142,226,74)); reihe(48,(70,40,24),(146,92,54)) # Erde, Gras, Holz
for i,f in enumerate(((255,255,255),(255,120,205),(255,212,64),(190,130,255),(255,226,110),(74,48,40),(225,222,240),(150,146,180))): feld(56+i,f) # Blueten, Laternenlicht, Laternendach, Steine
S=4; w=Image.new("RGB",(256*S,256*S)); wz=ImageDraw.Draw(w)
for y in range(256*S): f=y/(256*S); wz.line((0,y,256*S,y),fill=(int(40+96*f),int(132+78*f),int(244+8*f)))
def wolke(cx,cy,g):
    teile=[(-1.5,.1,.55),(-.8,-.25,.8),(.1,-.5,1),(1,-.15,.75),(1.7,.15,.5)]
    for dy,f in ((.18,(176,206,246)),(0,(255,255,255))):
        for a,b,r in teile: wz.ellipse(((cx+(a-r)*g)*S,(cy+(b+dy-r)*g)*S,(cx+(a+r)*g)*S,(cy+(b+dy+r*.8)*g)*S),fill=f)
for c in ((60,60,22),(180,40,15),(205,120,26),(70,165,18),(150,215,24)): wolke(*c)
K.paste(w.resize((256,256),Image.LANCZOS),(256,0)); K.save(O+"karte.png"); print("karte")
