# Bilder der neuen Szene "Dimensionsbruch" (UI/dimension/): Riss im Himmel mit Riesenauge, schwarzes Loch, Welten-Scherben (aus den Biom-Bildern des Users), Glas. Aufruf im Ordner UI: python szene_dimension2_bauen.py
import sys, numpy as np
sys.path.append("../../HighlightCutter/.venv/Lib/site-packages"); import cv2 # OpenCV liegt nur dort
from PIL import Image, ImageDraw
O="dimension/"; ns=[]; G=np.random.default_rng(21); N=1024
def ss(x,a,b): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def bl(a,s): return cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def save(n,rgb,a): i=Image.fromarray(np.dstack([np.clip(rgb,0,255) if np.ndim(rgb)==3 else np.ones(a.shape+(3,))*np.array(rgb),np.clip(a,0,1)*255]).astype(np.uint8)); i.save(O+n+".png",optimize=True); ns.append(n); print(n,i.size)
def rausch(h,b,f,okt=5,saat=1):
    q=np.random.default_rng(saat); s=np.zeros((h,b),np.float32); a=1
    for o in range(okt): k=f*2**o; s+=a*cv2.resize(q.random((k+2,int(k*b/h)+2)).astype(np.float32),(b,h),interpolation=cv2.INTER_CUBIC); a*=.52
    return (s-s.min())/(s.max()-s.min())
y,x=np.mgrid[0:N,0:N]; X,Y=(x+.5)/N*2-1,(y+.5)/N*2-1
# ---- Riss: senkrechter, gezackter Spalt; Bildhoehe = ganze Risshoehe ----
zy=np.linspace(-.95,.95,17); kante=[]
for s in (-1,1):
    k=[]
    for i,v in enumerate(zy): b=.40*(1-abs(v/.95)**1.5)**.9; k.append((s*max(0,b*(1+(.26 if (i+(s>0))%2 else -.2)*G.uniform(.6,1.2))),v+G.uniform(-.03,.03)*(0<i<16)))
    kante.append(k)
poly=kante[0]+kante[1][::-1]; F=4; P=lambda p:[((a+1)*N*F/2,(b+1)*N*F/2) for a,b in p]
def malen(f): i=Image.new("L",(N*F,N*F)); f(ImageDraw.Draw(i)); return np.asarray(i.resize((N,N),Image.LANCZOS)).astype(np.float32)/255
maske=malen(lambda d:d.polygon(P(poly),fill=255))
n1,n2=rausch(N,N,3,6,3),rausch(N,N,6,5,8); innen=np.dstack([18+120*n1**2.4+90*n2**5,6+30*n1**3+60*n2**6,46+190*n1**1.8+80*n2**4]); innen*=(.55+.75*n2)[...,None]
st=np.zeros((N,N)); st[G.integers(0,N,260),G.integers(0,N,260)]=G.uniform(.4,1,260); innen+=(np.clip(st+bl(st,1.3)*9,0,1)*230)[...,None]
rand=np.clip(maske-bl(maske,20),0,1)*2.2; innen=innen*(1-.5*bl(maske,60)[...,None]*0)+rand[...,None]*np.array((210,90,255)); save("spalt",innen,maske)
aeste=[]
def ast(a,b,w,l,d,t=0):
    n=max(3,int(l/.07)); 
    for i in range(n):
        w2=w+G.uniform(-.8,.8); st=l/n*G.uniform(.7,1.3); c,e=a+st*np.cos(w2),b+st*np.sin(w2)
        if max(abs(c),abs(e))>.96: return
        aeste.append(((a,b),(c,e),d*(1-i/n)**.8)); a,b=c,e
        if t<2 and G.random()<.4: ast(a,b,w+G.choice([-1,1])*G.uniform(.5,1),l*(1-i/n)*.6,d*.6,t+1)
for s,k in zip((-1,1),kante):
    for i in range(1,16,2): ast(*k[i],(np.pi if s<0 else 0)+G.uniform(-.7,.7),G.uniform(.25,.6),13)
def lin(d):
    d.line(P(poly+poly[:2]),fill=255,width=30,joint="curve")
    for a,b,w in aeste: d.line(P([a,b]),fill=255,width=max(3,int(w)))
L=malen(lin); g=np.clip(L+1.4*bl(L,5)+1.7*bl(L,16)+1.5*bl(L,44),0,1)*(1-ss(np.maximum(abs(X),abs(Y)),.9,1)); w=np.clip(L*1.1+bl(L,3)*.6,0,1)[...,None]; save("kante",np.array((186,70,255))*(1-w)+255*w,g)
# erster duenner Sprung in der Luft (waechst in Schlaegen): gleiche Hoehe, sehr schmal
aeste.clear(); mit=[((a[0]+b[0])/2*.35+G.uniform(-.045,.045),a[1]) for a,b in zip(*kante)]
for i in range(1,16): ast(*mit[i],G.choice([0,np.pi])+G.uniform(-.9,.9),G.uniform(.12,.4),11)
def lin2(d):
    for i in range(16): d.line(P(mit[i:i+2]),fill=255,width=int(10+34*np.sin(np.pi*(i+.5)/16)))
    for a,b,w in aeste: d.line(P([a,b]),fill=255,width=max(3,int(w)))
