from pathlib import Path
import cv2 as cv,numpy as np,torch,sys,csv
sys.path.insert(0,'../01_App/modelos')
from lector import modelo,recorte
torch.set_num_threads(3);cv.setNumThreads(1)
torch.manual_seed(47);np.random.seed(47)
def real(split):
    d=Path('reales')
    for f in sorted((d/'labels'/split).glob('*.txt')):
        im=cv.imread(str(d/'images'/split/(f.stem+'.jpg')),0)
        for t in f.read_text().splitlines():
            y,*b=map(float,t.split())
            if y:yield im,np.array(b)*1024,int(y)-1
def lote(rows,aug=True):
    return torch.tensor(np.stack([recorte(im,b,aug) for im,b,c in rows]))[:,None],torch.tensor([c for im,b,c in rows])
tr=list(real('train'));val=list(real('val'))
syn=np.load('trabajo/sinteticos.npz')
S=[(x,np.array([24,24,30,30]),int(y)) for x,y in zip(syn['x'],syn['y'])]
buckets=[[r for r in S if r[2]==i] for i in range(10)]
m=modelo();m.load_state_dict(torch.load('../01_App/modelos/lector.pt',weights_only=True,map_location='cpu'))
vx,vy=lote(val,False)
augx,augy=lote(val*12)
op=torch.optim.AdamW(m.parameters(),lr=.00055)
sch=torch.optim.lr_scheduler.CosineAnnealingLR(op,18)
best=-1
with open('trabajo/curva.csv','w') as f:
 w=csv.writer(f);w.writerow(['epoca','correctas','total','correctas_aumentadas','total_aumentadas'])
 for e in range(19):
    if e:
        rows=tr*4+[r for i,ls in enumerate(buckets) for r in [ls[k] for k in np.random.choice(len(ls),190 if i in (1,6) else 75)]]
        np.random.shuffle(rows);m.train()
        for i in range(0,len(rows),96):
            x,y=lote(rows[i:i+96]);op.zero_grad()
            loss=torch.nn.functional.cross_entropy(m(x+torch.randn_like(x)*.06),y,label_smoothing=.025)
            loss.backward();op.step()
        sch.step()
    m.eval()
    with torch.inference_mode():
        def hits(x,y):
            a,b=m(torch.cat([x,x.flip([2,3])])).softmax(1).chunk(2)
            return int(((a+b).argmax(1)==y).sum())
        h=hits(vx,vy);j=hits(augx,augy);score=12*h+j
        w.writerow([e,h,len(vy),j,len(augy)]);f.flush()
        if e and score>best:best=score;torch.save(m.state_dict(),'trabajo/lector47_repetido.pt')
