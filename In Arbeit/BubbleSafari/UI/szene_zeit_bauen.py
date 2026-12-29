# Bilder der Szene "Eingefrorene Zeit" (UI/zeit/): aus den Bildern des Users (Konzepte/cutscene-zeit) ausgeschnitten, Schwarz wird durchsichtig. Aufruf im Ordner UI: python szene_zeit_bauen.py
import sys, os, numpy as np
sys.path.append("../../HighlightCutter/.venv/Lib/site-packages"); import cv2 # OpenCV liegt nur dort
from PIL import Image, ImageDraw
Q="../Konzepte/cutscene-zeit/bild-"; O="zeit/"; os.makedirs(O,exist_ok=True); ns=[]
def lade(n): return np.asarray(Image.open(Q+n+".webp").convert("RGB")).astype(np.float32)
def ss(x,a,b): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def netz(h,w): y,x=np.mgrid[0:h,0:w].astype(np.float32); return (x+.5)/w*2-1,(y+.5)/h*2-1
def save(n,rgb,a,gr):
    a=np.clip(a,0,1).astype(np.float32); rgb=np.clip(rgb,0,255).astype(np.float32); b,h=gr
    pm=cv2.resize(rgb*a[...,None],gr,interpolation=cv2.INTER_AREA if a.shape[1]>=b else cv2.INTER_CUBIC); a2=np.clip(cv2.resize(a,gr,interpolation=cv2.INTER_AREA if a.shape[1]>=b else cv2.INTER_CUBIC),0,1)
    c=np.clip(pm/np.maximum(a2,.01)[...,None],0,255); fern=cv2.GaussianBlur(np.dstack([pm,a2*255]),(0,0),6); leer=np.clip(fern[...,:3]/np.maximum(fern[...,3:]/255,.004),0,255); c=np.where(a2[...,None]<.03,leer,c) # Farbe unter durchsichtigen Stellen: kein dunkler Saum
    Image.fromarray(np.dstack([c,a2*255]).astype(np.uint8)).save(O+n+".png",optimize=True); ns.append(n)
KOERPER=np.array([14,84,170],np.float32) # blauer Wasserkoerper im Inneren
def wasser(t,x,y,b,h,koerper=0.0,dicht=1.15):  # Deckkraft = Helligkeit, Inneres bekommt etwas Blau
    q=t[y:y+h,x:x+b]; mx=q.max(2); a=np.clip((mx-7)/248*dicht,0,1); c=np.clip(q/np.maximum(mx/255,.05)[...,None],0,255)*np.minimum(1,.35+a*1.2)[...,None]
    if koerper>0:
        zu=np.uint8(cv2.morphologyEx(np.uint8(mx>34),cv2.MORPH_CLOSE,np.ones((5,5)))==0); k,l=cv2.connectedComponents(zu); rand=np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]]); innen=cv2.GaussianBlur(((l>0)&~np.isin(l,rand)|(zu==0)).astype(np.float32),(0,0),1.5)*koerper
        aus=a+innen*(1-a); c=(c*a[...,None]+KOERPER*(innen*(1-a))[...,None])/np.maximum(aus,.01)[...,None]; a=aus
    x_,y_=netz(h,b); return c,a*ss(1-np.maximum(abs(x_),abs(y_)),0,.03)
def quadrat(c,a): # auf quadratische Flaeche setzen
    h,b=a.shape; s=max(h,b); C=np.zeros((s,s,3),np.float32); A=np.zeros((s,s),np.float32); y,x=(s-h)//2,(s-b)//2; C[y:y+h,x:x+b]=c; A[y:y+h,x:x+b]=a; return C,A
def teil(n,t,x,y,b,h,gr,koerper=0.0,dicht=1.15,quad=False,nur=False):
    c,a=wasser(t,x,y,b,h,koerper,dicht)
    if nur: k,l,st,_=cv2.connectedComponentsWithStats(np.uint8(cv2.dilate(a,np.ones((9,9)))>.06)); a=a*(l==1+st[1:,4].argmax()) # Kruemel vom Nachbarn weg
    if quad: c,a=quadrat(c,a)
    save(n,c,a,gr); return c,a
def kurve(pkt,schritte=24): # geschlossene weiche Kurve
    p=np.array(pkt,np.float32); n=len(p); o=[]
    for i in range(n):
        a,b,c,d=p[(i-1)%n],p[i],p[(i+1)%n],p[(i+2)%n]
        for u in np.arange(schritte)/schritte: o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(o,np.float32)