L=malen(lin2); g=np.clip(L+1.3*bl(L,5)+1.5*bl(L,16)+1.1*bl(L,40),0,1)*(1-ss(np.maximum(abs(X),abs(Y)),.9,1)); w=np.clip(L*1.1+bl(L,3)*.6,0,1)[...,None]; save("sprungduenn",np.array((186,70,255))*(1-w)+255*w,g)
# ---- Riesenauge hinter dem Riss: Iris hell (wird im Spiel eingefaerbt), vom Spalt beschnitten; Pupille einzeln ----
r=np.hypot(X/.40,(Y)/.40); wi=np.arctan2(Y,X); fa=.5+.5*np.sin(wi*46+6*rausch(N,N,8,3,5)); fb=.5+.5*np.sin(wi*17+9*n1)
iris=(.30+.45*fa*fb+.55*np.exp(-((r-.42)/.18)**2)+.35*np.exp(-((r-.92)/.06)**2))*(1-ss(r,.95,1)); hof=np.exp(-np.clip(r-1,0,9)*3.2)*.5*(r>1)
save("iris",np.clip((iris+hof)[...,None]*255*np.ones(3)+60*np.exp(-((r-.4)/.16)**2)[...,None],0,255),np.clip(np.maximum(1-ss(r,.96,1),hof*1.2),0,1)*np.clip(bl(maske,1.2),0,1))
pw=.17*np.clip(1-abs(Y/.86),0,1)**.62; p=1-ss(abs(X)-pw,0,.02); save("pupille",(8,2,18),p*(abs(Y)<.88))
# ---- schwarzes Loch ----
B,H=1536,1024; y,x=np.mgrid[0:H,0:B]; X2,Y2=((x+.5)/B*2-1)*1.5,(y+.5)/H*2-1
kipp=np.deg2rad(-9); u,v=X2*np.cos(kipp)+Y2*np.sin(kipp),-X2*np.sin(kipp)+Y2*np.cos(kipp)
n1,n2,n3=rausch(H,B,3,6,11),rausch(H,B,5,6,12),rausch(H,B,2,5,13)
bg=np.dstack([10+74*n1**2+46*n3**3,4+18*n1**3+10*n2**4,30+120*n1**1.6+60*n3**2])*(.35+.8*n2)[...,None]
st=np.zeros((H,B)); k=900; st[G.integers(0,H,k),G.integers(0,B,k)]=G.uniform(.15,1,k)**2; bg+=(np.clip(st*1.2+bl(st,1.1)*4,0,1)*235)[...,None]
RL=.30; r=np.hypot(u,v)
def scheibe(uu,vv,a,b): # Lichtband einer gekippten Scheibe mit Schlieren
    rr=np.hypot(uu,vv); ww=np.arctan2(vv,uu); sp=.5+.5*np.sin(rr*70+ww*2+10*n2); return ss(rr,a,a+.05)*(1-ss(rr,b*.5,b))**1.6*(.45+.75*sp*n2+.35*n1), rr
hinten,rr=scheibe(u,v/1.02,RL*1.08,RL*1.9) # hochgebogener Ring ums Loch
hinten*=1.15*(.55+.45*ss(-v,-.35,.1))
strahl=np.clip(np.exp(-((r-RL*1.05)/.018)**2),0,1)
vorn,rv=scheibe(u,v/.13,RL*1.05,1.42)
hell=np.maximum(hinten,0); loch=1-ss(r,RL*.98,RL*1.03)
def farb(a): a=a[...,None]; return np.clip(a*np.array((150,40,235))+np.clip(a-.35,0,1)*np.array((190,150,110))+np.clip(a-.8,0,1)*np.array((190,220,60)),0,None)
im=bg+farb(hell+.45*bl(hell,22)); im=im*(1-loch[...,None])+strahl[...,None]*np.array((255,215,255))*1.1; im+=farb((vorn+.4*bl(vorn,16))*1.15)+farb(.34*np.exp(-(r/.62)**2)*(1-loch))
save("schwarzloch",im*.94,np.ones((H,B)))
# ---- Welten-Scherben: Bildausschnitt in gezackter Form, Glasglanz und leuchtender Bruchrand ----
K="../Konzepte/"; Q=[("biom-07-vulkan",(0,0,560,560)),("biom-08-gruselwald",(840,0,1672,832)),("biom-09-gewitter",(850,0,1672,822)),("biom-10-tiefsee",(860,0,1672,812)),("biom-11-ruinen",(900,0,1672,772)),("biom-12-void",(700,0,1400,700)),("biom-kristall",(980,0,1672,692)),("biom-schnee",(0,0,700,700)),("biom-wueste",(930,0,1672,742)),("ansichten-wiese",None)]
M=512; y,x=np.mgrid[0:M,0:M]
for i,(n,q) in enumerate(Q):
    if q is None: continue
    b=np.asarray(Image.open(K+n+".webp").convert("RGB").crop(q).resize((M,M),Image.LANCZOS)).astype(np.float32)
    z=G.integers(5,8); w=np.sort((np.arange(z)+G.uniform(-.3,.3,z))/z*2*np.pi)+G.uniform(0,6); rr=G.uniform(.62,.98,z); rr[G.integers(z)]=1
    p=[(M*2+M*1.92*a*np.cos(c),M*2+M*1.92*a*np.sin(c)) for a,c in zip(rr,w)]
    def m(f): j=Image.new("L",(M*4,M*4)); f(ImageDraw.Draw(j)); return np.asarray(j.resize((M,M),Image.LANCZOS)).astype(np.float32)/255
    a=m(lambda d:d.polygon(p,fill=255)); k=m(lambda d:d.line(p+p[:2],fill=255,width=26,joint="curve")); t=(x+y*.6+40*i)%330
    b=b*1.12+18+(ss(t,0,30)*(1-ss(t,62,70))*38+ss(t,90,96)*(1-ss(t,110,116))*30)[...,None]; gl=np.clip(k+bl(k,5)*1.2,0,1)[...,None]; b=b*(1-gl)+np.array((236,200,255))*gl
    save("welt%d"%(i+1),b,np.maximum(a,np.clip(k,0,1)))
