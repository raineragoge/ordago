"""Modo aprendizaje: el jugador adivina la valoración de cada lance y se guarda su acierto.

Cada intento se guarda en un CSV (una fila por lance) para poder medir cómo
aprende el jugador con el tiempo:
- % de lances bien valorados (global y por lance)
- evolución del acierto mano a mano
- lance en el que más falla
"""
import csv
import random
from datetime import datetime
from pathlib import Path

import pandas as pd

from ordago.mus import VALORES_VALIDOS, valorar_mano

COLUMNAS = ["fecha", "jugador", "mano_id", "mano", "origen", "lance", "intento", "real", "acierto"]
LANCES = ("grande", "chica", "pares", "juego")
NOMBRE_LANCE = {"grande": "Grande", "chica": "Chica", "pares": "Pares", "juego": "Juego/Punto"}


def mano_aleatoria(rng=random):
    """Reparte 4 cartas de una baraja española de 40 (4 copias de cada valor)."""
    baraja = [v for v in VALORES_VALIDOS for _ in range(4)]
    return rng.sample(baraja, 4)


def corregir(mano, intentos):
    """Compara los intentos del jugador con la valoración de Órdago.

    intentos: dict lance -> "fuerte" | "media" | "floja" | "sin pares"
    Devuelve dict lance -> {"intento", "real", "acierto"}.
    """
    v = valorar_mano(mano)
    resultado = {}
    for lance in LANCES:
        real = v[lance]["nota"]
        intento = intentos.get(lance)
        resultado[lance] = {"intento": intento, "real": real, "acierto": intento == real}
    return resultado


def guardar(ruta, jugador, mano, correccion, origen="foto"):
    """Añade al CSV una fila por lance. Devuelve el id de la mano guardada."""
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    nuevo = not ruta.exists()
    fecha = datetime.now().isoformat(timespec="seconds")
    mano_id = f"{jugador}-{datetime.now():%Y%m%d%H%M%S%f}"
    with ruta.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS)
        if nuevo:
            w.writeheader()
        for lance, c in correccion.items():
            w.writerow({"fecha": fecha, "jugador": jugador, "mano_id": mano_id,
                        "mano": " ".join(str(x) for x in sorted(mano, reverse=True)),
                        "origen": origen, "lance": lance, "intento": c["intento"],
                        "real": c["real"], "acierto": int(c["acierto"])})
    return mano_id


def cargar(ruta, jugador=None):
    ruta = Path(ruta)
    if not ruta.exists():
        return pd.DataFrame(columns=COLUMNAS)
    df = pd.read_csv(ruta)
    if jugador:
        df = df[df["jugador"] == jugador]
    return df


def metricas(df):
    """Métricas de aprendizaje a partir del historial de un jugador."""
    if df.empty:
        return None
    por_mano = (df.groupby("mano_id", sort=False)
                  .agg(fecha=("fecha", "first"), aciertos=("acierto", "sum"), lances=("acierto", "size"))
                  .reset_index())
    por_mano["pct"] = 100 * por_mano["aciertos"] / por_mano["lances"]
    por_mano["n"] = range(1, len(por_mano) + 1)
    por_mano["media_movil"] = por_mano["pct"].rolling(5, min_periods=1).mean()
    por_lance = (df.groupby("lance")["acierto"].mean() * 100).reindex(LANCES).dropna()
    mitad = len(por_mano) // 2
    return {
        "manos": len(por_mano),
        "pct_global": 100 * df["acierto"].mean(),
        "por_lance": por_lance,
        "peor_lance": por_lance.idxmin() if not por_lance.empty and por_lance.min()<100 else None,
        "por_mano": por_mano,
        # Comparar la primera mitad de manos con la segunda: ¿mejora?
        "pct_inicio": por_mano["pct"].iloc[:mitad].mean() if mitad else None,
        "pct_final": por_mano["pct"].iloc[mitad:].mean() if mitad else None,
    }