def ausschnitt(t,pkt,r): # Tropfen mitsamt Spiegelbild ausschneiden, dazu weicher Schein aussen
    k=kurve(pkt); mi=k.mean(0); hell=cv2.GaussianBlur(t.max(2)+t[...,2],(0,0),1.2); aus=[] # Kurve auf den leuchtenden Rand ziehen
    for p in k:
        v=(p-mi)/np.hypot(*(p-mi)); q=p[None]+v[None]*np.arange(-26,14)[:,None]; w=hell[np.clip(np.int32(q[:,1]),0,t.shape[0]-1),np.clip(np.int32(q[:,0]),0,t.shape[1]-1)]; aus.append(np.nonzero(w>.86*w.max())[0][-1]-26+3)
    n=len(aus); w=np.array(aus,np.float32); w=np.array([np.median(np.take(w,range(i-9,i+10),mode="wrap")) for i in range(n)]); w=np.array([np.mean(np.take(w,range(i-5,i+6),mode="wrap")) for i in range(n)]); v=k-mi; k=k+v/np.hypot(v[:,0],v[:,1])[:,None]*w[:,None]
    m=np.zeros(t.shape[:2],np.uint8); cv2.fillPoly(m,[np.int32(k)],255); d=cv2.distanceTransform(255-m,cv2.DIST_L2,5); a=cv2.GaussianBlur((m>0).astype(np.float32),(0,0),1.2); schein=.55*np.exp(-d/9)*(d>0)*(1-ss(d,r*.45,r-1))
    aus=np.maximum(a,schein*(1-a)); c=t*a[...,None]+np.array([70,200,255],np.float32)*(1-a[...,None]); x0,y0=np.maximum(np.int32(np.min(pkt,0))-r,0); x1,y1=np.int32(np.max(pkt,0))+r
    return c[y0:y1,x0:x1],aus[y0:y1,x0:x1],cv2.distanceTransform(m,cv2.DIST_L2,5)[y0:y1,x0:x1]
