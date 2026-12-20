import sys,json,csv
sys.path.insert(0,'../01_App')
from app import combinar
from potente import seleccionar
from collections import Counter
cases=json.load(open('trabajo/casos.json'))
with open('trabajo/resultados.csv','w') as f:
 w=csv.writer(f);w.writerow(['serie','resolucion','peso_nuevo','peso_yolo','archivo','real','predicha','exacta','aciertos'])
 for sp in ('val','hist'):
  for i in [3,4]:
   for a,b in [(0,0),(1,0),(.5,0),(.5,.25)]:
    hit=Counter();fp=Counter();n=0;errores=[]
    for k,r in cases.items():
        if sp!=r[0]:continue
        real=r[1];out,_=combinar(r[2],seleccionar(r[i],a,b))
        pred=sorted(x[0] for x in out);n+=real==pred
        if pred!=real:errores.append((k,pred))
        ok=Counter(pred)&Counter(real)
        hit+=ok;fp+=Counter(pred)-ok
        w.writerow([sp,[1088,1408][i-3],a,b,k,real,pred,int(pred==real),sum(ok.values())])
    print(sp,i,a,b,n,sum(hit.values()),hit[2],hit[7],fp[2],fp[7],','.join(k[:-4] for k,v in errores))
