from pathlib import Path
import sys,csv,json,time
from collections import Counter
sys.path.insert(0,'../01_App')
from app import app
from fastapi.testclient import TestClient
client=TestClient(app)
assert client.post('/foto',files={'foto':('x',b'err')}).status_code==400
assert 'Registrar mano real' in client.get('/').text
with open('trabajo/app.csv','w') as f:
 w=csv.writer(f);w.writerow(['serie','foto','real','E45','E47','exacta45','exacta47','valores45','valores47','segundos'])
 for row in csv.DictReader(open('anterior.csv')):
    k=row['archivo'];gt=json.loads(row['real'])
    t=time.perf_counter();r=client.post('/foto',files={'foto':(k,Path('test',k).read_bytes())})
    r.raise_for_status();d=r.json()
    a=d['base'];b=sorted(x[0] for x in d['propuesta'])
    assert a==json.loads(row['fusion']),(k,a)
    def ac(z):return sum((Counter(gt)&Counter(z)).values())
    w.writerow(['historico',k,gt,a,b,int(a==gt),int(b==gt),ac(a),ac(b),round(time.perf_counter()-t,3)]);f.flush()
    print(k,b,flush=True)
 for im in Path('../01_App/ejemplos').glob('*.jpg'):
    d=client.post('/foto',files={'foto':(im.name,im.read_bytes())}).json()
    print(im.name,d['base'],sorted(x[0] for x in d['propuesta']),flush=True)
