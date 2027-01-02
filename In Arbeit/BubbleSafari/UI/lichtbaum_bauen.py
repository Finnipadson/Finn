# Bilder der DIVINE BREATH "Baum aus Licht" (UI/lichtbaum/): aus den Bildern des Users (Konzepte/blasen-divine-baum) ausgeschnitten, Himmel und Wolken gemalt. Aufruf im Ordner UI: python lichtbaum_bauen.py
import sys, numpy as np
sys.path.append("../../HighlightCutter/.venv/Lib/site-packages"); import cv2
from PIL import Image
Q="../Konzepte/blasen-divine-baum/bild-"; O="lichtbaum/"; G=np.random.default_rng(8); P2=2*np.pi
def lade(n): return np.asarray(Image.open(Q+n+".webp").convert("RGB")).astype(float)
def save(n,rgb,a=None):
    c=np.clip(rgb,0,255) if np.ndim(rgb)==3 else np.ones(a.shape+(3,))*np.array(rgb)
    if a is None: i=Image.fromarray(c.astype(np.uint8))
    else: i=Image.fromarray(np.dstack([c,np.clip(a,0,1)*255]).astype(np.uint8))
    i.save(O+n+".png",optimize=True); print(n,i.size)
def ss(x,a,b): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def netz(h,w): y,x=np.mgrid[0:h,0:w]; return (x+.5)/w*2-1,(y+.5)/h*2-1
def gross(t,w,h): return np.clip(cv2.resize(t.astype(np.float32),(w,h),interpolation=cv2.INTER_LANCZOS4),0,255)
def rampe(h,st): return np.stack([np.interp(h,[s[0] for s in st],[s[1][i] for s in st]) for i in range(3)],-1)
def licht(q,dicht=1.15): mx=q.max(2); a=np.clip((mx-7)/248*dicht,0,1); return np.clip(q/np.maximum(mx[...,None]/255,.05),0,255),a
def fuellen(q,m,n=40): # Farben ueber den Rand hinaus ziehen, damit keine dunkle Kante bleibt
    q=q.copy(); w=m.astype(np.float32); c=q*w[...,None]
    for _ in range(n):
        c2=cv2.blur(c,(5,5)); w2=cv2.blur(w,(5,5)); neu=(w<.5)&(w2>.02); c[neu]=c2[neu]/w2[neu][:,None]; w[neu]=1
    return c
def fest(t,w,h,grenze=34): # fester Gegenstand: Umriss hart, innen deckend
    q=gross(t,w,h); m=(cv2.GaussianBlur(q.max(2).astype(np.float32),(0,0),1.2)>grenze).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); kern=cv2.erode(m,np.ones((5,5),np.uint8))
    return fuellen(q,kern),cv2.GaussianBlur(m.astype(np.float32),(0,0),1.3)
T=lade("06-teile")
bl,blm=fest(T[22:472,99:549],512,512); blatt,blattm=fest(T[30:455,990:1198],256,512); kn,knm=fest(T[88:432,632:852],256,400); petal,pem=fest(T[130:362,1290:1592],256,196)
save("bluete",bl,blm); save("blatt",blatt,blattm)
# Bluetenblatt aufrecht stellen
M=cv2.getRotationMatrix2D((128,98),52,.86); M[:,2]+=(0,30); pr=cv2.warpAffine(petal.astype(np.float32),M,(256,256),borderMode=cv2.BORDER_REPLICATE); pm=cv2.warpAffine(pem.astype(np.float32),M,(256,256)); save("petal",pr,pm)
# ---- Atlas fuer die Modelle: Bluete | Blatt Knospe | Holzfarben (u hell, v warm) | Goldadern (in der Hoehe nahtlos) ----
A=np.zeros((1024,1024,3)); E=np.zeros((1024,1024))
def rein(x,y,c,e): h,w=c.shape[:2]; A[y:y+h,x:x+w]=c; E[y:y+h,x:x+w]=e
rein(0,0,fuellen(bl,blm>.9,90),.42); rein(512,0,fuellen(blatt,blattm>.9,60)*1.08,np.clip(gross(blatt,256,512).max(2)/255,.35,1)*.95); rein(768,0,fuellen(kn,knm>.9,60),.42)
u=np.linspace(0,1,256)
kalt=rampe(u,[(0,(74,62,92)),(.3,(132,108,126)),(.55,(190,162,158)),(.8,(232,208,190)),(1,(255,240,222))]); warm=rampe(u,[(0,(120,62,30)),(.3,(190,110,50)),(.55,(238,166,92)),(.8,(255,212,142)),(1,(255,242,206))])
H=np.zeros((256,256,3)); 
for j in range(256): H[j]=kalt*(1-j/255)+warm*j/255
rein(0,512,H,(.16+.34*np.linspace(0,1,256)[:,None])*np.ones((1,256)))
B,Hh=256,512; l=np.linspace(0,1,Hh,endpoint=False)[:,None]; q=np.linspace(-1,1,B)[None]; f=np.zeros((Hh,B))
for j in range(16):
    p=G.uniform(-.8,.8)+G.uniform(.05,.16)*np.sin(P2*(l*G.integers(1,3)+G.random()))+.05*np.sin(P2*(l*4+G.random())); f+=G.uniform(.4,1)*np.exp(-((q-p)/G.uniform(.03,.09))**2)*(.6+.4*np.sin(P2*(l*G.integers(1,4)+G.random())))
