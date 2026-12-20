"""E44. Lectura de esquinas, asociación espacial y voto por copia."""
from predecir import detectar,leer,V,p,cv,torch,np,json
from orientacion import estimar
from collections import Counter,defaultdict
from pathlib import Path
import argparse
def candidatos(im,ds=None):
 if ds is None:ds=detectar(im)
 gray=cv.cvtColor(cv.resize(im,(1024,1024),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
 ori=estimar(gray,[d['xywh'] for d in ds])
 return sorted([dict(cnn=d['cnn'],yolo=d['yolo'],conf=d['conf'],valor=V[int(np.argmax(d['cnn']))],score=d['conf']*max(d['cnn']),derecho=o,caja=d['xywh']) for d,o in zip(ds,ori)],key=lambda a:-a['score'])
def pareja(a,b):
 # Distancia en anchos de índice. Los extremos de una carta se separan en diagonal.
 x,y,w,h=a['caja'];u,v,r,t=b['caja'];esc=(max(w,h)+max(r,t))/2
 dx,dy=(u-x)/esc,(v-y)/esc
 return a['valor']==b['valor'] and dy>3 and dx>-6 and 7<=np.hypot(dx,dy)<=31 and .48<max(w,h)/max(r,t)<2.1
def elegir(ds,umbral=.10,prioridad=1,duplicados=True):
 ds=[d for d in ds if d['score']>=umbral]
 der=[d for d in ds if d['derecho']>=.5];inv=[d for d in ds if d['derecho']<.5]
 activos=list(der);descartados=[]
 for b in inv:
  matches=[a for a in activos if pareja(a,b)]
  if duplicados and matches:
   a=min(matches,key=lambda a:abs(np.linalg.norm(np.subtract(a['caja'][:2],b['caja'][:2]))/max(a['caja'][2:])-17))
   activos.remove(a);descartados.append(b)
 r=[d for d in ds if d not in descartados]
 r.sort(key=lambda d:d['score']+prioridad*int(d['derecho']>=.5),reverse=True)
 return r[:4]
def valores(r):return sorted(d['valor'] for d in r)
def votar(filas):
 # El segundo dos recibe un voto solo cuando hay al menos dos doses en ese fotograma.
 votos=defaultdict(list)
 for fila in filas:
  cnt=Counter()
  for d in sorted(fila,key=lambda a:-a['score']):
   v=d['valor'];cnt[v]+=1;votos[v,cnt[v]].append(d['score'])
 if not votos:return []
 ranking=sorted(votos,key=lambda k:(sum(votos[k]),len(votos[k]),-k[1],-k[0]),reverse=True)
 return sorted(k[0] for k in ranking[:4])
def consenso(ds,config):
 filas=[]
 for frame in ds:
  # Cada región aporta una sola clase, combinando los dos lectores de números.
  grupo=[]
  for d in frame:
   distrib=.5*np.array(d['cnn'])+.5*np.array(d['yolo'])
   grupo.append(dict(d,valor=V[int(distrib.argmax())],score=d['conf']*float(distrib.max())))
  grupo.sort(key=lambda d:-d['score'])
  filas.append(elegir(grupo,**config))
 return votar(filas),filas

def cuadros(f,n=8):
 cap=cv.VideoCapture(str(f));total=int(cap.get(cv.CAP_PROP_FRAME_COUNT))
 try:
  if not cap.isOpened() or total<=0:raise ValueError('Vídeo ilegible')
  ids=set(np.linspace(0,total-1,min(total,n)).astype(int))
  for j in range(total):
   if not cap.grab():break
   if j in ids:
    ok,im=cap.retrieve()
    if ok:
     im=cv.resize(im,(1024,1024),interpolation=cv.INTER_AREA)
     yield j,cv.imdecode(cv.imencode('.jpg',im,[cv.IMWRITE_JPEG_QUALITY,97])[1],1)
 finally:cap.release()
def pintar(im,fila):
 im=im.copy();h,w=im.shape[:2];a,b=w/1024,h/1024
 for d in fila:
  x,y,u,v=d['caja'];l,t=int((x-u/2)*a),int((y-v/2)*b)
  color=(60,200,30) if d['derecho']>=.5 else (20,155,255)
  cv.rectangle(im,(l,t),(int((x+u/2)*a),int((y+v/2)*b)),color,max(2,int(a*2)))
  cv.putText(im,str(d['valor']), (max(0,l),max(22,t-5)),cv.FONT_HERSHEY_SIMPLEX,max(.55,a*.7),color,max(2,int(a*2)))
 return im
def procesar(f):
 f=Path(f);config=json.loads((p/'regla.json').read_text())
 video=f.suffix.lower() in ['.mp4','.mov','.avi','.mkv','.webm','.m4v']
 filas=[];detalle=[]
 for j,im in (cuadros(f) if video else [(0,leer(f))]):
  ds=candidatos(im);r=elegir(ds,**config);filas.append(r)
  detalle.append(dict(frame=j,seleccion=r,candidatos=ds))
  if not video:cv.imwrite(str(f.with_suffix('.E44.jpg')),pintar(im,r))
 if not filas:raise ValueError('No hay fotogramas legibles')
 if video:
  mano,final=consenso([d['candidatos'] for d in detalle],config)
  for d,r in zip(detalle,final):d['seleccion']=r
 else:mano=valores(filas[0])
 salida=dict(mano=mano,estado='propuesta' if len(mano)==4 else 'incompleta',detalle=detalle)
 f.with_suffix('.E44.json').write_text(json.dumps(salida,indent=2))
 return mano
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('archivos',nargs='+')
 for f in parser.parse_args().archivos:print(f,procesar(f))
