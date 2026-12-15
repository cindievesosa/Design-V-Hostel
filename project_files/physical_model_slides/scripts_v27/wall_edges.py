# precompute silhouette + crease edges of each wall for the fixed axon VIEW (same rule as sil() in render.html)
import json, numpy as np
VIEW=np.array([1.05,-1.25,1.0]);VIEW/=np.linalg.norm(VIEW)
W=json.load(open('walls.json'))
for w in W:
    V=np.array(w['v']).reshape(-1,3);F=np.array(w['f']).reshape(-1,3)
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);ln=np.linalg.norm(n,axis=1);ok=ln>1e-9
    F=F[ok];n=n[ok]/ln[ok,None];front=n@VIEW>0
    E=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);T=np.tile(np.arange(len(F)),3)
    E=np.sort(E,axis=1);key=E[:,0]*len(V)+E[:,1]
    o=np.argsort(key,kind='stable');key=key[o];E=E[o];T=T[o]
    u,st,cnt=np.unique(key,return_index=True,return_counts=True)
    sil=[];cr=[]
    for s,c in zip(st,cnt):
        ts=T[s:s+c];fr=front[ts].sum()
        if (0<fr<c) or (c==1 and fr==1): sil.append(E[s])
        elif c==2 and fr==2 and n[ts[0]]@n[ts[1]]<0.87: cr.append(E[s])
    w['sil']=np.round(V[np.array(sil)].ravel(),2).tolist() if sil else []
    w['cr']=np.round(V[np.array(cr)].ravel(),2).tolist() if cr else []
    print(w['n'],len(sil),len(cr))
json.dump(W,open('walls.json','w'))
