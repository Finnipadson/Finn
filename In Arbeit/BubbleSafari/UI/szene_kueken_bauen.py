# Bilder der Szene "Falsche Enthuellung" (UI/kueken/): aus den Bildern des Users (Konzepte/cutscene-kueken) ausgeschnitten, dazu gemalte Flaechen. Aufruf im Ordner UI: python szene_kueken_bauen.py
import sys, numpy as np
sys.path.append("../../HighlightCutter/.venv/Lib/site-packages"); import cv2 # OpenCV liegt nur dort
from PIL import Image, ImageDraw
Q="../Konzepte/cutscene-kueken/bild-"; O="kueken/"; ns=[]
def lade(n): return np.asarray(Image.open(Q+n+".webp").convert("RGB")).astype(float)
def save(n,rgb,a,gr=None):
    a=np.clip(a,0,1); im=np.dstack([np.clip(rgb,0,255) if np.ndim(rgb)==3 else np.ones(a.shape+(3,))*np.array(rgb),a*255]).astype(np.uint8)
    i=Image.fromarray(im); i=i.resize(gr,Image.LANCZOS) if gr else i; i.save(O+n+".png",optimize=True); ns.append(n); print(n,i.size)
def ss(x,a,b): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def netz(h,w): y,x=np.mgrid[0:h,0:w]; return (x+.5)/w*2-1,(y+.5)/h*2-1
def licht(t,n,x0,y0,x1,y1,gr,dicht=1.5,rand=.05): # Deckkraft = Helligkeit
    q=t[y0:y1,x0:x1]; mx=q.max(2); a=np.clip((mx-8)/247*dicht,0,1); x,y=netz(*a.shape); a*=ss(1-np.maximum(abs(x),abs(y)),0,rand)
    save(n,np.clip(q/np.maximum(mx[...,None]/255,.04),0,255)*np.minimum(1,.35+a[...,None]*1.2),a,gr); return q,a
def rauch(t,n,x0,y0,x1,y1,gr): # dichter Staub: Farbe bleibt, nur der schwarze Grund faellt weg
    q=t[y0:y1,x0:x1]; mx=q.max(2); a=ss(mx,14,120); x,y=netz(*a.shape); a*=ss(1-np.maximum(abs(x),abs(y)),0,.07); save(n,np.clip(q/np.maximum(a[...,None],.3),0,255),a,gr)
t=lade("12b-gewitter"); licht(t,"blitz1",150,30,415,900,(384,1024),1.6); licht(t,"blitz2",455,30,720,900,(384,1024),1.6); licht(t,"blitzquer",805,140,1500,305,(1024,256),1.6); licht(t,"nebel",685,625,1250,785,(1024,290),1.7,.12)
rauch(t,"wolke",685,322,1550,540,(1024,258)); wolke=np.asarray(Image.open(O+"wolke.png")).astype(float)
t=lade("13-einschlag-teile"); licht(t,"risse",50,12,455,398,(1024,1024),1.6); licht(t,"druckring",522,2,942,422,(1024,1024),1.6); licht(t,"tempo",1050,462,1597,868,(1024,760),1.6); rauch(t,"staubwand",945,88,1655,334,(1024,355)); rauch(t,"staub",50,485,485,890,(768,715)); rauch(t,"saeule",590,430,945,895,(512,670))
t=lade("11-party"); licht(t,"kegel",1268,352,1582,682,(512,512),1.7,.1)
def ding(n,x0,y0,x1,y1,gr): # feste Kante
    q=t[y0:y1,x0:x1]; a=ss(cv2.GaussianBlur(q.max(2),(0,0),.7),30,95); save(n,np.clip(q/np.maximum(a[...,None],.5),0,255),a,gr)
