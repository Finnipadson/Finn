"""pet_diff.py <ziel.jpg> <Ordner> ... - Umriss-Differenz (rot = fehlt am Modell, blau = zu viel) FRONT/SIDE/BACK mehrerer Pets, gleiche Hoehe, bestmoeglich verschoben."""
import sys,os,numpy as np
from PIL import Image
D=os.path.join(os.environ["LOCALAPPDATA"],"Temp","bubblepets"); S_=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","BubbleSafari","Pets","_scan"); R=[]
for n in sys.argv[2:]:
    S=np.load(f"{S_}/{n.lower()}.npz"); T=[]
    for v in ("front","side","back"):
        r=np.asarray(Image.open(f"{D}/{n}/{n}_{v}.png").convert("RGBA")).astype(int); bg=r[2,2]; m=(np.abs(r-bg).max(-1)>14) if r[...,3].min()>250 else r[...,3]>60
        f=lambda q:(lambda y,x:q[y.min():y.max()+1,x.min():x.max()+1])(*np.nonzero(q)); m=f(m); s=f(S[f"0_{v}_m"]>0); H=300; g=lambda q:np.asarray(Image.fromarray((q*255).astype("uint8")).resize((max(1,round(q.shape[1]*H/q.shape[0])),H)))>127; m,s=g(m),g(s); W=max(m.shape[1],s.shape[1])+40
        p=lambda q,d=0:np.pad(q,((0,0),((W-q.shape[1])//2+d,W-q.shape[1]-(W-q.shape[1])//2-d))); b=max(range(-19,20),key=lambda d:(p(m,d)&p(s)).sum()); A,B=p(m,b),p(s); o=np.full((H,W,3),255,"uint8"); o[A&B]=(190,190,190); o[B&~A]=(230,40,40); o[A&~B]=(50,90,240); print(n,v,f"{(A&B).sum()/(A|B).sum():.1%}"); T.append(o)
    R.append(np.concatenate(T,1))
W=max(r.shape[1] for r in R); Image.fromarray(np.concatenate([np.pad(r,((0,8),(0,W-r.shape[1]),(0,0)),constant_values=0) for r in R])).save(sys.argv[1],quality=85)
