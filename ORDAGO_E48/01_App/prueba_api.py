from fastapi.testclient import TestClient
from app import app
cl=TestClient(app)
for pagina in ['/','/escuela','/api/estado']:
 r=cl.get(pagina);print(pagina,r.status_code);r.raise_for_status()
r=cl.post('/calcular',json={'mano':[12,12,7,2],'senas':['rr']});r.raise_for_status()
res=r.json()
assert res['contexto'] and all(i.get('explicacion') for i in res['lances'])
print('explicaciones',len(res['lances']))
