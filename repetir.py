"""Repite la evaluación o el ajuste en un directorio nuevo sin tocar los originales."""
from pathlib import Path
import os, shutil, subprocess, sys
from tempfile import mkdtemp

root = Path(__file__).resolve().parent
modo = sys.argv[1] if len(sys.argv)>1 else 'evaluar'
if modo not in ('evaluar','entrenar'):
    raise SystemExit('Uso: python repetir.py [evaluar|entrenar]')
def ejecutar(*args, cwd=root):
    subprocess.run([sys.executable,*args], cwd=cwd,check=True)
ejecutar('restaurar.py','app')
dest = root/'repeticion'
dest.mkdir(exist_ok=True)
run = Path(mkdtemp(dir=dest,prefix=modo+'-'))
print('Carpeta de resultados:',run,flush=True)
shutil.copytree(root/'ORDAGO_E48',run,dirs_exist_ok=True,
                ignore=shutil.ignore_patterns('datos','__pycache__','.pytest_cache','.venv'))
exp = run/'02_Experimento'
os.environ.update(YOLO_OFFLINE='true',OMP_NUM_THREADS='3',OPENBLAS_NUM_THREADS='1',ORDAGO_DATA=str(run/'datos'))
if modo=='entrenar':
    ejecutar('entrenar47.py',cwd=exp)
    print('Nuevo lector:',exp/'trabajo/lector47_repetido.pt')
else:
    ejecutar('verificar47.py',cwd=exp)
    ejecutar('verificar.py',str(exp/'trabajo/app.csv'))
