# Bilder der Szene "Beschwoerung der Goetter" (UI/goetter/): aus den Bildern des Users (Konzepte/cutscene-goetter) ausgeschnitten, dazu gemalte Lichtflaechen. Aufruf im Ordner UI: python szene_goetter_bauen.py
import sys, numpy as np
sys.path.append("../../HighlightCutter/.venv/Lib/site-packages"); import cv2 # OpenCV liegt nur dort
from PIL import Image, ImageFilter
Q="../Konzepte/cutscene-goetter/bild-"; O="goetter/"
def lade(n): return Image.open(Q+n+".webp").convert("RGB")
def save(n,rgb,a,gr=None):
    a=np.clip(a,0,1); im=np.dstack([np.clip(rgb,0,255) if np.ndim(rgb)==3 else np.ones(a.shape+(3,))*np.array(rgb),a*255]).astype(np.uint8)
    i=Image.fromarray(im); i=i.resize(gr,Image.LANCZOS) if gr else i; i.save(O+n+".png",optimize=True); print(n,i.size)
def ss(x,a,b): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
A=lambda i: np.asarray(i).astype(float)
def netz(h,w): y,x=np.mgrid[0:h,0:w]; return (x+.5)/w*2-1,(y+.5)/h*2-1
# Himmel (Horizont bei 0.54 der Hoehe), Wolkenschicht, Tunnel
i=lade("12-himmel"); save("himmel",A(i.resize((1024,1024),Image.LANCZOS)),np.ones((1024,1024)))
w=A(i)[560:941]; h,b=w.shape[:2]; x,y=netz(h,b)
hell=w.max(2)/255; kante=.32+.1*np.sin(x*9)+.07*np.sin(x*21+1)                       # weiche, wellige Oberkante
v=(y+1)/2; save("wolken",w,ss(v,kante-.3,kante+.12)*ss(1-abs(x),0,.12),(1024,384))
t=A(lade("03-tunnel")); c=(945,372); r=372; t=t[c[1]-r:c[1]+r,c[0]-r:c[0]+r]; x,y=netz(2*r,2*r); save("tunnel",t,1-ss(np.hypot(x,y),.72,1),(1024,1024))
# Tor: schwarzer Grund weg, Tuerfluegel einzeln (rechter = gespiegelt)
t=A(lade("10-tor-vorlage")); m=np.uint8(t.max(2)>16)*255
ff=255-m; n,lab,st,_=cv2.connectedComponentsWithStats(ff); bg=np.isin(lab,[k for k in range(1,n) if st[k][0]==0 or st[k][1]==0 or st[k][0]+st[k][2]==1672 or st[k][1]+st[k][3]==941])
al=cv2.GaussianBlur((~bg).astype(np.float32),(0,0),1.1); al=np.clip((al-.35)/.5,0,1)
tuer=np.zeros(al.shape,np.uint8); cv2.fillPoly(tuer,[np.array([[541,249],[836,194],[836,815],[541,815]])],255)
tm=tuer>0; tmr=tm|tm[:, np.clip(1673-np.arange(1672),0,1671)]
save("tuer",t[190:818,540:836],(al*tm)[190:818,540:836],(512,1024)) # vor dem Freiraeumen der Mitte, sonst fehlt der Fluegel
al[:815,568:1104]=0 # zwischen den Tuermen nur Luft
save("tor",(t[8:925,80:1592]),(al*~tmr)[8:925,80:1592],(1024,768))
# Lichtteile: Deckkraft = Helligkeit
t=A(lade("11-lichtteile"))
def licht(n,x0,y0,x1,y1,gr,dicht=1.0):
    q=t[y0:y1,x0:x1]; a=np.clip((q.max(2)-10)/245*dicht,0,1); h,b=a.shape; x,y=netz(h,b); a*=ss(1-np.maximum(abs(x),abs(y)),0,.04); save(n,np.clip(q/np.maximum(q.max(2,keepdims=True)/255,.04),0,255)*np.minimum(1,.35+a[...,None]*1.2),a,gr)
