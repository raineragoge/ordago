from lector import muestras,modelo,nn,torch,cv,np,p
from functools import lru_cache
import csv
# Orden de archivos lexicográfico, sin clase carta. 1 derecho, 0 invertido, x dudoso.
tags={'train':"""
1111 1111 1111 1111
1x11 0111 1111 1011
1111 1111 1111 1110
1111 1111 1111 1100
0100 1100 1111 0111
1011 0110 1100 0011
1111 1001 1110 1110
1101 1110 1111 0111
1011 1011 1111 1101
1101 1110 1011 1101
1111 1111 0111 1011
1111 1111 0111 1011
1111 1101 1101 1110
1000 0111 1111 1101
1101 1011 1
""",'val':"""
1111 1111 0111 1111
0111 1011 1111 1111
1101 1101
"""}
def red():
 m=modelo();m[-1]=nn.Linear(96,2);return m
def rec(im,b,escala=1,aug=False):
 x,y,w,h=b;t=1.6*max(w,h)*escala
 rot=0
 if aug:
  x,y=np.array([x,y])+np.random.uniform(-.08,.08,2)*t
  rot=np.random.uniform(-20,20);t*=np.random.uniform(.85,1.2)
 a=cv.getRotationMatrix2D((float(x),float(y)),rot,32/t);a[:,2]+=[16-x,16-y]
 z=cv.warpAffine(im,a,(32,32),borderMode=cv.BORDER_REPLICATE)
 if aug and np.random.rand()<.3:z=cv.GaussianBlur(z,(5,5),np.random.uniform(.25,1.2))
 return ((z-z.mean())/max(z.std(),10)).clip(-3,3).astype('float32')
def ejemplos(g):
 rows=list(muestras(g));lab=''.join(tags[g].split());assert len(lab)==len(rows)
 return [(im,b,int(t)) for (im,b,_),t in zip(rows,lab) if t!='x']
def lote(rows,aug=False):
 X=torch.tensor(np.stack([rec(im,b,aug=aug) for im,b,t in rows]))[:,None];y=torch.tensor([t for im,b,t in rows])
 if aug:
  mask=torch.rand(len(y))<.5;X[mask]=X[mask].flip([2,3]);y[mask]=1-y[mask]
 return X,y
def clasificar(m,x):
 with torch.inference_mode():
  a,b=m(torch.cat([x,x.flip((2,3))])).softmax(1).chunk(2)
  return (a[:,1]+b[:,0])/2
@lru_cache(None)
def cargar():
 m=red();m.load_state_dict(torch.load(p/'orientacion.pt',map_location='cpu',weights_only=True));return m.eval()
def estimar(gray,boxes):
 if not boxes:return []
 x=torch.tensor(np.stack([rec(gray,b,t) for b in boxes for t in [.86,1,1.15]]))[:,None]
 return clasificar(cargar(),x).reshape(-1,3).mean(1).tolist()
if __name__=='__main__':
 torch.manual_seed(44);np.random.seed(44);torch.set_num_threads(2);cv.setNumThreads(1)
 tr=ejemplos('train');va=ejemplos('val');print(len(tr),len(va))
 m=red();opt=torch.optim.AdamW(m.parameters(),lr=.002)
 sch=torch.optim.lr_scheduler.CosineAnnealingLR(opt,20)
 vx,vy=lote(va);best=1e9
 with open(p/'aprendizaje.csv','w') as f:
  w=csv.writer(f);w.writerow(['epoca','correctas','perdida_val'])
  for e in range(20):
   m.train()
   for idx in np.array_split(np.random.permutation(np.tile(np.arange(len(tr)),3)),11):
    x,y=lote([tr[i] for i in idx],True);loss=nn.functional.cross_entropy(m(x+.07*torch.randn_like(x)),y)
    opt.zero_grad();loss.backward();opt.step()
   sch.step();m.eval()
   pr=clasificar(m,vx);score=nn.functional.binary_cross_entropy(pr,vy.float()).item()
   w.writerow([e+1,int(((pr>.5)==vy).sum()),score]);f.flush()
   if score<best:torch.save(m.state_dict(),p/'orientacion.pt');best=score
