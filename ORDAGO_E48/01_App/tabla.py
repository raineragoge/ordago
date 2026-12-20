"""Ejecutar desde OrdagoApp con el motor del proyecto en PYTHONPATH."""
from motor import H,C,CH,V,R,J,P
import numpy as np,json
from pathlib import Path
rng=np.random.default_rng(20261215)
weights=CH[4,C].prod(1)
assert weights.sum()==91390
lookup=np.zeros(10000,dtype=int)
lookup[np.array([[V.index(x) for x in h] for h in H])@[1000,100,10,1]]=np.arange(len(H))
res=[]
N=10000
for i,h in enumerate(H):
 deck=np.repeat(np.arange(10),4-C[i])
 dealt=rng.permuted(np.broadcast_to(deck,(N,36)),axis=1)[:,:12].reshape(N,3,4)
 A=np.column_stack([np.full(N,i),lookup[np.sort(dealt,axis=2)@[1000,100,10,1]]])
 pares=P[A];juego=J[A]
 points=np.ones((N,2,4),int)
 for team in [0,1]:
  points[:,team,2]=pares[:,team::2].sum(1)
  points[:,team,3]=np.where(juego.max(1)>0,juego[:,team::2].sum(1),1)
 ranks=R[A]
 row=[]
 for pos in range(4):
  order=(np.arange(4)+pos)%4
  side=order[ranks[:,order].argmax(1)]%2
  row.append(np.where(side==0,points[:,0],-points[:,1]).mean(0))
 res.append(row)
res=np.array(res)
scores=res.sum(-1)
pct=np.array([[(weights[scores[:,p]<sc].sum()+.5*weights[scores[:,p]==sc].sum())/weights.sum() for p,sc in enumerate(r)] for r in scores])
data={','.join(map(str,h)):[[int(round(100*pct[i,p])),*np.round(res[i,p],2)] for p in range(4)] for i,h in enumerate(H)}
print(np.average(scores,axis=0,weights=weights),data['5,7,12,12'],data['4,5,6,7'])
Path(__file__).with_name('tabla.json').write_text(json.dumps(data,separators=(',',':')))
