# Bilder der grossen DIVINE BREATH (UI/lichtgott/): aus den Bildern des Users (Konzepte/blasen-divine) ausgeschnitten, dazu gemalte Teile. Aufruf im Ordner UI: python lichtgott_bauen.py
import sys, numpy as np
sys.path.append("../../HighlightCutter/.venv/Lib/site-packages"); import cv2
from PIL import Image, ImageDraw
Q="../Konzepte/blasen-divine/bild-"; O="lichtgott/"; G=np.random.default_rng(8); P2=2*np.pi
def lade(n): return np.asarray(Image.open(Q+n+".webp").convert("RGB")).astype(float)
def save(n,rgb,a):
    a=np.clip(a,0,1); c=np.clip(rgb,0,255) if np.ndim(rgb)==3 else np.ones(a.shape+(3,))*np.array(rgb)
    i=Image.fromarray(np.dstack([c,a*255]).astype(np.uint8)); i.save(O+n+".png",optimize=True); print(n,i.size)
def ss(x,a,b): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def netz(h,w): y,x=np.mgrid[0:h,0:w]; return (x+.5)/w*2-1,(y+.5)/h*2-1
def gross(t,w,h): return cv2.resize(t.astype(np.float32),(w,h),interpolation=cv2.INTER_LANCZOS4)
def rampe(h,st): return np.stack([np.interp(h,[s[0] for s in st],[s[1][i] for s in st]) for i in range(3)],-1)
def licht(q,dicht=1.15): q=np.clip(q,0,255); mx=q.max(2); a=np.clip((mx-7)/248*dicht,0,1); return np.clip(q/np.maximum(mx[...,None]/255,.05),0,255),a
# ---- Lichtgott und Hand: Farben wie in Bild 2 (Maske hell beige, Kanten weissgold) ----
T=lade("07-gott-und-hand"); HAUT=[(0,(60,36,40)),(.3,(122,84,62)),(.46,(186,140,88)),(.6,(232,182,104)),(.78,(255,222,144)),(1,(255,250,222))]
def figur(n,x0,y0,x1,y1,w,h,alpha):
    q=np.clip(gross(T[y0:y1,x0:x1],w,h),0,255); L=(q@np.array((.35,.5,.15)))/255; L=np.clip((L-.08)/.8,0,1)
    weich=cv2.GaussianBlur(L.astype(np.float32),(0,0),1.1); L=np.clip(weich+(L-weich)*1.5,0,1); c=rampe(L,HAUT)
    hg=q.max(2)<46; c[hg]=(255,214,130)                                        # Hintergrund goldig, falls das Modell etwas uebersteht
    save(n,c,alpha(*netz(h,w)))
def koerper(x,y): yy=(y+1)/2; return np.where(yy<.64,1,1-.25*ss(yy,.64,.74))*(1-ss(yy,.78,.985))
figur("gott",40,75,1146,849,1024,1024,koerper)
figur("hand",1115,90,1629,816,768,1024,lambda x,y:1-ss((y+1)/2,.8,.985))
# ---- gemalte Lichtteile, 4-fach gezeichnet ----
S=4; N=1024
def blatt(): i=Image.new("RGBA",(N*S,N*S),(0,0,0,0)); return i,ImageDraw.Draw(i)
def fertig(n,i,schein=9,stark=.5):
    a=np.asarray(i.resize((N,N),Image.LANCZOS)).astype(float); al=a[...,3]/255; g=cv2.GaussianBlur(al,(0,0),schein); A=np.maximum(al,np.clip(g*stark*1.6,0,.6)); x,y=netz(N,N)
    c=np.where(al[...,None]>.02,a[...,:3],np.array((255,196,84.))); save(n,c*al[...,None]+np.array((255,196,84.))*(1-al[...,None]),A*(1-ss(np.hypot(x,y),.97,1)))
pt=lambda r,w:(N*S/2+r*N*S/2*np.cos(w),N*S/2+r*N*S/2*np.sin(w))
HELL,GOLD,TIEF=(255,246,204,255),(255,214,110,255),(238,166,52,255)
i,d=blatt()                                                                    # Strahlenkranz: 28 Lichtklingen, abwechselnd lang und kurz
for k in range(28):
    w=k/28*P2-np.pi/2; l=(.95,.84,.89,.84)[k%4]; r0=.5 if k%2==0 else .53; m=r0+.17; b=.034
    for s,f in ((1,GOLD),(-1,HELL)): d.polygon([pt(r0,w),pt(m,w+s*b/m),pt(l,w)],fill=f)
    d.line([pt(r0+.02,w),pt(l-.04,w)],fill=(255,255,240,255),width=S*2)
