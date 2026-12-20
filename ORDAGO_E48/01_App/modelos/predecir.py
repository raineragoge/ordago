from lector import modelo,recorte,p,np,torch,cv
from ultralytics import YOLO
from functools import lru_cache
import sys,json
from PIL import Image,ImageOps
V=[1,2,3,4,5,6,7,10,11,12]
@lru_cache(None)
def cargar():
 m=YOLO(str(p/'numeros.pt'))
 assert list(m.names.values())==list(map(str,V))
 net=modelo();net.load_state_dict(torch.load(p/'lector.pt',map_location='cpu',weights_only=True))
 return m,net.eval()
def detectar(im):
 m,net=cargar()
 im=cv.resize(im,(1024,1024),interpolation=cv.INTER_AREA)
 gray=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
 out=[]
 for size in [832,1088]:
  result=m.predict(im,imgsz=size,conf=.025,iou=.45,agnostic_nms=True,device='cpu',verbose=False,max_det=20)[0]
  for b,s,c in zip(result.boxes.xywh.tolist(),result.boxes.conf.tolist(),result.boxes.cls.tolist()):
   out.append((b,s,int(c)))
 if not out:return []
 patches=[recorte(gray,[x,y,w*t,h*t]) for (x,y,w,h),_,_ in out for t in [.92,1.08]]
 ten=torch.tensor(np.stack(patches))[:,None]
 with torch.inference_mode():
  prob=net(torch.cat([ten,ten.flip([2,3])])).softmax(1).reshape(2,-1,2,10).mean((0,2)).numpy()
 groups=[]
 for (b,s,c),pr in sorted(zip(out,prob),key=lambda a:-a[0][1]):
  grupo=next((g for g in groups if np.linalg.norm(np.subtract(b[:2],g[0][0][:2]))<.55*max(b[2:])),None)
  if grupo is None:grupo=[];groups.append(grupo)
  grupo.append((b,s,c,pr))
 det=[]
 for g in groups:
  b,s,c,_=g[0]
  cnn=np.mean([r[3] for r in g],0)
  y=np.average([np.eye(10)[r[2]] for r in g],axis=0,weights=[r[1] for r in g])
  det.append(dict(xywh=b,conf=s,yolo=y.tolist(),cnn=cnn.tolist()))
 return det
def elegir(det,peso,umbral):
 r=[]
 for d in det:
  pr=peso*np.array(d['cnn'])+(1-peso)*np.array(d['yolo'])
  score=d['conf']*float(pr.max())
  if score>=umbral:r.append((score,V[int(pr.argmax())],d['xywh']))
 return sorted(r,reverse=True)[:4]
def leer(f):
 return np.array(ImageOps.exif_transpose(Image.open(f)).convert('RGB'))[:,:,::-1].copy()
if __name__=='__main__':
 cfg=json.loads((p/'config.json').read_text())
 for f in sys.argv[1:]:
  im=leer(f);r=elegir(detectar(im),**cfg)
  print(f,sorted(v for s,v,b in r),'revisar' if len(r)<4 else 'propuesta')
  for s,v,(x,y,w,h) in r:
   a,b=im.shape[1]/1024,im.shape[0]/1024
   x1,y1=int((x-w/2)*a),int((y-h/2)*b)
   cv.rectangle(im,(x1,y1),(int((x+w/2)*a),int((y+h/2)*b)),(0,200,30),max(2,int(a*2)))
   cv.putText(im,str(v),(x1,max(int(b*20),y1-4)),cv.FONT_HERSHEY_SIMPLEX,max(.55,a*.8),(0,60,220),max(2,int(a*2)))
  from pathlib import Path
  cv.imwrite(str(Path(f).with_suffix('.E43.jpg')),im)
