"""Emparejamiento opcional de Mesa para una red local de confianza."""
import os, secrets, ipaddress, re
from fastapi import Request
from fastapi.responses import HTMLResponse, Response, JSONResponse
from pathlib import Path
root=Path(__file__).parent
def qr(url):
    import cv2 as cv
    im=cv.QRCodeEncoder_create().encode(url)
    im=cv.copyMakeBorder(im,4,4,4,4,cv.BORDER_CONSTANT,value=255)
    return cv.imencode('.png',cv.resize(im,None,fx=10,fy=10,interpolation=cv.INTER_NEAREST))[1].tobytes()

def instalar(app):
    ip=os.environ.get('ORDAGO_IP')
    if not ip:return
    addr=ipaddress.IPv4Address(ip)
    if not any(addr in ipaddress.ip_network(net) for net in ['10.0.0.0/8','172.16.0.0/12','192.168.0.0/16']):raise ValueError('Se requiere una IPv4 privada.')
    key=os.environ.get('ORDAGO_CLAVE','')
    if not re.fullmatch('[a-f0-9]{32}',key):raise ValueError('Falta la clave de acceso.')
    url=f'http://{addr}:8048/vincular#{key}'
    def autorizado(valor):
        return secrets.compare_digest(key.encode(),valor.encode())
    @app.middleware('http')
    async def acceso(request:Request,call_next):
        path=request.url.path
        if path not in ('/salud','/vincular') and not autorizado(request.cookies.get('mesa48','')):
            if path=='/':return HTMLResponse('<meta charset="utf-8"><h2>Órdago</h2>Escanea el QR actual del portátil para entrar.',status_code=401)
            return JSONResponse({'detail':'Escanea de nuevo el QR del portátil.'},401)
        r=await call_next(request)
        r.headers['Cache-Control']='no-store'
        r.headers['Referrer-Policy']='no-referrer'
        r.headers['X-Frame-Options']='DENY'
        return r
    @app.get('/salud')
    def salud():return {'ok':True}
    @app.get('/vincular')
    def entrada():
        return HTMLResponse("""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
        <body style="font:18px system-ui;background:#103e34;color:white;padding:2rem"><h1>Órdago</h1><p id="aviso">Abriendo la mesa…</p>
        <script>
        const k=location.hash.slice(1);history.replaceState(null,'','/vincular');
        fetch('/vincular',{method:'POST',headers:{'X-Mesa':k}}).then(r=>{
          if(!r.ok)throw Error();location.replace(location.hostname==='127.0.0.1'?'/conexion':'/')
        }).catch(()=>document.getElementById('aviso').textContent='No se pudo abrir la mesa. Escanea el QR actual desde la cámara del móvil.')
        </script></body>""")
    @app.post('/vincular')
    def vincular(request:Request):
        if not autorizado(request.headers.get('x-mesa','')):return Response(status_code=401)
        r=Response(status_code=204)
        r.set_cookie('mesa48',key,httponly=True,samesite='lax')
        return r
    @app.get('/conexion')
    def conexion():
        return HTMLResponse((root/'conexion.html').read_text(encoding='utf-8').replace('DIRECCION',str(addr)))
    @app.get('/mesa.png')
    def imagen():return Response(qr(url),media_type='image/png')