licht("fluegel",60,5,680,415,(1024,672),1.7); licht("feder",840,120,1060,375,(256,256),1.6); licht("ring",1155,32,1573,450,(1024,1024),1.5)
licht("sonne",195,395,755,930,(1024,1024),1.5); licht("krone",905,515,1475,820,(1024,548),2.2)
# goldene Blase (Bild 2)
t=A(lade("02-zeichen")); cx,cy,r=836,402,172; q=t[cy-r:cy+r,cx-r:cx+r]; x,y=netz(2*r,2*r); save("goldblase",q,(1-ss(np.hypot(x,y),.93,.98)),(512,512))
# schwebende Insel (Bild 4)
b4=np.array(lade("04-tor"))[:,:,::-1].copy(); x0,y0,x1,y1=20,118,210,262; q=cv2.resize(b4[y0:y1,x0:x1],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
gm=np.full(q.shape[:2],cv2.GC_PR_BGD,np.uint8); P=lambda pts: np.array([[int((a-x0)*3),int((b-y0)*3)] for a,b in pts])
cv2.fillPoly(gm,[P([(36,172),(78,130),(150,130),(194,178),(192,196),(150,215),(118,250),(95,248),(60,215)])],cv2.GC_PR_FGD); cv2.fillPoly(gm,[P([(48,178),(80,168),(150,168),(182,184),(140,208),(112,238),(75,212)])],cv2.GC_FGD); cv2.fillPoly(gm,[P([(86,140),(144,140),(144,165),(86,165)])],cv2.GC_FGD); gm[:8]=gm[-8:]=0; gm[:,:8]=gm[:,-8:]=0
cv2.grabCut(q,gm,None,np.zeros((1,65)),np.zeros((1,65)),8,cv2.GC_INIT_WITH_MASK); a=cv2.GaussianBlur(np.isin(gm,(1,3)).astype(np.float32),(0,0),2); a=np.clip((a-.4)/.4,0,1); save("insel",q[:,:,::-1].astype(float),a,(512,388))
# ---- gemalt: Lichtsaeule, Strahlenkranz, Lichtband, Bodenrisse, Schein ----
R=np.random.default_rng(5)
x,y=netz(1024,512); l=np.interp(x[0],np.linspace(-1,1,60),R.uniform(.35,1,60)); fein=np.interp(x[0],np.linspace(-1,1,17),R.uniform(.5,1,17)); a=np.exp(-(x/.42)**2)*(.35+.65*l*fein)*.85+np.exp(-(x/.1)**2)*.5
a*=ss(1-abs(x),0,.35)*ss(1-y,0,.25); g=np.clip(np.exp(-(x/.16)**2),0,1)[...,None]; save("lichtsaeule",np.array([255,196,84])*(1-g)+np.array([255,250,228])*g,a)
x,y=netz(1024,1024); r=np.hypot(x,y); w=np.arctan2(y,x); s=np.zeros_like(r)
for k in range(34): d=np.angle(np.exp(1j*(w-R.uniform(0,6.283)))); s+=R.uniform(.25,1)*np.exp(-(d/R.uniform(.015,.07))**2)*(1-ss(r,.35,R.uniform(.6,1)))
save("strahlen",(255,214,120),np.clip(s,0,1)*(1-ss(r,.75,1))*.85+.6*np.exp(-(r/.2)**2))
x,y=netz(128,512); s=sum(R.uniform(.4,1)*np.exp(-((y-.35*np.sin(np.pi*x*k+R.uniform(0,6)))/.12)**2) for k in (1,2,3,1,2)); a=np.clip(.55*np.exp(-(y/.5)**2)+.5*s,0,1)*ss(1-abs(y),0,.3); g=np.clip(s,0,1)[...,None]; save("band",np.array([255,176,40])*(1-g)+np.array([255,246,200])*g,a)
N=1024; L=np.zeros((N,N),np.float32)
def riss(p,wi,la,d,tie):
    while la>0:
        s=R.uniform(16,44); wi2=wi+R.uniform(-.75,.75); q=(p[0]+s*np.cos(wi2),p[1]+s*np.sin(wi2)); cv2.line(L,tuple(map(int,p)),tuple(map(int,q)),1,max(1,int(round(d))),cv2.LINE_AA); p=q; la-=s; d*=.93
        if tie<2 and R.random()<.22: riss(p,wi+R.choice([-1,1])*R.uniform(.5,1),la*.5,d*.7,tie+1)
for k in range(9): riss((N/2,N/2),k*2*np.pi/9+R.uniform(-.2,.2),R.uniform(380,470),9,0)
x,y=netz(N,N); weit=cv2.GaussianBlur(L,(0,0),14); a=np.clip(L+1.6*weit+.7*cv2.GaussianBlur(L,(0,0),4),0,1)*(1-ss(np.hypot(x,y),.75,1)); g=np.clip(L,0,1)[...,None]; save("risse",np.array([255,170,30])*(1-g)+np.array([255,250,205])*g,a)
x,y=netz(256,256); r=np.hypot(x,y); save("schein",(255,226,150),np.exp(-(r/.38)**2)*(1-ss(r,.7,1)))
Image.open(O+"band.png").transpose(Image.ROTATE_90).save(O+"band2.png") # Roblox legt die Bildhoehe entlang des Beams
# Blendende Sonnenscheibe im Tor, Goldblitz
x,y=netz(512,512); r=np.hypot(x,y); g=(1-ss(r,.42,.62))[...,None]; save("glutsonne",np.array([255,186,60])*(1-g)+np.array([255,253,240])*g,np.clip((1-ss(r,.5,.6))+.75*np.exp(-((np.maximum(r,.5)-.5)/.17)**2),0,1)*(1-ss(r,.85,1)))
L=np.zeros((1024,512),np.float32); R=np.random.default_rng(21)
def ast(px,py,ende,d,schr):
    while py<ende:
        s=R.uniform(22,60); qx=px+R.uniform(-1,1)*38+schr; qx=min(max(qx,70),442); cv2.line(L,(int(px),int(py)),(int(qx),int(py+s)),1,max(1,int(round(d))),cv2.LINE_AA); px,py=qx,py+s
        if d>5 and R.random()<.3: ast(px,py,min(ende,py+R.uniform(120,300)),d*.45,R.choice([-1,1])*22)
ast(256,10,1005,9,0)
a=np.clip(L+1.5*cv2.GaussianBlur(L,(0,0),16)+.8*cv2.GaussianBlur(L,(0,0),5),0,1); g=np.clip(L+.4*cv2.GaussianBlur(L,(0,0),4),0,1)[...,None]; x,y=netz(1024,512); save("donner",np.array([255,190,70])*(1-g)+np.array([255,252,235])*g,a*ss(1-abs(x),0,.2)*ss(1-abs(y),0,.03))
# Vorschau auf Lila
ns="himmel wolken tunnel tor tuer fluegel feder ring sonne krone goldblase insel lichtsaeule strahlen band risse glutsonne donner".split(); V=Image.new("RGB",(4*320,5*250),(70,30,110))
for k,n in enumerate(ns): j=Image.open(O+n+".png"); j.thumbnail((310,240)); V.paste(j,(k%4*320+5,k//4*250+5),j)
V.save(O+"_vorschau.jpg",quality=88)
# Steinflaeche fuer die Saeulen: Ausschnitt aus Bild 9, kachelbar
q=A(lade("09-saeule"))[272:342,588:700]; q=np.concatenate([q,q[:,::-1]],1); q=np.concatenate([q,q[::-1]],0); Image.fromarray(q.astype(np.uint8)).resize((256,256),Image.LANCZOS).save(O+"stein.png"); print(q.mean((0,1)))
