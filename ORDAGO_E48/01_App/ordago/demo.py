"""Demo de Órdago: foto de una mano -> cartas detectadas con YOLO -> valoración del Mus.

Uso:
    python -m ordago.demo --modelo best.pt --imagen mano.jpg [--conf 0.5] [--salida resultado.jpg]
"""
import argparse
import json

from ultralytics import YOLO

from ordago.deteccion import detectar
from ordago.mus import resumen, valorar_mano
from ordago.puntuacion import puntuar_mano


def detectar_cartas(modelo, imagen, conf=0.5):
    """Devuelve (valores de las 4 cartas con más confianza, [(confianza, valor)], resultado de YOLO)."""
    cartas, dets, res = detectar(modelo, imagen, conf)
    return cartas, [(d["confianza"], d["valor"]) for d in dets], res


def main():
    p = argparse.ArgumentParser(description="Órdago: valora una mano de Mus a partir de una foto")
    p.add_argument("--modelo", required=True, help="ruta a best.pt")
    p.add_argument("--imagen", required=True, help="foto de la mano (4 cartas vistas desde arriba)")
    p.add_argument("--conf", type=float, default=0.5, help="umbral de confianza (por defecto 0.5)")
    p.add_argument("--salida", default="resultado.jpg", help="imagen con las cajas dibujadas")
    p.add_argument("--json", action="store_true", help="imprimir el resultado en JSON")
    a = p.parse_args()

    modelo = YOLO(a.modelo)
    cartas, detecciones, res = detectar_cartas(modelo, a.imagen, a.conf)
    res.save(filename=a.salida)

    print(f"Detecciones (confianza, carta): {[(round(c, 2), v) for c, v in detecciones]}")
    print(f"Imagen con cajas: {a.salida}")
    if len(cartas) < 4:
        print(f"Solo se han detectado {len(cartas)} cartas: no se puede valorar la mano. "
              "Prueba con otra foto o baja el umbral con --conf.")
        return
    valoracion = valorar_mano(cartas)
    valoracion["puntuacion"] = puntuar_mano(cartas)
    print(json.dumps(valoracion, ensure_ascii=False, indent=2) if a.json else resumen(valoracion))
    print(f"Puntuación de la mano: {valoracion['puntuacion']['total']}/100 {valoracion['puntuacion']}")


if __name__ == "__main__":
    main()