fertig("klingen",i,10,.45)
def raute(d,r,w,g,innen=True):
    c=pt(r,w); g*=N*S/2
    for q,f in ((1,GOLD),(.68,TIEF),(.42,HELL)) if innen else ((1,GOLD),): d.polygon([(c[0],c[1]-g*q),(c[0]+g*q,c[1]),(c[0],c[1]+g*q),(c[0]-g*q,c[1])],fill=f)
def bogen(d,r,a,b,br,f=GOLD): R=r*N*S/2; c=N*S/2; d.arc([c-R,c-R,c+R,c+R],np.degrees(a),np.degrees(b),fill=f,width=int(br*S))
i,d=blatt(); bogen(d,.93,0,P2,3.2)                                             # duenner Goldring mit vier Rauten und Winkeln
for k in range(4):
    w=k*P2/4; raute(d,.93,w,.052)
    for j in range(3):
        r=.845-.03*j; u=np.array((np.cos(w),np.sin(w))); v=np.array((-u[1],u[0])); z=lambda a,b:tuple((1+u*a+v*b)*N*S/2); d.line([z(r+.035,-.045),z(r,0),z(r+.035,.045)],fill=GOLD,width=S*3)
fertig("goldring",i,7,.5)
i,d=blatt()                                                                    # Bodenkreis wie im Bild: Ringe mit Luecken, Kreuz, Rauten
bogen(d,.92,0,P2,7); 
for r,l,br in ((.79,.1,6),(.6,.19,6),(.385,.2,6)):
    for k in range(4): bogen(d,r,k*P2/4+l,(k+1)*P2/4-l,br)
for k in range(4):
    w=k*P2/4; d.line([pt(.6,w),pt(.4,w)],fill=GOLD,width=S*9); d.line([pt(.88,w),pt(.62,w)],fill=GOLD,width=S*3); raute(d,.9,w,.088)
    w2=w+P2/8; d.line([pt(.79,w2),pt(.62,w2)],fill=GOLD,width=S*3); d.line([pt(.52,w2),pt(.4,w2)],fill=GOLD,width=S*3); raute(d,.8,w2,.05)
    for s in (-1,1): a=w+s*.19; d.line([pt(.63,a),pt(.57,a)],fill=GOLD,width=S*4)
raute(d,0,0,.2); fertig("kreis",i,9,.55)
# ---- Kristallfeder der Fluegel: oben Kiel, unten Spitze; weiss -> bernstein, durchsichtige Spitze mit hellen Kanten ----
H,B=768,192; a=Image.new("L",(B*S,H*S)); d=ImageDraw.Draw(a); L=[(.5,0),(.66,.02),(.86,.22),(.93,.5),(.84,.74),(.5,.998),(.2,.8),(.07,.52),(.15,.2),(.36,.02)]; P=[(x*B*S,y*H*S) for x,y in L]; d.polygon(P,fill=255); m=np.asarray(a.resize((B,H),Image.LANCZOS))/255.
F=Image.new("L",(B*S,H*S)); d=ImageDraw.Draw(F); K=[(.5,0),(.5,.26),(.56,.55),(.5,.998)]; kk=[(x*B*S,y*H*S) for x,y in K]
fl=[([P[0],P[1],P[2],kk[1]],150),([P[2],P[3],kk[2],kk[1]],96),([P[3],P[4],kk[2]],168),([P[4],P[5],kk[2]],120),([P[0],P[9],P[8],kk[1]],205),([P[8],P[7],kk[2],kk[1]],225),([P[7],P[6],kk[2]],176),([P[6],P[5],kk[2]],210)]
for q,v in fl: d.polygon(q,fill=v)
f=np.asarray(F.resize((B,H),Image.LANCZOS))/255.; li=Image.new("L",(B*S,H*S)); d=ImageDraw.Draw(li); d.line(kk,fill=255,width=S*3)
for q,_ in fl: d.line(q+[q[0]],fill=150,width=S*2)
d.line(P+[P[0]],fill=255,width=S*6); li=np.asarray(li.resize((B,H),Image.LANCZOS))/255.; y=np.linspace(0,1,H)[:,None]*np.ones((1,B))
g=rampe(y,[(0,(255,226,150)),(.14,(255,246,222)),(.42,(250,244,244)),(.62,(255,214,150)),(.82,(240,164,70)),(1,(255,196,96))]); c=g*(.72+.42*f[...,None]); c=c*(1-li[...,None]*.85)+np.array((255,240,196))*li[...,None]*.85
save("kristall",c,m*np.maximum(rampe(y,[(0,(1,)*3),(.5,(.98,)*3),(.78,(.74,)*3),(1,(.62,)*3)])[...,0]*(.86+.14*f),li*.95))
# ---- lose Feder, Goldstaub aus Bild 6 ----
Z=lade("06-lichtteile"); c,a=licht(gross(Z[18:424,228:358],256,768),1.2); save("federchen",c,a*ss(1-np.maximum(*map(abs,netz(768,256))),0,.05))
c,a=licht(gross(Z[478:868,1085:1575],512,512),1.25); save("staub",c,a*ss(1-np.maximum(*map(abs,netz(512,512))),0,.12))
# ---- Goldfluss: duenne Lichtfaeden, in der Hoehe nahtlos ----
H,B=1024,256; l=np.linspace(0,1,H,endpoint=False)[:,None]; q=np.linspace(-1,1,B)[None]; f=np.zeros((H,B)); k=np.zeros((H,B))
for j in range(46):
    p=G.uniform(-.72,.72)+G.uniform(.03,.13)*np.sin(P2*(l*G.integers(1,3)+G.random()))+.05*np.sin(P2*(l*3+G.random())); z=G.uniform(.2,1)*(.5+.5*np.sin(P2*(l*G.integers(1,4)+G.random())))**1.3
    f+=z*np.exp(-((q-p)/G.uniform(.008,.03))**2); k+=.16*z*np.exp(-((q-p)/.12)**2)
