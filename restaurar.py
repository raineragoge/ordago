"""Restaura una copia por ruta, verificando los contenidos sin sobrescribir cambios."""
from pathlib import Path
from hashlib import sha256
from collections import defaultdict
import io, json, sys, zipfile

root = Path(__file__).resolve().parent
packs = root / 'paquetes'
index = json.loads((packs/'indice.json').read_text(encoding='utf8'))
prefixes = {'app':'ORDAGO_E48/', 'mlflow':'mlflow/', 'historial':'historial/', 'todo':''}
group = sys.argv[1] if len(sys.argv)>1 else 'todo'
if group not in prefixes:
    raise SystemExit('Uso: python restaurar.py [app|mlflow|historial|todo]')
targets = defaultdict(list)
for rel,key in index.items():
    if not rel.startswith(prefixes[group]):
        continue
    path = (root/rel).resolve()
    if not path.is_relative_to(root):
        raise ValueError(rel)
    targets[key].append(path)
print('Rutas a comprobar:', sum(map(len,targets.values())))
for archive in sorted(packs.glob('datos*.zip')) + [io.BytesIO(b''.join(p.read_bytes() for p in sorted(packs.glob('datos030.zip.*'))))]:
    with zipfile.ZipFile(archive) as z:
        for key in z.namelist():
            if key not in targets:
                continue
            data = z.read(key)
            if sha256(data).hexdigest()!=key:
                raise ValueError(f'Contenido incorrecto en {archive}')
            for path in targets.pop(key):
                if path.exists():
                    if path.read_bytes()!=data:
                        raise ValueError(f'Conservamos tu copia modificada. Muévela para continuar: {path}')
                    continue
                path.parent.mkdir(parents=True,exist_ok=True)
                with path.open('xb') as f:
                    f.write(data)
if targets:
    raise SystemExit(f'Faltan {len(targets)} contenidos. Comprueba los ZIP de paquetes.')
print('Restauración verificada.')
