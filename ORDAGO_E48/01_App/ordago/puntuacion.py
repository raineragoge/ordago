"""Puntuación numérica de una mano de Mus a 4 reyes (0-100).

Idea: para cada lance calculamos la probabilidad de que nuestra mano gane a la
mano de un rival al azar, repartida con las 36 cartas que quedan en la baraja
(baraja española de 40 cartas: 1-7, sota, caballo y rey, 4 palos).

    puntos del lance = 100 * (P(ganar) + 0,5 * P(empate))

Un empate se cuenta como medio punto porque en el Mus lo decide quién es mano.
La puntuación total de la mano es la media de los cuatro lances.

Reglas a 4 reyes: los treses y los doses valen lo suyo (no hay 3 = rey ni 2 = as).
Se enumeran todas las manos rivales posibles (agrupadas por valores), así que el
resultado es exacto, no una simulación.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations_with_replacement
from math import comb

from ordago.mus import ORDEN_JUEGO, VALORES_VALIDOS, _validar, puntos, tipo_pares

LANCES = ("grande", "chica", "pares", "juego")
COPIAS_POR_VALOR = 4


# --- Clave de cada lance: una tupla; la tupla mayor gana el lance ------------

def clave_grande(mano):
    return tuple(sorted(mano, reverse=True))


def clave_chica(mano):
    # Gana la carta más baja: negamos para que "mayor tupla" = mejor mano.
    return tuple(-c for c in sorted(mano))


def clave_pares(mano):
    tipo, valores = tipo_pares(mano)
    if tipo is None:
        return (0,)
    if tipo == "duples":
        if len(valores) == 1:        # 4 cartas iguales = duples de ese valor
            valores = valores * 2
        return (3, valores[0], valores[1])
    return ({"pareja": 1, "medias": 2}[tipo], valores[0])


def clave_juego(mano):
    total = sum(puntos(c) for c in mano)
    if total >= 31:                  # cualquier juego gana al punto
        return (1, len(ORDEN_JUEGO) - ORDEN_JUEGO.index(total))
    return (0, total)


CLAVES = {"grande": clave_grande, "chica": clave_chica,
          "pares": clave_pares, "juego": clave_juego}


# --- Manos rivales posibles ------------------------------------------------------

@lru_cache(maxsize=None)
def _manos_rivales(quedan):
    """Lista de (mano, nº de combinaciones) con las cartas que quedan.

    `quedan` es una tupla (valor, copias) para cada valor de la baraja.
    """
    copias = dict(quedan)
    resultado = []
    for mano in combinations_with_replacement(VALORES_VALIDOS, 4):
        n = 1
        for v, k in Counter(mano).items():
            n *= comb(copias[v], k)
            if n == 0:
                break
        if n:
            resultado.append((mano, n))
    return resultado


def puntuar_mano(mano):
    """Devuelve {'grande': 0-100, 'chica': ..., 'pares': ..., 'juego': ..., 'total': ...}.

    Si la mano no tiene pares, el lance de pares vale 0 (no se juega).
    """
    mano = _validar(mano)
    usadas = Counter(mano)
    quedan = tuple((v, COPIAS_POR_VALOR - usadas[v]) for v in VALORES_VALIDOS)
    if any(k < 0 for _, k in quedan):
        raise ValueError(f"Hay más de 4 cartas de un mismo valor: {mano}")
    rivales = _manos_rivales(quedan)
    total_manos = sum(n for _, n in rivales)

    resultado = {}
    for lance, clave in CLAVES.items():
        mia = clave(mano)
        if lance == "pares" and mia == (0,):
            resultado[lance] = 0
            continue
        gano = empato = 0
        for rival, n in rivales:
            suya = clave(rival)
            if mia > suya:
                gano += n
            elif mia == suya:
                empato += n
        resultado[lance] = round(100 * (gano + 0.5 * empato) / total_manos)
    resultado["total"] = round(sum(resultado[l] for l in LANCES) / len(LANCES))
    return resultado


if __name__ == "__main__":
    import sys
    mano = [int(x) for x in sys.argv[1:]] or [12, 12, 11, 1]
    print(mano, puntuar_mano(mano))
