# Leuchtende Bodenrisse (OVERCHARGE): zackige Sprungmuster von der Mitte nach aussen, weiss auf durchsichtig, die Farbe kommt im Spiel dazu.
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R=np.random.default_rng(8); N=2048; im=Image.new("L",(N,N),0); d=ImageDraw.Draw(im)
def riss(x,y,w,l,b,tiefe):
    while l>0:
        s=R.uniform(45,120); w+=R.normal(0,.42); x2,y2=x+np.cos(w)*s,y+np.sin(w)*s; r=np.hypot(x2-N/2,y2-N/2)
        if r>N*.47: return
        d.line([x,y,x2,y2],fill=255,width=max(2,int(b))); d.ellipse([x2-b/2,y2-b/2,x2+b/2,y2+b/2],fill=255)
        if tiefe and R.random()<.42: riss(x2,y2,w+R.choice([-1,1])*R.uniform(.5,1.1),l*.5,b*.6,tiefe-1)
        w=.75*w+.25*np.arctan2(y2-N/2,x2-N/2) if abs(np.angle(np.exp(1j*(w-np.arctan2(y2-N/2,x2-N/2)))))<1.5 else np.arctan2(y2-N/2,x2-N/2)
        x,y,l,b=x2,y2,l-s,b*.9
for i in range(11): w=i/11*2*np.pi+R.uniform(-.2,.2); riss(N/2+np.cos(w)*60,N/2+np.sin(w)*60,w,R.uniform(620,1000),R.uniform(17,26),2)
im=im.resize((1024,1024),Image.LANCZOS); a=np.asarray(im,float)/255; g=sum(np.asarray(im.filter(ImageFilter.GaussianBlur(q)),float)/255*k for q,k in ((5,.9),(16,1.1)))
yy,xx=np.mgrid[0:1024,0:1024]; r=np.hypot(xx-512,yy-512)/512; al=np.clip(np.maximum(a,g*.75),0,1)*np.clip((1-r)/.25,0,1); w=np.clip(.55+.45*a,0,1)
Image.fromarray((np.dstack([w,w,w,al])*255).astype("uint8"),"RGBA").save("overcharge/risse.png",optimize=True)
v=Image.new("RGBA",(1024,1024),(60,70,90,255)); v.alpha_composite(Image.open("overcharge/risse.png")); v.convert("RGB").resize((500,500)).save("C:/Users/finns/AppData/Local/Temp/claude/s/373031423343/scratchpad/r.jpg")
