# Baut Texturen + Tonspur der OVERCHARGE-Animation (UI/overcharge/). Aufruf im Ordner UI: python overcharge_bauen.py
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
O="overcharge/"; R=np.random.default_rng(7)
def save(n,rgb,a):
    a=np.clip(a,0,1); h,w=a.shape; im=np.zeros((h,w,4),np.uint8)
    im[...,:3]=(np.clip(rgb,0,1)*255) if np.ndim(rgb)==3 else np.array(rgb)*255
    im[...,3]=a*255; Image.fromarray(im).save(O+n+".png")
def netz(n):
    y,x=np.mgrid[0:n,0:n]; x=(x+.5)/n*2-1; y=(y+.5)/n*2-1; return x,y,np.hypot(x,y),np.arctan2(y,x)
W=(1,1,1)
x,y,r,w=netz(256)
save("glanz",W,(np.exp(-(r/.16)**2)+.45*np.exp(-(r/.42)**2))*np.clip((1-r)*3,0,1))
save("strich",W,np.exp(-(x/.07)**2)*np.clip(1-np.abs(y),0,1)**1.3)                     # Luftdrucklinie (hochkant)
save("linie",W,np.exp(-(y/.13)**2)+.35*np.exp(-(y/.45)**2)*np.clip((1-np.abs(y))*3,0,1)) # Blitz-Querschnitt (U = Laenge)
# Luftband: mehrere duenne Straehnen, kachelbar in U
u=np.linspace(0,2*np.pi,512,endpoint=False); v=np.linspace(-1,1,128)[:,None]; a=np.zeros((128,512))
for i in range(9):
    c=R.uniform(-.6,.6); ph=R.uniform(0,6.28); a+=R.uniform(.25,.7)*np.exp(-((v-c-.1*np.sin(u+ph)-.05*np.sin(2*u+ph*2))/R.uniform(.03,.09))**2)*(.6+.4*np.sin(R.integers(1,3)*u+ph*3))
save("luft",W,a*np.clip((1-np.abs(v))*3,0,1)*.8+.1*np.exp(-(v/.5)**2)*np.ones((1,512)))
# schillernde Seifenhaut: Farbringe wie duenne Schichten, Mitte fast klar
x,y,r,w=netz(512)
f=3.2*r**3+.35*np.sin(w*2+r*4)+.25*np.sin(w*3-r*7+1)
rgb=np.stack([.5+.5*np.cos(6.283*(f+o)) for o in (0,.33,.67)],-1)*.75+.25
rand=1/(1+np.exp((r-.965)*140))
al=(.05+.62*np.clip((r-.45)/.5,0,1)**2.4)*rand
gl=np.exp(-(((x+.42)*np.cos(.8)+(y+.5)*np.sin(.8))/.2)**2-((-(x+.42)*np.sin(.8)+(y+.5)*np.cos(.8))/.07)**2)+.5*np.exp(-((x-.45)**2+(y-.5)**2)/.004)
save("film",rgb*(1-np.clip(gl,0,1))[...,None]+np.clip(gl,0,1)[...,None],np.maximum(al,gl*.9*rand))
save("rand",W,np.exp(-((r-.88)/.022)**2)+.5*np.exp(-((r-.88)/.07)**2)*(r<.99)+.28*np.clip((r-.45)/.43,0,1)**3*(r<.88))
save("welle",W,(np.exp(-((r-.9)/.02)**2)+.55*np.clip((r-.35)/.55,0,1)**4*(r<.9)*(.75+.25*np.sin(w*40+3*np.sin(w*7))))*np.clip((1-r)*18,0,1))
# Blitze zeichnen
def zack(d,p,q,grob,b,ast,sc):
    pts=[np.array(p,float),np.array(q,float)]; g=grob
    for _ in range(5):
        n=[pts[0]]
        for i in range(len(pts)-1):
            m=(pts[i]+pts[i+1])/2; t=pts[i+1]-pts[i]; m=m+np.array([-t[1],t[0]])*R.normal(0,g); n+= [m,pts[i+1]]
        pts=n; g*=.85
    d.line([tuple(k*sc) for k in pts],fill=255,width=max(1,int(b*sc)),joint="curve")
    if ast:
        for _ in range(ast):
            i=R.integers(4,len(pts)-6); t=(pts[i+4]-pts[i]); w_=R.choice([-1,1])*R.uniform(.5,1); t=np.array([t[0]*np.cos(w_)-t[1]*np.sin(w_),t[0]*np.sin(w_)+t[1]*np.cos(w_)]); l=np.linalg.norm(t)+1e-6
            zack(d,pts[i],pts[i]+t/l*R.uniform(25,60),grob,b*.55,0,sc)
def leuchten(im,k): 
    a=np.asarray(im,float)/255; return np.clip(a+.9*np.asarray(im.filter(ImageFilter.GaussianBlur(k)),float)/255+.8*np.asarray(im.filter(ImageFilter.GaussianBlur(k*3)),float)/255,0,1)
B=Image.new("L",(1024,1024))
for i in range(16):
    z=Image.new("L",(512,512)); d=ImageDraw.Draw(z); t=R.uniform(0,6.28); c=np.array([128,128]); e=np.array([np.cos(t),np.sin(t)])*92
    zack(d,c-e,c+e+R.uniform(-25,25,2),.16,3,3,2)
    a=leuchten(z.resize((256,256),Image.LANCZOS),3); g=netz(256)[2]; B.paste(Image.fromarray((a*np.clip((1-g)*6,0,1)*255).astype(np.uint8)),(i%4*256,i//4*256))
save("blitz",W,np.asarray(B,float)/255)
z=Image.new("L",(1024,1024)); d=ImageDraw.Draw(z)
for k,(ra,ru,b) in enumerate([(400,14,5),(385,30,3),(420,22,3)]):
    n=220; j=R.normal(0,ru,n)*(R.random(n)<.6); p=[(512+(ra+j[i%n])*np.cos(i/n*6.2832),512+(ra+j[i%n])*np.sin(i/n*6.2832)) for i in range(n+1)]
    d.line(p,fill=255,width=b)
save("ering",W,leuchten(z.resize((512,512),Image.LANCZOS),4)*np.clip((1-netz(512)[2])*8,0,1))

# Beam und Trail legen die Bild-HOEHE entlang des Strahls: beide Bilder drehen
for n in ("linie","luft"): Image.open(O+n+".png").transpose(Image.ROTATE_90).save(O+n+".png",optimize=True)
# Ton: siehe spezialton.py
# Vorschau
V=Image.new("RGBA",(4*260,2*260),(28,34,58,255))
for i,n in enumerate(["glanz","strich","linie","luft","film","rand","welle","ering"]): q=Image.open(O+n+".png").resize((256,256)); V.alpha_composite(q,(i%4*260,i//4*260))
q=Image.new("RGBA",(520,520),(28,34,58,255)); q.alpha_composite(Image.open(O+"blitz.png").resize((520,520))); G=Image.new("RGB",(1560,520)); G.paste(V.convert("RGB"),(0,0)); G.paste(q.convert("RGB"),(1040,0)); G.save("overcharge_vorschau.png")