f=np.clip(f*.8,0,1); rein(256,512,rampe(f,[(0,(206,112,20)),(.3,(246,164,40)),(.65,(255,214,96)),(1,(255,250,216))]),.7+.3*f)
save("atlas",A); m=np.clip(E*255,0,255); save("atlas_licht",np.dstack([m]*3))
# ---- Lichtteile ----
c,a=licht(gross(T[612:742,785:1327],1024,246),1.25); x,y=netz(246,1024); save("faden",np.rot90(c),np.rot90(a*(1-ss(abs(x),.93,1))*(1-ss(abs(y),.85,1))))
c,a=licht(gross(T[540:815,1392:1596],380,512),1.2); x,y=netz(512,380); s=np.zeros((512,512,3)); sa=np.zeros((512,512)); s[:,66:446]=c; sa[:,66:446]=a*(1-ss(np.maximum(abs(x),abs(y)),.8,1)); save("samen",s,sa)
# Wurzelstueck: gerade Lichtader mit Glut, in der Laenge nahtlos
Hh,B=512,128; l=np.linspace(0,1,Hh,endpoint=False)[:,None]; q=np.linspace(-1,1,B)[None]; p=.1*np.sin(P2*l)+.05*np.sin(P2*(3*l+.3)); k=np.exp(-((q-p)/(.17+.04*np.sin(P2*(2*l+.2))))**4); g=np.exp(-((q-p)/.45)**2)*(1-ss(abs(q),.7,1))
save("wurzel",rampe(np.clip(k*.85+g*.2+.15*k*np.sin(P2*(5*l+.1)),0,1),[(0,(255,150,30)),(.4,(255,186,60)),(.8,(255,232,140)),(1,(255,250,214))]),np.clip(k+g*.5,0,1))
# ---- Blase aus Bild 5 ----
Bl=lade("05-geschenk"); cx,cy,R=1031,374,266; t=gross(Bl[cy-R-6:cy+R+6,cx-R-6:cx+R+6],1024,1024); x,y=netz(1024,1024); x=x*(R+6)/R; y=y*(R+6)/R; rr=np.hypot(x,y)
ruhig=cv2.GaussianBlur(t.astype(np.float32),(0,0),60); mx=np.clip(t-np.array((70,84,104.)),0,255).max(2); al=np.clip((mx-14)/150,0,1)*ss(rr,.66,.86); rand=.6*np.exp(-((rr-.975)/.02)**2)
save("blasenrand",np.clip(t*(1.08+.2*al[...,None]),0,255),np.maximum(al,rand)*(1-ss(rr,.985,1.01)))
w=np.clip((t[...,0]*.55+t[...,1]*.55-t[...,2]*.95)-34,0,255)/120; w*=ss(rr,.36,.5)*(1-ss(rr,.84,.95)); w=cv2.GaussianBlur(np.clip(w,0,1).astype(np.float32),(0,0),1.2); save("blaseninnen",rampe(w,[(0,(255,170,50)),(.5,(255,214,110)),(1,(255,250,220))]),w*1.1)
# ---- Wolkenmeer: Hoehenfeld aus runden Haufen, Spalte fuer Spalte von vorn nach hinten gezeichnet, Licht von der Sonne am Horizont ----
N=1024
def rausch(n,saat,gross_=N): z=np.random.default_rng(saat).random((n,n)).astype(np.float32); z=np.pad(z,2,mode="wrap"); k=gross_/n; M=np.float32([[k,0,-1.5*k],[0,k,-1.5*k]]); return cv2.warpAffine(z,M,(gross_,gross_),flags=cv2.INTER_CUBIC)
def zellen(n,saat): # runde Kuppen dicht an dicht (kachelbar)
    g=np.random.default_rng(saat); y,x=np.mgrid[0:N,0:N].astype(np.float32)/N*n; i,j=np.floor(y).astype(int),np.floor(x).astype(int); oy,ox=g.random((2,n,n)); gr=g.uniform(.55,1.1,(n,n)); h=np.zeros((N,N),np.float32)
    for a in (-1,0,1):
        for b in (-1,0,1): p,q=(i+a)%n,(j+b)%n; d=((i+a+oy[p,q]-y)**2+(j+b+ox[p,q]-x)**2)/gr[p,q]**2; h=np.maximum(h,np.sqrt(np.clip(1.25-d,0,None))*gr[p,q])
    return h
