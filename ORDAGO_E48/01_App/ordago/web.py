"""Órdago: servidor web. Sirve la página HTML (ordago/static/index.html) y una API JSON.

Uso:
    python -m ordago.web --modelo best.pt          # abre http://127.0.0.1:8000
Sin --modelo la página funciona igual, pero las cartas se eligen a mano o al azar.

API:
    GET  /api/estado                  ¿hay modelo cargado?
    POST /api/detectar   (foto, conf) cartas detectadas + imagen con las cajas
    POST /api/valorar    {mano}       valoración por lance + puntuación 0-100
    GET  /api/mano_aleatoria
    POST /api/comprobar  {jugador, mano, intentos, origen}  corrige y guarda el intento
    GET  /api/progreso?jugador=       métricas de aprendizaje
"""
import argparse
import base64
import io
import os
from pathlib import Path

import numpy as np
import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from PIL import Image, ImageOps
from pydantic import BaseModel

from ordago import aprendizaje
from ordago.deteccion import detectar
from ordago.explicacion import explicar
from ordago.mus import NOMBRES, valorar_mano
from ordago.puntuacion import puntuar_mano

ESTATICOS = Path(__file__).parent / "static"
CONFIG = {"ruta_modelo": os.environ.get("ORDAGO_MODELO"), "modelo": None,
          "historial": os.environ.get("ORDAGO_HISTORIAL", "historial_aprendizaje.csv")}

app = FastAPI(title="Órdago")


def modelo():
    if CONFIG["modelo"] is None and CONFIG["ruta_modelo"]:
        from ultralytics import YOLO
        CONFIG["modelo"] = YOLO(CONFIG["ruta_modelo"])
    return CONFIG["modelo"]


def _mano_valida(mano):
    try:
        mano = [int(c) for c in mano]
        if any(mano.count(c) > 4 for c in mano):
            raise ValueError("No puede haber más de 4 cartas del mismo valor.")
        valorar_mano(mano)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return mano


def informe(mano):
    v = valorar_mano(mano)
    p = puntuar_mano(mano)
    ex = explicar(mano)
    lances = []
    for clave, nombre in (("grande", "Grande"), ("chica", "Chica"), ("pares", "Pares"), ("juego", None)):
        d = v[clave]
        if clave == "juego":
            nombre = "Juego" if d["lance"] == "juego" else "Punto"
        lances.append({"lance": clave, "nombre": nombre, "nota": d["nota"],
                       "puntos": p[clave], "detalle": d["detalle"], "porque": ex[clave]})
    return {"mano": v["mano"], "nombres": [NOMBRES[c] for c in v["mano"]],
            "puntuacion": p["total"], "resumen": ex["resumen"], "lances": lances}


@app.get("/")
def inicio():
    return FileResponse(ESTATICOS / "index.html")


@app.get("/api/estado")
def estado():
    return {"modelo": bool(CONFIG["ruta_modelo"]), "ruta_modelo": CONFIG["ruta_modelo"]}


@app.post("/api/detectar")
async def api_detectar(foto: UploadFile = File(...), conf: float = Form(0.5)):
    if modelo() is None:
        raise HTTPException(503, "No hay modelo cargado: arranca el servidor con --modelo best.pt")
    try:
        img = ImageOps.exif_transpose(Image.open(io.BytesIO(await foto.read()))).convert("RGB")
    except Exception:
        raise HTTPException(400, "No se ha podido leer la imagen.")
    cartas, dets, res = detectar(modelo(), np.array(img)[..., ::-1], conf)   # YOLO espera BGR
    pintada = Image.fromarray(res.plot()[..., ::-1])
    pintada.thumbnail((1280, 1280))
    buf = io.BytesIO()
    pintada.save(buf, format="JPEG", quality=85)
    return {"cartas": cartas, "detecciones": [{**d, "nombre": NOMBRES[d["valor"]]} for d in dets],
            "imagen": "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode(),
            "valoracion": informe(cartas) if len(cartas) == 4 else None}


class Mano(BaseModel):
    mano: list[int]


@app.post("/api/valorar")
def api_valorar(datos: Mano):
    return informe(_mano_valida(datos.mano))


@app.get("/api/mano_aleatoria")
def api_mano_aleatoria():
    return {"cartas": aprendizaje.mano_aleatoria()}


class Intento(BaseModel):
    jugador: str
    mano: list[int]
    intentos: dict[str, str]
    origen: str = "manual"


def _metricas_json(jugador):
    m = aprendizaje.metricas(aprendizaje.cargar(CONFIG["historial"], jugador or None))
    if m is None:
        return None
    pm = m["por_mano"]
    return {
        "manos": m["manos"],
        "pct_global": round(m["pct_global"], 1),
        "pct_inicio": None if m["pct_inicio"] is None else round(m["pct_inicio"], 1),
        "pct_final": None if m["pct_final"] is None else round(m["pct_final"], 1),
        "peor_lance": m["peor_lance"],
        "por_lance": {k: round(v, 1) for k, v in m["por_lance"].items()},
        "evolucion": [{"n": int(n), "pct": round(p, 1), "media": round(mm, 1)}
                      for n, p, mm in zip(pm["n"], pm["pct"], pm["media_movil"])],
    }


@app.post("/api/comprobar")
def api_comprobar(datos: Intento):
    jugador = datos.jugador.strip()
    if not jugador:
        raise HTTPException(400, "Escribe tu nombre para guardar tu progreso.")
    mano = _mano_valida(datos.mano)
    if any(not datos.intentos.get(l) for l in aprendizaje.LANCES):
        raise HTTPException(400, "Valora los 4 lances antes de comprobar.")
    corr = aprendizaje.corregir(mano, datos.intentos)
    aprendizaje.guardar(CONFIG["historial"], jugador, mano, corr, origen=datos.origen)
    return {"correccion": corr, "aciertos": sum(c["acierto"] for c in corr.values()),
            "valoracion": informe(mano), "progreso": _metricas_json(jugador)}


@app.get("/api/progreso")
def api_progreso(jugador: str = ""):
    return {"jugador": jugador.strip(), "progreso": _metricas_json(jugador.strip())}


def main():
    p = argparse.ArgumentParser(description="Órdago: servidor web")
    p.add_argument("--modelo", default=CONFIG["ruta_modelo"], help="ruta a best.pt")
    p.add_argument("--historial", default=CONFIG["historial"], help="CSV del modo aprendizaje")
    p.add_argument("--host", default="127.0.0.1", help="0.0.0.0 para abrirla desde el móvil en la misma wifi")
    p.add_argument("--puerto", type=int, default=8000)
    a = p.parse_args()
    CONFIG["ruta_modelo"], CONFIG["historial"] = a.modelo, a.historial
    if a.modelo:
        print(f"Cargando modelo {a.modelo} ...")
        modelo()
    else:
        print("Sin modelo: las cartas se eligen a mano o al azar.")
    print(f"Abre http://127.0.0.1:{a.puerto} en el navegador")
    uvicorn.run(app, host=a.host, port=a.puerto, log_level="warning")


if __name__ == "__main__":
    main()
