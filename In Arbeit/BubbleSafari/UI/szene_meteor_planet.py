# Planetenrand der Szene "Meteoriteneinschlag" mit unserer echten Karte: sechs Fotos aus dem Spiel (UI/meteor/quelle/k1-k6.jpg, Kamera seitlich,
# 30 Grad von oben, Blickwinkel 18, 1500 Studs weg, Wand dahinter schwarz oder gruen) werden als gebogenes Band auf den Planeten gesetzt.
# Nach szene_meteor_bauen.py aufrufen (das malt sonst wieder die alten Inseln), im Ordner UI: python szene_meteor_planet.py
import sys, numpy as np
sys.path.append("../../HighlightCutter/.venv/Lib/site-packages"); import cv2
from PIL import Image
Q="meteor/quelle/"; K=1024/768; R=1289*K; CX=(828-60)*K; CY=(706+1289-640)*K; H,B=400,2048
def ss(x,a,b): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
# --- Band aus den Welten: (Foto, von, bis, Vorderkante) in Bildpunkten der Fotos; Zeile 195 = hintere Kante des Bodens
WELT=[("k1",500,1360,690),("k2",170,1080,690),("k3",870,1760,735),("k4",830,1760,690),("k5",760,1720,690),("k6",545,1420,690)]
G=np.random.default_rng(5); teile=[]
for n,x0,x1,vorn in WELT:
    t=np.asarray(Image.open(Q+n+".jpg").convert("RGB")).astype(np.float32); h,b=t.shape[:2]
    hg=(t.max(2)<(75 if n=="k3" else 14))&((n!="k3")|(np.arange(b)[None]>880)|(t.max(2)<14)) if n in("k1","k2","k3") else (t[...,1]>90)&(t[...,1]>t[...,0]*1.35)&(t[...,1]>t[...,2]*1.35)
    if n=="k1": hg[:372,:556]=True # Rest der abgeschnittenen Windmuehle
    m=np.uint8(hg); z,l=cv2.connectedComponents(m); rand=np.unique(np.r_[l[0],l[:372,x0]]) # nur Hintergrund, der oben oder links ansteht
    a=1-np.isin(l,rand[rand>0]).astype(np.float32)
    if n not in("k1","k2","k3"): a=cv2.erode(a,np.ones((3,3))); t[...,1]=np.where(t[...,1]>np.maximum(t[...,0],t[...,2])+25,np.where(np.arange(h)[:,None]<240,np.maximum(t[...,0],t[...,2]),t[...,1]),t[...,1])
    if n=="k5": a[:214,1470:]=0 # Leuchten neben dem Vulkan
    # gezackte Kueste und darunter die Erdkante aus dem Foto
    stufe=np.repeat(np.round(cv2.GaussianBlur(G.normal(0,3.2,(1,b//30+2)),(0,0),1.6)[0]*2)*9,30)[:b]; vk=(vorn+stufe).astype(int); y=np.arange(h)[:,None]; dick=62
    erde=t[np.clip(888+(y-vk[None])*1,0,h-1),np.arange(b)[None]]; u=y>=vk[None]
    t=np.where(u[...,None],erde*.8,t); a=np.where(y>=vk[None]+dick,0,np.where(u,1,a)).astype(np.float32)
    hint=195+np.repeat(G.integers(0,3,b//60+2)*9,60)[:b]; a=np.where((y<hint[None])&(y>=195)&(abs(t-np.median(t[215],0)).max(2)<14),0,a).astype(np.float32) # hintere Kueste
    oben=cv2.morphologyEx(a[:195],cv2.MORPH_OPEN,np.ones((9,9))); a[:195]=np.minimum(a[:195],oben) # duenne Reste vom Leuchten weg
    teile.append((t[:830,x0:x1],a[:830,x0:x1]))
band=np.concatenate([p[0] for p in teile],1); ba=np.concatenate([p[1] for p in teile],1); L=band.shape[1]
naht=np.cumsum([p[0].shape[1] for p in teile])[:-1]
for x in naht: # weicher Uebergang des Bodens zwischen zwei Welten
    w=16; u=np.linspace(0,1,2*w)[None,:,None]; q=band[195:,x-w:x+w].copy(); band[195:,x-w:x+w]=q*(1-abs(1-2*abs(u-.5)))+(q[:,:1]*(1-u)+q[:,-1:]*u)*(1-2*abs(u-.5))
for li in (0,1): # Enden: ausgefranste, runde Kueste statt gerader Schnitt
    yy=np.arange(830); ein=(np.clip(abs(yy-460)/290,0,1)**3*230+np.repeat(G.integers(0,4,42)*16,20)[:830]); xx=np.arange(L)[None]; xx=xx if li==0 else L-1-xx; ba=np.where((yy[:,None]>250)&(xx<(ein+(0 if li else 0))[:,None]),0,ba).astype(np.float32)
S=1310/L; k=1/S; band=cv2.GaussianBlur(band*ba[...,None],(0,0),k*.32); ba=cv2.GaussianBlur(ba,(0,0),k*.32)
# --- Planet: gemalte Inseln durch Meer ersetzen
t=np.asarray(Image.open("../Konzepte/cutscene-meteorit/bild-03-weltall.webp").convert("RGB")).astype(np.float32)[640:941,60:1596]; t=cv2.resize(t,(B,H),interpolation=cv2.INTER_CUBIC)
y,x=np.mgrid[0:H,0:B].astype(np.float32); d=np.hypot(x-CX,y-CY); w=np.arctan2(x-CX,CY-y); s=w*R; tief=R-d
blau=(t[...,2]>t[...,0]+70)&(t[...,1]<t[...,2])&(abs(s)>690); prof=np.zeros((400,3),np.float32); da=np.zeros(400,bool)
for i in range(0,300):
    g=blau&(tief>=i-1)&(tief<i+2)
    if g.sum()>12: prof[i]=np.median(t[g],0); da[i]=True
i=np.arange(400); prof=np.stack([np.interp(i,i[da],prof[da,c]) for c in range(3)],1); prof=cv2.GaussianBlur(prof,(1,0),sigmaX=.1,sigmaY=4)
meer=np.stack([np.interp(tief,i,prof[:,c]) for c in range(3)],2)
weg=ss(690-abs(s),0,40)*(tief>-4)*ss(196-tief,0,24); hell=(t[...,0]>120)&(t[...,2]>150)&(y>243); weg=weg*(1-cv2.GaussianBlur(hell.astype(np.float32),(0,0),1.2))
t=t*(1-weg[...,None])+meer*weg[...,None]
# --- Band aufsetzen
OBEN=16 # so viel Meer liegt hinter der Karte
mx=(s/S+L/2).astype(np.float32); my=(195+(tief-OBEN)/S).astype(np.float32)
p=cv2.remap(band,mx,my,cv2.INTER_LINEAR,borderValue=0); a=cv2.remap(ba,mx,my,cv2.INTER_LINEAR,borderValue=0); p=p/np.maximum(a,.02)[...,None]; p=np.clip(p,0,255)
wolke=cv2.GaussianBlur((hell&(y>262)).astype(np.float32),(0,0),1); a=a*(1-wolke); land=a*(tief>OBEN-2); schaum=np.clip(cv2.GaussianBlur(cv2.dilate(land,np.ones((9,9))),(0,0),3)*1.2,0,1)*(tief>3)
t=t+(np.array([120,235,255])-t)*(schaum*.55*(1-hell))[...,None]
dunst=.22*(1-ss(tief,0,110)); p=p*(1-dunst[...,None])+np.array([120,215,255])*dunst[...,None]
inn=1-ss(d,R-1,R+2); schein=.75*np.exp(-np.maximum(d-R,0)/21); al=np.maximum(inn,schein)*ss(y,13,42)
c=np.where(inn[...,None]>.5,t,np.array([70,215,255]))
aus=a+al*(1-a); c=(p*a[...,None]+c*(al*(1-a))[...,None])/np.maximum(aus,.004)[...,None]
im=np.dstack([np.clip(c,0,255),np.clip(aus,0,1)*255]).astype(np.uint8)
v2=im.copy(); im[:,1024:1026,3]=np.where(im[:,1024:1026,3]<250,0,im[:,1024:1026,3]) # die Haelften ueberlappen 2 Bildpunkte: im Schein sonst ein heller Strich
Image.fromarray(im[:,:1024]).save("meteor/rand1.png",optimize=True); Image.fromarray(im[:,1024:]).save("meteor/rand2.png",optimize=True)
v=Image.new("RGBA",(B,H),(6,4,40,255)); v.alpha_composite(Image.fromarray(v2)); v.convert("RGB").save(sys.argv[1] if len(sys.argv)>1 else "meteor/_planet.jpg",quality=90)