# ---- Koenigstropfen: aussen grau gespiegelte Welt, spaeter dunkler Ozean darin ----
t=lade("02-stillstand"); EI=[(905,66),(955,86),(990,140),(1010,215),(1027,315),(1012,405),(965,482),(905,526),(840,542),(772,526),(712,474),(668,398),(653,322),(670,250),(715,182),(780,112),(842,76)]
c,a,d=ausschnitt(t,EI,36); c,a2=quadrat(c,a); _,d=quadrat(np.zeros(c.shape[:2]+(3,)) if d.shape==c.shape[:2] else np.zeros(d.shape+(3,)),d); save("koenig",c,a2,(1024,1024))
h,b=a2.shape; ys,xs=np.nonzero(a2>.9); mx,my=xs.mean(),ys.mean(); y,x=np.mgrid[0:h,0:b]; r=np.hypot((x-mx)/170,(y-my)/215); tief=np.dstack([np.interp(r,[0,.55,.85,1.1],v) for v in ([4,5,8,14],[12,18,44,96],[36,52,104,178])]).astype(np.float32)
hell=np.uint8((c.max(2)>205)&(x>mx)&(y<my*.8)); k,l,st,_=cv2.connectedComponentsWithStats(hell); hell=ss(cv2.GaussianBlur((l==1+st[1:,4].argmax()).astype(np.float32),(0,0),2.5),.15,.75); # nur der grosse Glanzfleck
w=ss(d,20,62)*(1-hell); save("koenigtief",c*(1-w[...,None])+tief*w[...,None],a2,(1024,1024))
t=lade("03-tropfenflug"); c,a,_=ausschnitt(t,[(1545,150),(1615,160),(1655,215),(1660,310),(1610,430),(1510,540),(1390,605),(1280,632),(1205,605),(1160,535),(1162,450),(1215,365),(1330,248),(1445,178)],14); c,a=quadrat(c,a); save("gross",c,a,(512,512)); c,a=np.pad(c,((40,40),(40,40),(0,0))),np.pad(a,40); c=cv2.GaussianBlur(c*a[...,None],(0,0),6); a=cv2.GaussianBlur(a,(0,0),6); save("nah",c/np.maximum(a,.02)[...,None],a*.96,(384,384)) # dicht vor der Linse: unscharf
# ---- Tropfen ----
t=lade("09-tropfen")
c,a=teil("ei",t,150,8,385,470,(384,469),.34); teil("rund",t,680,70,370,378,(384,384),.3); teil("lang",t,1270,4,190,470,(192,475),.4); teil("wackel",t,130,530,420,360,(384,329),.32); teil("doppel",t,730,480,225,425,(256,484),.32); teil("tropf",t,1295,532,126,184,(192,280),.42)
# ---- Zerplatzte Blase ----
t=lade("10-wasserkrone"); teil("haut1",t,55,8,575,570,(512,508),.0,1.35,nur=True); teil("haut2",t,700,34,395,545,(371,512),.0,1.35,nur=True); teil("krone",t,28,570,708,320,(768,347),.0,1.3,nur=True); teil("kroneoben",t,1118,20,514,493,(512,512),.0,1.2,nur=True); teil("band",t,712,580,880,284,(768,248),.0,1.4,nur=True)
# ---- Welle: nahtlos, unten weich ----
t=lade("11-wellen"); q=t[24:318,26:1646]; mx=q.max(2); a=np.clip((mx-8)/150,0,1); h,b=a.shape; yy=np.arange(h)[:,None]/h; a=np.maximum(a,ss(cv2.GaussianBlur(a,(0,0),9),.35,.8)*(yy>.3)*.93)*(1-ss(yy,.9,.985))
k=70; u=np.linspace(0,1,k)[None,:]; q2=q[:,:b-k].copy(); a3=a[:,:b-k].copy(); q2[:,:k]=q[:,:k]*u[...,None]+q[:,b-k:]*(1-u[...,None]); a3[:,:k]=a[:,:k]*u+a[:,b-k:]*(1-u); save("welle",q2,a3,(1024,256))
teil("ring",t,30,396,454,452,(512,512),.0,1.3); teil("schleife",t,526,320,146,594,(256,1024),.0,1.4); teil("gischt",t,676,372,440,480,(512,512),.0,1.5)
q=t[470:760,1120:1655]; mx=q.max(2); save("bogen",q/np.maximum(mx/255,.1)[...,None],np.clip((mx-14)/241,0,1)*.9,(512,278))
# ---- Licht ----
t=lade("12-licht"); q=t[34:454,128:550]; mx=cv2.GaussianBlur(q,(0,0),.8).max(2); x,y=netz(*mx.shape); save("netz",np.full(q.shape,255.)*np.array([.75,.96,1]),np.clip((mx-105)/150,0,1)**1.2*(1-ss(np.hypot(x,y),.45,.98)),(512,512))
h=512; x,y=netz(h,h); s=0
G=np.random.default_rng(4)
for i in range(9): m=-.75+i*.19+G.uniform(-.05,.05); br=G.uniform(.03,.085); s=s+G.uniform(.4,1)*np.exp(-((x-m*(.55+.45*(y+1)/2)-.0)/(br*(.6+.9*(y+1)/2)))**2)
save("strahlen",np.full((h,h,3),255.)*np.array([.62,.93,1]),np.clip(s,0,1)*ss(-y,-1,.75)*ss(1+y,0,.12)*(1-ss(abs(x),.8,1)),(512,512))
teil("blaeschen",t,116,505,382,396,(256,256),.12)
x,y=netz(256,256); r=np.hypot(x,y); save("schein",np.full((256,256,3),255.),np.exp(-(r/.38)**2)*(1-ss(r,.7,1)),(256,256))
# ---- Ozean, Eintauchen, Augen ----
q=lade("13-ozean"); save("ozean",q,np.ones(q.shape[:2]),(1024,576))
q=lade("14-wasserhaut"); H,B=q.shape[:2]; mx=q.max(2); a=np.clip((mx-6)/70,0,1); d=np.hypot(np.arange(B)[None]-B*.4995,np.arange(H)[:,None]-H*.496); a=np.maximum(a,ss(d,232,262)*.9); save("wasserhaut",np.maximum(q,np.array([3,22,58])*ss(d,232,262)[...,None]),a*ss(d,205,226),(1024,576))
im=Image.new("L",(1024,400),0); z=ImageDraw.Draw(im)
for s in(-1,1): z.polygon([(512+s*v[0],v[1]) for v in((430,60),(120,158),(128,262),(400,214))],fill=255)
m=np.asarray(im).astype(np.float32)/255; k=cv2.GaussianBlur(m,(0,0),2); g=cv2.GaussianBlur(m,(0,0),22)*.9+cv2.GaussianBlur(m,(0,0),8)*.5; a=np.clip(np.maximum(k,g),0,1); save("augen",np.array([60,190,255])*(1-k[...,None])+255*k[...,None],a,(768,300))
V=Image.new("RGB",(7*262,5*212),(92,98,106))
for k,n in enumerate(ns): j=Image.open(O+n+".png"); j.thumbnail((254,204)); V.paste(j,(k%7*262+4,k//7*212+4),j)
V.save(O+"_vorschau.jpg",quality=90); print(len(ns)," ".join(ns))
