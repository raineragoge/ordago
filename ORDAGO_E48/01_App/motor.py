"""Simulación condicional de cuatro manos sin reemplazo."""
from itertools import combinations_with_replacement
from math import comb
import numpy as np
from ordago.mus import VALORES_VALIDOS as V
from ordago.puntuacion import CLAVES
import explicar
H=list(combinations_with_replacement(V,4))
C=np.array([[h.count(x) for x in V] for h in H])
P=np.where((C==4).any(1)|((C==2).sum(1)==2),3,np.maximum(C.max(1)-1,0))
T=np.minimum(H,10).sum(1)
J=np.where(T==31,3,np.where(T>31,2,0))
def rank(fn):
 keys=[fn(h) for h in H]; order={v:i for i,v in enumerate(sorted(set(keys)))}
 return [order[k] for k in keys]
R=np.array([rank(fn) for fn in CLAVES.values()]).T
CH=np.array([[comb(i,j) for j in range(5)] for i in range(5)])
S={'rr':(C[:,-1]==2)&(P==1),'aa':(C[:,0]==2)&(P==1),'rrr':C[:,-1]==3,'aaa':C[:,0]==3,'trio':P==2,'duples':P==3,'poker':C.max(1)==4,'31':T==31,'juego':J>0,'30':T==30,'ciego':(J==0)&(P==0)}
def exigir(ok,msg):
 if not ok:raise ValueError(msg)
