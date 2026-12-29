# Bilder der Szene "Meteoriteneinschlag" (UI/meteor/): aus den Bildern des Users (Konzepte/cutscene-meteorit) ausgeschnitten, dazu gemalte Feuer- und Lichtflaechen. Aufruf im Ordner UI: python szene_meteor_bauen.py
import sys, numpy as np
sys.path.append("../../HighlightCutter/.venv/Lib/site-packages"); import cv2 # OpenCV liegt nur dort
from PIL import Image
Q="../Konzepte/cutscene-meteorit/bild-"; O="meteor/"; ns=[]
def lade(n): return np.asarray(Image.open(Q+n+".webp").convert("RGB")).astype(float)
def save(n,rgb,a,gr=None):
    a=np.clip(a,0,1); im=np.dstack([np.clip(rgb,0,255) if np.ndim(rgb)==3 else np.ones(a.shape+(3,))*np.array(rgb),a*255]).astype(np.uint8)
    i=Image.fromarray(im); i=i.resize(gr,Image.LANCZOS) if gr else i; i.save(O+n+".png",optimize=True); ns.append(n); print(n,i.size)
def ss(x,a,b): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def netz(h,w): y,x=np.mgrid[0:h,0:w]; return (x+.5)/w*2-1,(y+.5)/h*2-1
def rampe(v,*st): return np.dstack([np.interp(v,[s[0] for s in st],[s[1][k] for s in st]) for k in range(3)])
# Tal aus Bild 1: Lichtsaeule und Staub weg, Horizont bei 0.6 der Hoehe; rote Fassung fuer den Einschlag
t=lade("01-feder"); m=np.zeros(t.shape[:2],np.uint8); m[0:500,775:895]=255
gl=cv2.inpaint(np.uint8(t),m,9,cv2.INPAINT_TELEA).astype(float)
s=t.copy(); u=np.linspace(0,1,120)[None,:,None]; s[:480,775:895]=t[:480,655:775][:, ::-1]*(1-u)+t[:480,895:1015][:, ::-1]*u # Himmel von links und rechts hineingeblendet
s=s*.75+gl*.25; oben=s[:405]; unten=np.repeat(cv2.GaussianBlur(oben[-14:],(0,0),25).mean(0,keepdims=True),270,0); tal=np.vstack([oben,unten]); tal[395:425]=cv2.GaussianBlur(tal,(0,0),7)[395:425]
save("tal",tal,np.ones(tal.shape[:2]),(1024,1024))
l=(tal@[.3,.55,.15])/255; rot=rampe(np.clip(l*1.25,0,1),(0,(46,8,14)),(.25,(120,28,16)),(.5,(222,74,22)),(.75,(255,150,44)),(1,(255,226,140))); save("talrot",rot,np.ones(l.shape),(1024,1024))
# Wolkenloch aus Bild 2: acht Ausschnitte von 45 Grad, gespiegelt aneinander, rundum nahtlos
t=lade("02-start"); N=1024; x,y=netz(N,N); r=np.hypot(x,y); w=(np.arctan2(y,x)+2*np.pi)%(2*np.pi); k=(w//(np.pi/4)).astype(int); f=(w%(np.pi/4))/(np.pi/4); f=np.where(k%2==1,1-f,f); th=(f-.5)*np.pi/4
rad=r*790; sx=np.where((k//2)%2==0,1,-1); cx,cy=836,372; mx=(cx+sx*rad*np.cos(th)).astype(np.float32); my=(cy+rad*np.sin(th)*1.0).astype(np.float32)
q=cv2.remap(t.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); blau=ss(q[...,2]-q[...,0],-10,45); a=(1-blau)*ss(r,.44,.56); a=np.maximum(cv2.GaussianBlur(a.astype(np.float32),(0,0),2),ss(r,.62,.72)); save("wolkenloch",q,a*(1-ss(r,.84,1)))
# Weltall, Planetenrand (zwei Haelften), Meer mit Insel
save("all",lade("14-weltall-leer"),np.ones((941,1672)),(1024,576))
t=lade("03-weltall"); yy,xx=np.mgrid[0:941,0:1672]; R=1289; d=np.hypot(xx-828,yy-(706+R)); inn=1-ss(d,R-1,R+2); schein=.75*np.exp(-np.maximum(d-R,0)/16); a=np.maximum(inn,schein); c=np.where(inn[...,None]>.5,t,np.array([70,215,255]))
a[:690]=np.minimum(a[:690],1); a*=ss(yy,650,672)
for n,x0,x1 in (("rand1",60,828),("rand2",828,1596)): save(n,c[640:941,x0:x1],a[640:941,x0:x1],(1024,400))
t=lade("13-planet"); q=t[465-385:465+385,832-385:832+385]; x,y=netz(770,770); save("insel",q,1-ss(np.hypot(x,y),.8,.97),(1024,1024)); print("Meer",q[60:70,250:300].mean((0,1)), q[430:470,300:460].mean((0,1)))
# Glutbecken
t=lade("10-krater"); q=t[460-172:460+172,394-172:394+172]; x,y=netz(344,344); save("glut",q,1-ss(np.hypot(x,y),.93,1),(512,512))
# Feuer und Licht: Deckkraft = Helligkeit
def licht(t,n,x0,y0,x1,y1,gr,dicht=1.0,grau=False):
    q=t[y0:y1,x0:x1]; mx=q.max(2); a=np.clip((mx-8)/247*dicht,0,1); h,b=a.shape; x,y=netz(h,b); a*=ss(1-np.maximum(abs(x),abs(y)),0,.04)
    c=np.clip(q/np.maximum(mx[...,None]/255,.04),0,255)*np.minimum(1,.35+a[...,None]*1.2)
    if grau: c=np.clip(150+(mx[...,None]-60)*.62,120,255)*np.ones(3); a=np.clip((mx-6)/110,0,1)**.8*ss(1-np.maximum(abs(x),abs(y)),0,.05)
    save(n,c,a,gr)
t=lade("11-feuer"); licht(t,"flamme",150,0,480,490,(512,768),1.5); licht(t,"schweif",690,0,865,490,(384,1024),1.6); licht(t,"bug",1005,165,1550,470,(1024,576),1.5); licht(t,"druckring",65,520,425,875,(1024,1024),1.5); licht(t,"blitz",485,490,890,895,(1024,1024),1.5); licht(t,"risse",950,505,1330,890,(1024,1024),1.6); licht(t,"funke",1480,660,1545,735,(128,148),1.6)
t=lade("12-rauch"); licht(t,"rauch",270,20,800,510,(512,512),1,True); licht(t,"dampf",1050,0,1280,505,(512,1024),1,True); licht(t,"staubwand",20,570,1070,885,(1024,310),1,True); licht(t,"wolkenring",1115,490,1580,930,(1024,1024),1,True)
# ---- gemalt ----
G=np.random.default_rng(3)
def rausch(h,b,ky,kx,okt=4):  # Rauschen, in x (Winkel) und y nahtlos
    o=np.zeros((h,b),np.float32); amp=1
    for i in range(okt):
        g=G.random((ky*2**i,kx*2**i)).astype(np.float32); g=np.pad(g,2,mode="wrap"); fy,fx=h/(ky*2**i),b/(kx*2**i); yy,xx=np.mgrid[0:h,0:b].astype(np.float32); o+=amp*cv2.remap(g,xx/fx+1.5,yy/fy+1.5,cv2.INTER_CUBIC); amp*=.5
    o-=o.min(); return o/o.max()
# Feuertunnel: grosse Flammenzuege laufen von der Mitte nach aussen
P=rausch(1024,2048,3,20,3); W=rausch(1024,2048,4,9,2); N=1024; x,y=netz(N,N); r=np.hypot(x,y); w=(np.arctan2(y,x)+np.pi)/(2*np.pi)*2047; lr=np.log(np.maximum(r,.03)/.03)/np.log(1.42/.03)*1023
wv=cv2.remap(W,w.astype(np.float32),lr.astype(np.float32),1); v=cv2.remap(P,((w+(wv-.5)*260)%2047).astype(np.float32),((lr*1.0+(wv-.5)*160)%1023).astype(np.float32),1)
v=(v-np.quantile(v,.42))/(np.quantile(v,.97)-np.quantile(v,.42))*.95+.12*ss(r,.5,1.2)-.5*(1-ss(r,.25,.65)); save("feuertunnel",rampe(np.clip(v,0,1.2),(0,(120,14,8)),(.3,(214,44,12)),(.55,(255,122,20)),(.8,(255,200,62)),(1.05,(255,246,205))),ss(v,.12,.42)*ss(r,.2,.45))
# Tempostreifen
s=np.zeros_like(r); wi=np.arctan2(y,x)
for k in range(90): d=np.angle(np.exp(1j*(wi-G.uniform(0,6.283)))); a0=G.uniform(.25,.8); s+=G.uniform(.3,1)*np.exp(-(d/G.uniform(.003,.012))**2)*ss(r,a0,a0+.1)*(1-ss(r,a0+.15,a0+G.uniform(.25,.6)))
save("streifen",(255,255,255),np.clip(s,0,1))
x,y=netz(576,1024); d=np.maximum(abs(x)**2.2,abs(y)**2.2)+.35*(abs(x*y)); save("glutrand",rampe(ss(d,.4,1.1),(0,(200,40,6)),(1,(255,150,40))),ss(d,.35,1.1)*.9)
x,y=netz(256,256); r=np.hypot(x,y); save("schein",(255,255,255),np.exp(-(r/.38)**2)*(1-ss(r,.7,1)))
# Farbkarte der Felsbloecke: v=0 (unten im Bild) gluehende Innenseite, oben kalter Fels; u = Helligkeit der Facette
for n,heiss in (("felsheiss",1),("felskalt",0)):
    u,v=np.meshgrid(np.linspace(0,1,256),np.linspace(1,0,256)); fels=rampe(np.clip(u,0,1),(0,(30,20,38)),(.5,(58,38,66)),(1,(112,76,116))); g=rampe(v,(0,(255,150,34)),(.12,(255,136,30)),(.26,(255,96,20)),(.42,(170,34,16)),(.56,(58,38,66))); k=(1-ss(v,.4,.56))[...,None]*heiss; c=fels*(1-k)+g*k
    if not heiss: c*=(.55+.45*ss(v,.1,.6))[...,None]
    save(n,c,np.ones((256,256)))
V=Image.new("RGB",(6*300,5*230),(40,90,80))
for k,n in enumerate(ns): j=Image.open(O+n+".png"); j.thumbnail((292,222)); V.paste(j,(k%6*300+4,k//6*230+4),j)
V.save(O+"_vorschau.jpg",quality=88)
