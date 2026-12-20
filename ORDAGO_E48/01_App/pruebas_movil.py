import os
import cv2 as cv,numpy as np
from pathlib import Path
from fastapi.testclient import TestClient
os.environ.update(ORDAGO_IP='192.168.1.23',ORDAGO_CLAVE='a1b2c3d4'*4)
from app import app
pc=TestClient(app)
assert pc.get('/salud').status_code==200
assert pc.get('/').status_code==401
assert pc.get('/mesa.png').status_code==401
assert pc.post('/vincular',headers={'X-Mesa':'incorrecta'}).status_code==401
assert pc.post('/vincular',headers={'X-Mesa':os.environ['ORDAGO_CLAVE']}).status_code==204
assert '192.168.1.23' in pc.get('/conexion').text
img=cv.imdecode(np.frombuffer(pc.get('/mesa.png').content,np.uint8),0)
url=cv.QRCodeDetector().detectAndDecode(img)[0]
assert url=='http://192.168.1.23:8048/vincular#'+os.environ['ORDAGO_CLAVE']
m=TestClient(app,base_url='http://192.168.1.23:8048')
assert m.get('/escuela').status_code==401
assert m.get('/vincular').status_code==200
assert m.post('/vincular',headers={'X-Mesa':url.split('#')[1]}).status_code==204
for path in ('/','/escuela','/api/estado'):
 assert m.get(path).status_code==200
print('QR decodificado y acceso verificado',flush=True)
d=m.post('/foto',files={'foto':('sietes.jpg',Path('ejemplos/sietes.jpg').read_bytes())}).json()
mano=sorted(x[0] for x in d['propuesta'])
assert mano==[5,7,7,7]
assert len(m.post('/calcular',json={'mano':mano}).json()['lances'])==4
print(mano,'OK')