# ---- Glas: Bruchring fuer die Einschlaege auf der Scheibe (drei Stufen, jede enthaelt die vorige) ----
def stufe(seed,rad_,strahlen,ringe,bruch):
    q=np.random.default_rng(seed); S=[]
    ws=np.sort((np.arange(strahlen)+q.uniform(-.35,.35,strahlen))/strahlen*2*np.pi); rs=np.cumsum(q.uniform(.7,1.3,ringe)*np.linspace(.6,1.5,ringe)); rs=rs/rs[-1]*rad_
    pt=[[(rs[j]*q.uniform(.8,1.2)*np.cos(w_+q.uniform(-.13,.13)),rs[j]*q.uniform(.8,1.2)*np.sin(w_+q.uniform(-.13,.13))) for j in range(ringe)] for w_ in ws]
    for i in range(strahlen):
        S.append(((0,0),pt[i][0],20))
        for j in range(ringe-1): S.append((pt[i][j],pt[i][j+1],15*(1-j/ringe)+4))
        for j in range(ringe-1):
            if q.random()<bruch: S.append((pt[i][j],pt[(i+1)%strahlen][min(ringe-1,j+q.integers(0,2))],8))
    return S,pt
for n,(rad_,s_,r_) in {"bruch1":(.5,11,3),"bruch2":(.82,15,5),"bruch3":(1.25,19,7)}.items():
    S,pt=stufe(5+s_,rad_,s_,r_,.4); L=malen(lambda d:[d.line(P([a,b]),fill=255,width=int(w)) for a,b,w in S]); r=np.hypot(X,Y); kern=np.exp(-(r/.09)**2)
    fl=np.zeros((N,N),np.float32)
    def felder(d):
        for i in range(len(pt)):
            for j in range(r_-1): d.polygon(P([pt[i][j],pt[i][j+1],pt[(i+1)%len(pt)][j+1],pt[(i+1)%len(pt)][j]]),fill=int(np.random.default_rng(i*31+j).choice([0,0,18,34,60])))
    fl=malen(felder); g=np.clip(L*.95+.8*bl(L,4)+.6*bl(L,12)+fl+kern*.9,0,1)*(1-ss(np.maximum(abs(X),abs(Y)),.93,1)); w=np.clip(L+bl(L,2)*.4+kern,0,1)[...,None]; save(n,np.array((196,130,255))*(1-w)+255*w,g)
# Glasplatte der Bruecke von oben
S=malen(lambda d:d.polygon(P([(-.92,-.86),(.2,-.95),(.94,-.8),(.9,.3),(.96,.9),(-.1,.94),(-.93,.88),(-.97,-.1)]),fill=255)); k=np.clip(S-bl(S,10),0,1)*2; sp=malen(lambda d:[d.line(P(q),fill=255,width=9) for q in ([(-.9,.2),(-.3,.05),(.1,.35),(.5,.1),(.93,.25)],[(-.3,.05),(-.45,-.5),(-.2,-.93)],[(.1,.35),(0,.9)],[(.5,.1),(.62,-.4),(.4,-.9)])])
save("platte",np.array((120,60,220))+(np.clip(k+sp,0,1)[...,None])*np.array((135,170,35)),S*(.42+.12*rausch(N,N,4,3,9))+np.clip(k+sp*.8,0,1)*S*.6)
V=Image.new("RGB",(6*300,4*230),(40,90,80))
for k,n in enumerate(ns): j=Image.open(O+n+".png").convert("RGBA"); j.thumbnail((292,222)); V.paste(j,(k%6*300+4,k//6*230+4),j)
V.save(O+"_vorschau.jpg",quality=88)
