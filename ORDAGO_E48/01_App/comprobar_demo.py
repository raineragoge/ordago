"""Comprueba la API del contenedor activo con tres fotos conocidas."""
from pathlib import Path
import httpx
import sys,os
url=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8000'
with httpx.Client(base_url=url,timeout=120,trust_env=False) as cl:
 if os.getenv('ORDAGO_CLAVE'):
    cl.post('/vincular',headers={'X-Mesa':os.environ['ORDAGO_CLAVE']}).raise_for_status()
    cl.get('/mesa.png').raise_for_status()
    print('Acceso movil y QR disponibles.')
 assert 'Registrar mano real' in cl.get('/').raise_for_status().text
 for nombre,esperado in [('separadas',[7,10,11,12]),('abanico',[10,11,12,12]),('sietes',[5,7,7,7])]:
    f=Path('ejemplos')/(nombre+'.jpg')
    d=cl.post('/foto',files={'foto':(f.name,f.read_bytes())}).raise_for_status().json()
    mano=sorted(x[0] for x in d['propuesta'])
    print(nombre,'E45',d['base'],'E47',mano,'esperado',esperado,flush=True)
    assert mano==esperado, 'La lectura difiere del resultado de referencia'
 r=cl.post('/calcular',json={'mano':[12,12,7,2],'senas':['rr']}).raise_for_status().json()
 assert len(r['lances'])==4 and all(l['explicacion'] for l in r['lances'])
 print('OK. Tres fotos y cuatro lances comprobados.')
