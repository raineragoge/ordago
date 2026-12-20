from pathlib import Path
import sys,sqlite3,json,threading,os,base64,io
import numpy as np
from PIL import Image,ImageOps
from fastapi import File,UploadFile,HTTPException
from fastapi.responses import FileResponse
from ordago.web import app,CONFIG,ESTATICOS,modelo,detectar,aprendizaje
from motor import simular
root=Path(__file__).parent.resolve()
sys.path.insert(0,str(root/'modelos'))
data=Path(os.environ.get('ORDAGO_DATA',root/'datos'));data.mkdir(parents=True,exist_ok=True)
CONFIG.update(ruta_modelo=str(root/'modelos/best.pt'),historial=str(data/'historial.csv'))
lock=threading.Lock()
@app.get('/escuela')
def escuela():return FileResponse(ESTATICOS/'escuela.html')
@app.post('/calcular')
def calc(d:dict):
 try:return simular(d)
 except (ValueError,TypeError,KeyError,IndexError) as e:raise HTTPException(400,str(e))
def conn():
 db=sqlite3.connect(data/'partidas.sqlite')
 db.execute("CREATE TABLE IF NOT EXISTS sesiones(id TEXT PRIMARY KEY, contenido TEXT, fecha TEXT)")
 return db
@app.put('/sesion/{id}')
def guardar(id:str,d:dict):
 with conn() as db:db.execute("INSERT OR REPLACE INTO sesiones VALUES(?,?,datetime('now'))",(id,json.dumps(d)))
 return {'ok':True}
@app.get('/sesion/{id}')
def leer(id:str):
 with conn() as db:r=db.execute("SELECT contenido FROM sesiones WHERE id=?",(id,)).fetchone()
 return json.loads(r[0]) if r else None
def combinar(cartas,nums):
 # Un número por carta. Los índices sobrantes solo se añaden fuera de todas las cajas.
 cajas=cartas[:4];usados=set();alerta=[];out=[]
 for c in cajas:
  l,t,r,b=c['caja']
  opciones=[]
  for i,q in enumerate(nums):
   x,y,w,h=q['caja']
   if i in usados or not (l<=x<=r and t<=y<=b):continue
   a,z=(l,t) if q['derecho']>=.5 else (r,b)
   dist=((x-a)/max(r-l,1))**2+((y-z)/max(b-t,1))**2
   opciones.append((dist,i))
  acuerdo=False
  if opciones:
   _,i=min(opciones);usados.add(i);acuerdo=nums[i]['valor']==c['valor']
   if not acuerdo:alerta.append('Los modelos discrepan. Revisa la mano.')
  out.append([c['valor'],'Ambos' if acuerdo else 'Carta',c['caja']])
 def numero(q):
  x,y,w,h=q['caja'];return [q['valor'],'Número',[x-w/2,y-h/2,x+w/2,y+h/2]]
 def solap(a,b):
  l,t,r,h=a['caja'];x,y,u,v=b['caja']
  return max(0,min(r,u)-max(l,x))*max(0,min(h,v)-max(t,y))/max(1,min((r-l)*(h-t),(u-x)*(v-y)))
 abanico=any(solap(a,b)>.3 for i,a in enumerate(cajas) for b in cajas[:i])
 if len(nums)==4 and (len(cajas)<4 or abanico):
  out=list(map(numero,nums))
 elif len(cajas)<4:
  for i,q in enumerate(nums):
   x,y,*_=q['caja']
   if i not in usados and not any(l<=x<=r and t<=y<=b for l,t,r,b in [c['caja'] for c in cajas]) and len(out)<4:out.append(numero(q))
 if len(out)<4:alerta.append('Faltan cartas. Completa o repite la foto.')
 if len(cartas)>4:alerta.append('Hay más de cuatro detecciones.')
 return out,' '.join(dict.fromkeys(alerta))
@app.post('/foto')
def foto(foto:UploadFile=File(...)):
 from potente import fotografiar,cv,torch
 try:im=np.array(ImageOps.exif_transpose(Image.open(foto.file)).convert('RGB'))[:,:,::-1].copy()
 except Exception:raise HTTPException(400,'Imagen ilegible')
 h,w=im.shape[:2]
 with lock:
  torch.set_num_threads(3);cv.setNumThreads(1)
  _,cartas,_=detectar(modelo(),im,.5)
  original,nums=fotografiar(im)
 for c in cartas:c['caja']=[z*1024/(h if i%2 else w) for i,z in enumerate(c['caja'])]
 out,warn=combinar(cartas,nums)
 base=sorted(x[0] for x in combinar(cartas,original)[0])
 if base!=sorted(x[0] for x in out):warn+=" E45 y E47 discrepan. Revisa los índices."
 img=cv.resize(im,(max(1,int(950*w/max(h,w))),max(1,int(950*h/max(h,w)))))
 for v,src,rect in out:
  x,y,a,b=[int(z*img.shape[i%2^1]/1024) for i,z in enumerate(rect)]
  col=(30,180,255) if src=='Número' else (100,220,50)
  cv.rectangle(img,(x,y),(a,b),col,2);cv.putText(img,str(v),(x,max(20,y-5)),cv.FONT_HERSHEY_SIMPLEX,.7,col,2)
 return dict(base=base,propuesta=out,cartas=[x['valor'] for x in cartas],numeros=[x['valor'] for x in nums],aviso=warn,imagen=base64.b64encode(cv.imencode('.jpg',img)[1]).decode())

from movil import instalar
instalar(app)