HF=.9*rausch(6,1)+.62*zellen(9,2)*rausch(7,9).clip(.15,1)+.33*zellen(22,3)+.17*zellen(48,4)+.085*zellen(104,5)+.045*rausch(200,6); HF=cv2.GaussianBlur(HF,(0,0),1); HF-=HF.mean()
def meer(W,Hh,oeff,horiz,hoch,skala,sonne,nach=0.,weit=240.,leer=None): # gibt Farbe und Deckung
    C=np.zeros((Hh,W,3)) if leer is None else leer.copy(); Al=np.zeros((Hh,W)); tief=np.full(W,Hh); wi=(np.arange(W)+.5)/W*2-1; f=1/np.tan(oeff/2); sp=np.arange(Hh)[:,None]
    z=.55; gy,gx=np.gradient(HF); 
    while z<weit:
        X=wi/f*z*(W/W); Y=z; u=((X*skala+nach)*N).astype(int)%N; v=int(Y*skala*N)%N; h=HF[v,u]; s=horiz*Hh-(h*.95-hoch)/z*f*W/2
        nx,ny=gx[v,u]*26,gy[v,u]*26; w=wi/f-sonne; L=.47-.5*ny*np.exp(-(w/1.1)**2)-.30*np.sign(w)*np.minimum(1,abs(w)*2)*nx*-1*-1+.34*h; warm=np.exp(-(w/.85)**2)
        L=np.clip(L*(.5+.55*warm),0,1); dunst=1-np.exp(-z/34); c=rampe(L,WOL); fern=np.array((92,84,132.))*(1-warm[:,None])+np.array((255,176,116.))*warm[:,None]; c=c*(1-.72*dunst)+fern*.72*dunst
        si=np.maximum(0,s.astype(int)); m=(sp>=si)&(sp<tief); 
        if m.any(): yy,xx_=np.nonzero(m); C[yy,xx_]=c[xx_]; Al[yy,xx_]=1
        tief=np.minimum(tief,si); z*=1.0045
    return C,Al,tief
WOL=[(0,(18,26,60)),(.25,(40,50,98)),(.45,(84,80,130)),(.62,(160,114,134)),(.78,(238,160,122)),(.92,(255,208,146)),(1,(255,240,200))]
W,Hh=2048,1024; y=np.linspace(0,1,Hh)[:,None]*np.ones((1,W)); xx=np.linspace(0,1,W)[None]*np.ones((Hh,1)); sx=.69; FL=np.tile(rausch(8,11,512)*.5+rausch(16,12,512)*.3+rausch(40,13,512)*.2,(1,1))
S=rampe(y,[(0,(9,18,48)),(.2,(17,32,76)),(.34,(54,54,112)),(.43,(150,86,110)),(.48,(244,142,82)),(.5,(255,194,112)),(1,(255,180,110))]); d=np.hypot((xx-sx)*2,(y-.48)*1.15)
nah=np.exp(-(abs(xx-sx)/.3)**2)[...,None]; S2=rampe(y,[(0,(9,18,48)),(.25,(18,32,78)),(.42,(44,56,112)),(.5,(104,88,128)),(1,(90,80,120))]); S=S*nah+S2*(1-nah); S+=np.exp(-(d/.1)**2)[...,None]*np.array((120,90,50.))+np.exp(-(d/.024)**2)[...,None]*220
for _ in range(46): # lange Schleierwolken
    px,py,br,ho=G.random(),G.uniform(.12,.45),G.uniform(.05,.2),G.uniform(.004,.014); n=FL[(np.arange(Hh)[:,None]*3)%512,(np.arange(W)[None])%512]; a=np.exp(-((xx-px)/br)**2-((y-py-.012*(n-.5))/ho)**2)*ss(n,.3,.6)*.75; l=np.exp(-((px-sx)/.25)**2)*ss(py,.15,.45); c=np.array((34,44,88.))*(1-l)+np.array((255,160,100.))*l; S=S*(1-a[...,None])+c*a[...,None]