def simular(d,n=6000):
 h=tuple(sorted(d['mano']));exigir(h in H,'Confirma cuatro cartas válidas.')
 yo=H.index(h);pos=d.get('pos',0);exigir(pos in range(4),'Posición inválida.')
 quedan=4-C[yo]
 for x in d.get('fuera',[]):
  exigir(x in V,'Descarte inválido.');quedan[V.index(x)]-=1
 exigir(min(quedan)>=0 and quedan.sum()>=12,'Revisa las cartas descartadas y el posible rebarajado.')
 dec=d.get('decl',[[0,0]]*4)
 bets=d.get('bets',[{} for _ in range(4)])
 exigir(len(dec)==4 and all(len(row)==2 and all(x in (-1,0,1) for x in row) for row in dec),'Declaraciones inválidas.')
 exigir(len(bets)==4 and all(isinstance(b,dict) for b in bets),'Se requieren cuatro lances.')
 allowed=[]
 for i in range(4):
  mask=np.ones(len(H),bool)
  if i==2:
   for s in d.get('senas',[]):
    exigir(s in S,'Seña desconocida.');mask &= S[s]
  for k,metric in enumerate([P,J]):
   a=dec[i][k]
   if a:mask &= (metric>0) if a==1 else (metric==0)
  if i==0:exigir(mask[yo],'Tu declaración contradice tu mano.')
  else:
   weights=CH[quedan,C].prod(1)*mask
   exigir(weights.sum()>0,'Señas o declaraciones incompatibles con la baraja.')
   allowed.append(weights/weights.sum())
 # Proponer tres manos condicionadas independientes. Aceptar con la probabilidad
 # de que sus copias físicas no coincidan, corrigiendo el reparto conjunto.
 rng=np.random.default_rng(45);muestras=[];total=0
 for _ in range(30):
  a,b,c=[rng.choice(len(H),12000,p=w) for w in allowed]
  left=quedan-C[a];prob=CH[left,C[b]].prod(1)/CH[quedan,C[b]].prod(1)
  left=np.maximum(0,left-C[b]);prob*=CH[left,C[c]].prod(1)/CH[quedan,C[c]].prod(1)
  ok=rng.random(len(a))<prob
  sample=np.column_stack([np.full(len(a),yo),a,b,c])[ok]
  muestras.append(sample);total+=len(sample)
  if total>=n:break
 exigir(total>=min(1000,n),'Pocos repartos compatibles. Revisa las señas y declaraciones.')
 A=np.concatenate(muestras)[:n];orden=(np.arange(4)+pos)%4
 jug=J[A];pares=P[A];hay=jug.max(1)>0
 mejor=orden[np.argmax(R[A[:,orden]],axis=1)];winner=mejor%2
 objetivo=int(d.get('meta',40));score=d.get('score',[0,0])
 exigir(0<=max(score)<objetivo and min(score)>=0,'El marcador ya ha alcanzado la meta o es inválido.')
 # El deje se cobra en el momento. Los premios de pares y juego esperan al tanteo.
 score=list(score)
 final=-1
 for k,b in enumerate(bets):
  e=b.get('estado','paso')
  exigir(e in ('paso','cerrado','pendiente','aceptado','rechazado','ordago','ordago pendiente'),'Estado desconocido.')
  t=b.get('lado',0)
  exigir(t in (0,1) and 1<=int(b.get('deje',1))<=1000,'Pareja o deje inválido.')
  if e in ('aceptado','pendiente'):exigir(2<=int(b.get('cantidad',0))<=1000,'Envite inválido.')
  if e=='rechazado':
   score[t]+=int(b.get('deje',1))
   if score[t]>=objetivo:final=t;ultimo=k;break
  if e.startswith('ordago'):break
 estados=np.tile(np.array(score,dtype=int),(len(A),1));fin=np.full(len(A),final)
 result=[]
 for k,nombre in enumerate(['Grande','Chica','Pares','Juego / Punto']):
  bet=bets[k];amount=int(bet.get('cantidad',0));estado=bet.get('estado','paso')
  exigir(0<=amount<=1000,'Envite fuera de rango.')
  win=winner[:,k];active=(pares.max(1)>0) if k==2 else np.ones(len(A),bool)
  if k==2:bonus=pares
  elif k==3:bonus=jug
  else:bonus=np.zeros_like(A)
  extra=np.stack([bonus[:,::2].sum(1),bonus[:,1::2].sum(1)],axis=1)
  if k==3:extra[~hay]=1
  if estado in ['aceptado','pendiente','rechazado','ordago','ordago pendiente']:
   if k==2:exigir((extra>0).all(),'Para envidar a pares confirma que ambas parejas tienen pares.')
   if k==3:exigir((extra>0).all() and (hay.all() or not hay.any()),'Confirma quién tiene juego antes del envite a juego o punto.')
  if k==3:
   nombre='Juego' if hay.all() else 'Punto' if not hay.any() else nombre
  lado=int(bet.get('lado',0));deje=int(bet.get('deje',1))
  base=amount if estado in ['aceptado','pendiente'] else int(k<2)
  if estado=='rechazado':win=np.full(len(A),lado);base=deje
  gain=base+extra[np.arange(len(A)),win]
  delta=np.where(active,np.where(win==0,gain,-gain),0)
  prop=float(np.mean((win==0)&active));ev=float(delta.mean())
  info=dict(nombre=nombre,prob=round(100*prop,1),sin=round(100*(~active).mean(),1),ve=round(ev,2),estado=estado)
  if estado=='pendiente' and lado==1:
   no=-deje-extra[:,1].mean()
   info.update(no=round(float(no),2),consejo='Querer' if ev>no else 'No querer' if ev<no else 'Indiferente')
  if estado.startswith('ordago'):
   info['ve']=None
  gana=active&(win==0)
  info['explicacion']=explicar.lance(k,list(h),info,len(A),100*float(np.mean(gana&(mejor[:,k]==0))),100*float(np.mean(gana&(mejor[:,k]==2))),estado,amount,deje,lado)
  if final>=0:
   result.append(info)
   if k==ultimo:break
   continue
  if estado.startswith('ordago'):
   fin=win.copy();result.append(info);break
  result.append(info)
  if estado=='rechazado':gain=gain-deje
  live=fin<0
  for team in [0,1]:
   estados[:,team]+=np.where(live&active&(win==team),gain,0)
   fin[estados[:,team]>=objetivo]=team
 return dict(n=len(A),contexto=explicar.contexto(pos,d.get('senas',[]),d.get('fuera',[]),dec),lances=result,juego=round(float(hay.mean()*100),1),cierre=[round(float((fin==i).mean()*100),1) for i in (0,1)])
