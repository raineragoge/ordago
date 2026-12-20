"""Arranca MLflow, importa los registros y mantiene el servidor activo."""
import argparse, os, sys, subprocess, time, urllib.request
from pathlib import Path
from importar_experimentos import load_and_validate, import_runs

p=argparse.ArgumentParser()
p.add_argument('--host',default='127.0.0.1')
p.add_argument('--port',type=int,default=5001)
p.add_argument('--data',default=str(Path(__file__).resolve().parent/'datos_mlflow'))
a=p.parse_args(); data=Path(a.data).resolve();data.mkdir(parents=True,exist_ok=True)
art=data/'artifacts';art.mkdir(exist_ok=True)
uri=f'http://127.0.0.1:{a.port}'
cmd=[sys.executable,'-m','mlflow','server','--host',a.host,'--port',str(a.port),'--backend-store-uri','sqlite:///'+(data/'ordago.db').as_posix(),'--serve-artifacts','--artifacts-destination',str(art),'--default-artifact-root','mlflow-artifacts:/']
rr=load_and_validate()
server=subprocess.Popen(cmd)
try:
    for i in range(180):
        if server.poll() is not None: raise RuntimeError('El servidor MLflow se ha cerrado.')
        try:
            with urllib.request.urlopen(uri+'/health',timeout=2) as res:
                if res.status==200:break
        except OSError:pass
        time.sleep(1)
    else: raise RuntimeError('No se pudo conectar al servidor MLflow.')
    import_runs(uri,rr)
    print(f'ORDAGO MLflow listo: {uri}',flush=True)
    sys.exit(server.wait())
except KeyboardInterrupt:
    pass
finally:
    if server.poll() is None:
        server.terminate()
        try:server.wait(timeout=10)
        except subprocess.TimeoutExpired:server.kill()