bx=(xx-.635)/.085; berg=.505-.088*np.clip(1-abs(bx)**.85,0,1)+.02*(FL[200,(np.arange(W)*2)%512]-.5)[None]*np.clip(1-abs(bx),0,1); m=ss(y-berg,-.0008,.0012)*(y<.52); sch=ss(FL[(np.arange(Hh)[:,None]*2)%512,(np.arange(W)[None]*3)%512]+(bx*.5),.35,.75)[...,None]; S=S*(1-m[...,None])+(np.array((44,50,92.))*(1-sch)+np.array((96,76,112.))*sch)*m[...,None]
C,Al,_=meer(W,Hh,2.1,.5,1.0,.085,(sx*2-1)*np.tan(1.05),leer=S); save("himmel",cv2.GaussianBlur(C.astype(np.float32),(0,0),.7))
# Wolkenbank vorn und einzelne Wolken: Ausschnitte aus den Bildern des Users mit weichem, zerfranstem Rand
def franse(h,w,k=.3): x,y=netz(h,w); n=cv2.resize(FL.astype(np.float32),(w,h))-.5; return 1-ss(np.hypot(x,y)+n*k*2,.5,.95)
B4,B3=lade("04-ueber-der-welt"),lade("03-aufstieg")
t=B4[690:941,640:1672]; t=np.concatenate([t,t[:,::-1]],1); t=gross(t,2048,512); x,y=netz(512,2048); n=cv2.resize(FL.astype(np.float32),(2048,512))-.5; save("wolkenbank",t,ss(y+.9*n,-.75,-.25)*(1-ss(abs(x),.85,1)))
for i,(b,x0,y0,w,h) in enumerate(((B4,870,790,520,151),(B3,1240,330,300,150),(B4,1290,650,382,150))): q=gross(b[y0:y0+h,x0:x0+w],768,384); save(f"wolke{i+1}",q,franse(384,768))
n=["bluete","blatt","petal","samen","faden","wurzel","blasenrand","blaseninnen","wolke1","wolke2","wolke3","wolkenbank","himmel","atlas","atlas_licht"]; V=Image.new("RGB",(5*330,3*330),(34,60,84))
for i,a in enumerate(n): p=Image.open(O+a+".png").convert("RGBA"); p.thumbnail((326,326)); V.paste(p,(i%5*330,i//5*330),p)
V.save(O+"vorschau.jpg")

# Wolken passend zum lila Abendhimmel: Schatten lila statt tuerkis, Raender laufen weich aus, Bank ohne die goldenen Blaetter am Bildrand (im Spiel liegen mehrere ueberlappend nebeneinander)
def abendwolken():
    import numpy as np
    from PIL import Image
    def lila(a):
        c=a[...,:3]/255; l=np.clip((c@np.array([.45,.35,.2]))*1.75,0,1)**.8; warm=np.clip((c[...,0]-c[...,2])*1.7+.3,0,1)[...,None]
        dunkel=np.array([.17,.12,.36])+(np.array([1,.8,1])-np.array([.17,.12,.36]))*l[...,None]
        return 255*np.clip(dunkel*(1-warm)+np.clip(c**.66*np.array([1.1,1,1.06]),0,1)*warm,0,1)
    def rand(a,bx,bu,bo=0):
        h,n=a.shape[:2]; x=np.minimum(np.arange(n),np.arange(n)[::-1])/(n*bx); y=(h-1-np.arange(h))/(h*bu); w=lambda f:(lambda g:g*g*(3-2*g))(np.clip(f,0,1))
        a[...,3]*=w(x)[None]*w(y)[:,None]*(w(np.arange(h)/(h*bo))[:,None] if bo else 1)
    a=np.asarray(Image.open("lichtbaum/wolkenbank.png").convert("RGBA")).astype(float)[:,210:-210].copy(); a[...,:3]=lila(a); rand(a,.16,.25)
    Image.fromarray(a.astype("uint8")).resize((1600,512)).save("lichtbaum/bank2.png")
    for k in (1,3):
        b=np.asarray(Image.open(f"lichtbaum/wolke{k}.png").convert("RGBA")).astype(float).copy(); b[...,:3]=lila(b); rand(b,.1,.12,.1)
        Image.fromarray(b.astype("uint8")).save(f"lichtbaum/wolke{k}b.png")
abendwolken()