ding("feder",850,735,980,890,(256,305)); ding("tropfen",1470,745,1554,862,(184,256))
t=lade("14-himmel"); save("spirale",t,np.ones(t.shape[:2]),(1024,576))
# Gewitterhimmel: Verlauf, darauf Wolkenbaenke aus Bild 12 in drei Reihen. Horizont bei 0.62
N=1024; y=np.linspace(0,1,N)[:,None]; g=np.dstack([np.interp(y,[0,.3,.55,.66,1],[p[k] for p in ((9,6,22),(26,16,58),(74,48,130),(48,32,92),(12,9,28))]) for k in range(3)])*np.ones((1,N,1)); G=np.random.default_rng(5)
def lege(g,b,h,cx,cy,al,hell,spiegel):
    w=cv2.resize(wolke[:,::-1] if spiegel else wolke,(b,h),interpolation=cv2.INTER_AREA)
    for ver in (-N,0,N): # links und rechts nahtlos
        x0=int(cx-b/2)+ver; y0=int(cy-h/2); xa,xb,ya,yb=max(0,x0),min(N,x0+b),max(0,y0),min(N,y0+h)
        if xa<xb and ya<yb: q=w[ya-y0:yb-y0,xa-x0:xb-x0]; a=q[...,3:]/255*al; g[ya:yb,xa:xb]=g[ya:yb,xa:xb]*(1-a)+q[...,:3]*hell*a
for reihe,(cy,b,hell,al,n) in enumerate(((560,430,.95,.8,6),(430,640,.75,.85,5),(270,860,.55,.9,5),(90,1000,.38,.95,4))):
    for i in range(n): lege(g,int(b*G.uniform(.8,1.2)),int(b*.36*G.uniform(.85,1.2)),(i+G.uniform(.2,.8))*N/n,cy+G.uniform(-30,30),al,hell,i%2)
save("sturm",cv2.GaussianBlur(g,(0,0),1.2),np.ones((N,N)))
# ---- gemalt ----
x,y=netz(256,256); r=np.hypot(x,y); save("schein",(255,255,255),np.exp(-(r/.38)**2)*(1-ss(r,.7,1))); save("schatten",(6,4,14),1-ss(r,.62,1))
# Spiegelung im Auge: heller Gewitterhimmel, dunkle Gestalt, zwei Augen (passt zu jedem Tier)
x,y=netz(256,256); c=np.dstack([np.interp(y,[-1,1],[a,b]) for a,b in ((226,196),(214,176),(255,244))]); form=np.minimum(ss(1-np.hypot(x/.62,(y-.12)/.5),0,.06)+ss(1-np.hypot(x/.95,(y-1)/.75),0,.06),1); c=c*(1-form[...,None])+np.array((44,30,84))*form[...,None]
im=Image.fromarray(c.astype(np.uint8)).resize((1024,1024)); d=ImageDraw.Draw(im)
for s in (-1,1): d.polygon([(512+s*70,560),(512+s*230,470),(512+s*215,560),(512+s*110,600)],fill=(255,255,255))
d.line([(860,40),(800,170),(870,230),(790,400)],fill=(255,255,255),width=12,joint="curve"); im=np.asarray(im.resize((256,256),Image.LANCZOS)).astype(float); save("spiegel",im,np.ones((256,256)))
# Sterne beim Schwindel, Wasserspur auf der Scheibe
i=Image.new("RGBA",(512,512)); d=ImageDraw.Draw(i); P=lambda R,r,v=0:[(256+(R if k%2==0 else r)*np.sin(k*np.pi/5),262+v-(R if k%2==0 else r)*np.cos(k*np.pi/5)) for k in range(10)]
d.polygon(P(238,118),fill=(196,120,10)); d.polygon(P(214,104,-6),fill=(255,212,40)); d.polygon(P(120,58,-12),fill=(255,240,140)); i.resize((128,128),Image.LANCZOS).save(O+"stern.png"); ns.append("stern")
h,b=512,512; a=np.zeros((h,b)); hell=np.zeros((h,b)); xx=np.arange(b)[None,:]; yy=np.arange(h)[:,None]/h
for k in range(26):
    cx=G.uniform(60,452); br=G.uniform(3,15); oben=G.uniform(0,.55); m=np.exp(-((xx-cx-6*np.sin(yy*7+k))/br)**2)*ss(yy,oben,oben+.25); a=np.maximum(a,m*G.uniform(.25,.6)); hell=np.maximum(hell,np.exp(-((xx-cx-6*np.sin(yy*7+k)+br*.7)/2.2)**2)*ss(yy,oben,oben+.25))
save("schmier",np.clip(np.array((206,226,250))+hell[...,None]*60,0,255),np.maximum(a*.75,hell*.7)*(1-ss(yy,.93,1)))
V=Image.new("RGB",(6*300,4*230),(40,90,80))
for k,n in enumerate(ns): j=Image.open(O+n+".png").convert("RGBA"); j.thumbnail((292,222)); V.paste(j,(k%6*300+4,k//6*230+4),j)
V.save(O+"_vorschau.jpg",quality=88)
