import numpy as np, sys
def proj(loc, tgt, lens, pts):
    loc=np.array(loc,float); f=np.array(tgt,float)-loc; f/=np.linalg.norm(f)
    r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f)
    out=[]
    for p in pts:
        d=np.array(p,float)-loc; x,y,z=d@r,d@u,d@f
        sx=(x/z)*lens/(18*9/16); sy=(y/z)*lens/18
        out.append((round(540+540*sx),round(960-960*sy)))
    return out
P=[(-1.75,-3.0,0),(1.75,-3.0,0),(1.75,3.0,0),(-1.75,3.0,0),(-1.75,-3.0,2.6),(1.75,-3.0,2.6),(1.75,3.0,2.6),(-1.75,3.0,2.6),(-5.3,-1.6,0),(-5.3,2.0,0),(0,16,0)]
loc=eval(sys.argv[1]); tgt=eval(sys.argv[2]); lens=float(sys.argv[3])
for n,q in zip(["F1","F2","F3","F4","T1","T2","T3","T4","bd0","bd1","shore"],proj(loc,tgt,lens,P)): print(n,q)
