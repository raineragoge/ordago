"""Importa evidencias históricas de ÓRDAGO a MLflow, sin entrenar ni cargar .pt."""
import argparse
import collections
import hashlib
import json
import math
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parent

def load_and_validate():
    runs = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8'))
    inventory = json.loads((ROOT / 'inventario.json').read_text(encoding='utf-8'))
    seen = {}
    for item in inventory:
        p = ROOT / item['path']
        if p not in seen:
            if not p.is_file():
                raise FileNotFoundError(p)
            seen[p] = hashlib.sha256(p.read_bytes()).hexdigest()
        if seen[p] != item['sha256']:
            raise ValueError(f'Checksum incorrecto: {p}')
    ids = set()
    for r in runs:
        if r['id'] in ids: raise ValueError(f'ID duplicado: {r["id"]}')
        ids.add(r['id'])
        for p in r['artifacts']:
            if ROOT / p not in seen: raise ValueError(f'Archivo sin inventario: {p}')
        for key, v in r['metrics'].items():
            if not math.isfinite(v): raise ValueError((r['id'], key, v))
        for key, step, v in r['series']:
            if not isinstance(step, int) or step < 0 or not math.isfinite(v):
                raise ValueError((r['id'], key, step, v))
    print(f'Validación: {len(runs)} registros, {len(seen)} archivos únicos, {len(set(r["experiment"] for r in runs))} experimentos.')
    return runs

def import_runs(uri, runs):
    from mlflow.tracking import MlflowClient
    from mlflow.entities import Metric, Param
    client = MlflowClient(tracking_uri=uri)
    imported = skipped = 0
    for exp, rr in sorted(_group(runs).items()):
        ex = client.get_experiment_by_name(exp)
        eid = ex.experiment_id if ex else client.create_experiment(exp)
        existing = {}
        for run in client.search_runs([eid], filter_string="tags.ordago_origen = 'archivo_historico'", max_results=1000):
            existing.setdefault(run.data.tags.get('ordago_id'), []).append(run)
        for r in rr:
            old = existing.get(r['id'], [])
            if any(x.info.status == 'FINISHED' and x.data.tags.get('ordago_importado') == 'si' for x in old):
                skipped += 1
                continue
            for x in old:
                if x.info.status == 'RUNNING': client.set_terminated(x.info.run_id, status='FAILED')
            tags = {**r['tags'], 'mlflow.runName': r['stage']+' | '+r['name'], 'ordago_id':r['id'], 'ordago_origen':'archivo_historico', 'etapa':r['stage'], 'fuente':r['source'], 'tipo_registro': 'documental' if r['name']=='archivo_evidencias' else 'despliegue' if r['stage']=='E48' else 'curva_entrenamiento' if r['series'] else 'evaluacion_o_configuracion'}
            rid = client.create_run(eid, tags={k:str(v) for k,v in tags.items()}).info.run_id
            try:
                pp = [Param(k,str(v)) for k,v in r['params'].items()]
                for i in range(0,len(pp),100): client.log_batch(rid, params=pp[i:i+100])
                now = int(time.time()*1000)
                metrics = [Metric(k,float(v),now,step) for k,step,v in r['series']]
                metrics += [Metric(k,float(v),now,0) for k,v in r['metrics'].items()]
                for i in range(0,len(metrics),500): client.log_batch(rid, metrics=metrics[i:i+500])
                for file in r['artifacts']:
                    p=Path(file)
                    client.log_artifact(rid, str(ROOT/p), artifact_path=p.parent.as_posix())
                client.set_tag(rid,'ordago_importado','si')
                client.set_terminated(rid, status='FINISHED')
                imported += 1
                if imported % 20 == 0: print(f'Importados {imported} registros...',flush=True)
            except BaseException:
                client.set_terminated(rid, status='FAILED')
                raise
    print(f'MLflow: {imported} nuevos, {skipped} ya existentes.',flush=True)

def _group(runs):
    groups=collections.defaultdict(list)
    for r in runs:groups[r['experiment']].append(r)
    return groups

if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--validar', action='store_true',help='Verifica inventario y métricas sin instalar MLflow.')
    p.add_argument('--uri',default='http://127.0.0.1:5001')
    a=p.parse_args(); rr=load_and_validate()
    if not a.validar: import_runs(a.uri,rr)
