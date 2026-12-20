"""Recuento independiente por multiconjunto, sin librerías externas."""
from collections import Counter
import csv, json, sys
from pathlib import Path
base = Path(__file__).resolve().parent
def calcular(f):
    with open(f, encoding="utf-8-sig") as src:
        filas = list(csv.DictReader(src))
    if len(filas)!=22 or len({r["foto"] for r in filas})!=22:
        raise ValueError("Se esperaban 22 fotos distintas")
    for modelo, esperado in [("E45",(13,74)), ("E47",(15,79))]:
        manos = cartas = 0
        for r in filas:
            real = Counter(json.loads(r["real"]))
            if sum(real.values())!=4:
                raise ValueError(r["foto"])
            pred = Counter(json.loads(r[modelo]))
            manos += real == pred
            cartas += sum((real & pred).values())
        print(f"{modelo}  {manos}/22 manos ({manos/22:.2%})  {cartas}/88 valores ({cartas/88:.2%})")
        if (manos,cartas)!=esperado:
            raise ValueError("Resultado diferente al informe")
if __name__=="__main__":
    calcular(sys.argv[1] if len(sys.argv)>1 else base/"ORDAGO_E48/02_Experimento/trabajo/app.csv")