r=1-ss(abs(q),.55,1); h=np.clip(f*.75+k*.5,0,1)*r; save("fluss",rampe(h,[(0,(255,150,36)),(.4,(255,196,84)),(.75,(255,232,150)),(1,(255,252,226))]),np.clip(f*.8+k*.55,0,1)*r)
# ---- Blase aus Bild 5: Regenbogenrand und Goldbaender innen ----
Bl=lade("05-blase"); cx,cy,R=914,498,292
t=Bl[cy-R-6:cy+R+6,cx-R-6:cx+R+6]; t=gross(t,1024,1024); x,y=netz(1024,1024); x=x*(R+6)/R; y=y*(R+6)/R; rr=np.hypot(x,y); grund=np.array((40,38,92.))
m=ss(-y,-.12,.12)[...,None]; o=t*m+t[::-1,::-1]*(1-m)                           # unten scheint der Zaun durch: obere Haelfte gedreht
mx=np.clip(o-grund*1.02,0,255).max(2); al=np.clip((mx-6)/165,0,1); c=np.clip(o*(1+.25*al[...,None]),0,255); schnitt=1-ss(rr,.985,1.01)
save("blasenrand",c,np.maximum(al*ss(rr,.62,.84),.55*np.exp(-((rr-.975)/.018)**2))*schnitt)
w=np.clip(t[...,0]*.6+t[...,1]*.5-t[...,2]*.5-26,0,255)/150; w=np.clip(w-.1*ss(y,.3,.7),0,1); save("blaseninnen",rampe(w**.9,[(0,(255,150,40)),(.45,(255,200,92)),(1,(255,246,206))]),w*1.15*(1-ss(rr,.72,.9))*(1-ss(y,.5,.72)))
# ---- Farbkarte des Wolkenwirbels: u = Helligkeit, v = kalt (oben) -> violett -> gold (unten) ----
u=np.linspace(0,1,256); k1=rampe(u,[(0,(10,11,44)),(.35,(26,38,116)),(.65,(58,86,190)),(.85,(122,142,226)),(1,(190,196,246))]); k2=rampe(u,[(0,(14,9,46)),(.35,(46,28,112)),(.65,(104,70,184)),(.85,(168,128,222)),(1,(228,190,240))]); k3=rampe(u,[(0,(46,30,84)),(.35,(138,86,112)),(.65,(232,164,108)),(.85,(255,214,142)),(1,(255,246,208))])
K=np.zeros((256,256,3))
for j in range(256): q=j/255*2; K[j]=k1*(1-q)+k2*q if q<1 else k2*(2-q)+k3*(q-1)
save("wolkenkarte",K,np.ones((256,256)))
n=["gott","hand","klingen","goldring","kreis","kristall","federchen","staub","fluss","blasenrand","blaseninnen","wolkenkarte"]; V=Image.new("RGB",(6*260,520),(34,36,84))
for i,a in enumerate(n): p=Image.open(O+a+".png"); p.thumbnail((256,256)); V.paste(p,(i%6*260,i//6*260),p)
V.save(O+"vorschau.jpg")
