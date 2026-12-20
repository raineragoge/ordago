import pytest
from app import combinar
from motor import simular,P,H

def run(h,**kw):
 return simular(dict(mano=h,**kw),1500)
def apuestas(*args):
 return list(args)+[{}]*(4-len(args))
@pytest.mark.parametrize('h,p', [((1,2,3,4),0),((1,1,3,4),1),((1,1,1,4),2),((1,1,4,4),3),((4,4,4,4),3)])
def test_pares(h,p):
 assert P[H.index(h)]==p
def test_senas():
 r=run([12,12,7,5],senas=['rr'])
 assert r['lances'][0]['prob']==100
 assert r==run([12,12,7,5],senas=['rr'])
def test_ases():
 assert run([1]*4)['lances'][1]['prob']==100
@pytest.mark.parametrize('kw',[dict(fuera=[12]),dict(senas=['rr']),dict(senas=['31','30']),dict(bets=apuestas(dict(estado='pendiente',cantidad=1)))])
def test_imposible(kw):
 with pytest.raises(ValueError):run([12]*4,**kw)
def test_punto():
 r=run([1,2,3,4],decl=[[-1,-1]]*4)
 assert r['lances'][2]['sin']==100 and r['lances'][3]['nombre']=='Punto'
def test_mano():
 h=[1,10,11,12]
 assert run(h)['lances'][3]['prob']==100
 assert run(h,pos=1)['lances'][3]['prob']<100
def test_deje():
 r=run([12]*4,score=[39,36],bets=apuestas(dict(estado='aceptado',cantidad=4),dict(estado='rechazado',lado=1,deje=4)))
 assert r['cierre']==[0,100] and r['lances'][1]['ve']==-4
def test_sin_doble_deje():
 r=run([1]*4,score=[39,38],bets=apuestas(dict(estado='rechazado',lado=1)))
 assert r['cierre']==[100,0]
def test_ordago():
 for e in ('ordago','ordago pendiente'):
  r=run([1]*4,score=[0,39],bets=apuestas(dict(estado='aceptado',cantidad=2),dict(estado=e)))
  assert r['cierre']==[100,0]
def test_consejo():
 l=run([12]*4,bets=apuestas(dict(estado='pendiente',cantidad=4,lado=1)))['lances'][0]
 assert l['consejo']=='Querer' and l['no']==-1 and l['ve']==4
def test_fusion():
 c=[dict(caja=[100*i,0,100*i+90,150],valor=4) for i in range(4)]
 n=[dict(caja=[100*i+10,10,12,15],valor=5,derecho=1) for i in range(4)]
 assert [x[0] for x in combinar(c,n)[0]]==[4]*4
 assert [x[0] for x in combinar(c[:1],n)[0]]==[5]*4
 assert [x[0] for x in combinar(c[:3],n[3:])[0]]==[4]*3+[5]
