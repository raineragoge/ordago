import torch,numpy as np,cv2 as cv
from torch import nn
from pathlib import Path
p=Path(__file__).resolve().parent
def modelo():
 layers=[]
 for i,j in [(1,24),(24,48),(48,64)]:
  layers+=[nn.Conv2d(i,j,3,padding=1,bias=False),nn.BatchNorm2d(j),nn.SiLU(),nn.MaxPool2d(2)]
 return nn.Sequential(*layers,nn.Flatten(),nn.Linear(1024,96),nn.SiLU(),nn.Dropout(.2),nn.Linear(96,10))
def recorte(im,b,aug=False):
 x,y,w,h=b
 a=max(w,h)*1.24
 rot=0
 if aug:
  x,y=np.array([x,y])+np.random.uniform(-.08,.08,2)*a
  a*=np.random.uniform(.86,1.15);rot=np.random.uniform(-19,19)+np.random.choice([0,180])
 m=cv.getRotationMatrix2D((float(x),float(y)),rot,32/a);m[:,2]+=[16-x,16-y]
 z=cv.warpAffine(im,m,(32,32),borderMode=cv.BORDER_REPLICATE)
 if aug and np.random.rand()<.5:z=cv.GaussianBlur(z,(5,5),np.random.uniform(.25,1.25))
 return ((z.astype('float32')-z.mean())/max(z.std(),8)).clip(-3,3).astype('float32')
def muestras(g):
 for f in sorted((p/'origen/labels'/g).glob('*.txt')):
  im=cv.imread(str(p/'origen/images'/g/(f.stem+'.jpg')),0)
  for l in f.read_text().splitlines():
   c,*b=map(float,l.split())
   if c:yield im,np.array(b)*1024,int(c)-1
def lote(rows,aug):
 return torch.tensor(np.stack([recorte(im,b,aug) for im,b,c in rows]))[:,None],torch.tensor([c for im,b,c in rows])
if __name__=='__main__':
 torch.manual_seed(43);np.random.seed(43);torch.set_num_threads(2);cv.setNumThreads(1)
 tr=list(muestras('train'));vx,vy=lote(list(muestras('val')),False)
 m=modelo();op=torch.optim.AdamW(m.parameters(),lr=.002);sch=torch.optim.lr_scheduler.CosineAnnealingLR(op,34)
 best=-1
 with open(p/'lector.csv','w') as f:
  print('epoca,correctos_val',file=f)
  for e in range(34):
   m.train()
   for idx in np.array_split(np.random.permutation(np.tile(np.arange(len(tr)),3)),11):
    x,y=lote([tr[i] for i in idx],True);loss=nn.functional.cross_entropy(m(x+.06*torch.randn_like(x)),y)
    op.zero_grad();loss.backward();op.step()
   sch.step()
   with torch.no_grad():
    hit=(m.eval()(vx).argmax(1)==vy).sum().item()
    if hit>best:best=hit;torch.save(m.state_dict(),p/'lector.pt')
    print(e+1,hit,sep=',',file=f,flush=True)
 print(best)
