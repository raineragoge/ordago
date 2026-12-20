"""Lógica del Mus a 4 reyes.

Recibe los valores de las 4 cartas (1-7, 10, 11, 12) y valora la mano en cada lance:
Grande, Chica, Pares y Juego (o Punto si no hay juego). Cada lance se califica
como "fuerte", "media" o "floja".

Reglas usadas (Mus a 4 reyes: los treses y los doses valen lo suyo):
- Grande: gana la carta más alta (12 > 11 > 10 > 7 > ... > 1).
- Chica: gana la carta más baja (1 < 2 < ... < 12).
- Pares: pareja (2 iguales), medias (3 iguales), duples (2 parejas o 4 iguales).
- Juego: suma con figuras (10, 11, 12) = 10 puntos. Hay juego con 31 o más.
  Orden: 31 > 32 > 40 > 37 > 36 > 35 > 34 > 33. Sin juego se juega al Punto
  (gana la suma más alta, como mucho 30).

Los umbrales de fuerte/media/floja son un criterio del equipo y se pueden ajustar
en las funciones de cada lance.
"""
from collections import Counter

VALORES_VALIDOS = (1, 2, 3, 4, 5, 6, 7, 10, 11, 12)
NOMBRES = {1: "as", 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis",
           7: "siete", 10: "sota", 11: "caballo", 12: "rey"}
ORDEN_JUEGO = [31, 32, 40, 37, 36, 35, 34, 33]


def puntos(carta):
    """Puntos de una carta para el Juego: las figuras valen 10."""
    return 10 if carta >= 10 else carta


def _validar(mano):
    mano = [int(c) for c in mano]
    if len(mano) != 4:
        raise ValueError(f"Una mano de Mus tiene 4 cartas, no {len(mano)}: {mano}")
    for c in mano:
        if c not in VALORES_VALIDOS:
            raise ValueError(f"Valor de carta no válido: {c}")
    return mano


def valorar_grande(mano):
    reyes = mano.count(12)
    if reyes >= 2:
        nota = "fuerte"
    elif reyes == 1:
        nota = "media"
    else:
        nota = "floja"
    altas = sorted(mano, reverse=True)
    return {"nota": nota, "detalle": f"{reyes} rey(es); cartas de mayor a menor: {altas}"}


def valorar_chica(mano):
    ases = mano.count(1)
    if ases >= 2:
        nota = "fuerte"
    elif ases == 1 or min(mano) == 2:
        nota = "media"
    else:
        nota = "floja"
    bajas = sorted(mano)
    return {"nota": nota, "detalle": f"{ases} as(es); cartas de menor a mayor: {bajas}"}


def tipo_pares(mano):
    """Devuelve (tipo, valores) con tipo en {None, 'pareja', 'medias', 'duples'}."""
    repetidas = sorted((v for v, n in Counter(mano).items() if n >= 2), reverse=True)
    cuentas = sorted(Counter(mano).values(), reverse=True)
    if cuentas[0] == 4 or cuentas[:2] == [2, 2]:
        return "duples", repetidas
    if cuentas[0] == 3:
        return "medias", repetidas
    if cuentas[0] == 2:
        return "pareja", repetidas
    return None, []


def valorar_pares(mano):
    tipo, valores = tipo_pares(mano)
    if tipo is None:
        return {"nota": "sin pares", "detalle": "no hay cartas repetidas"}
    if tipo in ("duples", "medias"):
        nota = "fuerte"
    elif valores[0] >= 11:          # pareja de reyes o de caballos
        nota = "media"
    else:
        nota = "floja"
    nombres = ", ".join(NOMBRES[v] for v in valores)
    return {"nota": nota, "detalle": f"{tipo} de {nombres}"}


def valorar_juego(mano):
    total = sum(puntos(c) for c in mano)
    if total >= 31:
        if total == 31:
            nota = "fuerte"
        elif total in (32, 40):
            nota = "media"
        else:
            nota = "floja"
        posicion = ORDEN_JUEGO.index(total) + 1
        return {"lance": "juego", "nota": nota, "puntos": total,
                "detalle": f"juego de {total} ({posicion}º de 8 en el orden del juego)"}
    # Sin juego: se juega al Punto
    if total >= 29:
        nota = "fuerte"
    elif total >= 26:
        nota = "media"
    else:
        nota = "floja"
    return {"lance": "punto", "nota": nota, "puntos": total,
            "detalle": f"sin juego: {total} al punto"}


def valorar_mano(mano):
    """Valora una mano de 4 cartas en todos los lances."""
    mano = _validar(mano)
    return {
        "mano": sorted(mano, reverse=True),
        "grande": valorar_grande(mano),
        "chica": valorar_chica(mano),
        "pares": valorar_pares(mano),
        "juego": valorar_juego(mano),
    }


def resumen(valoracion):
    """Texto legible con la valoración de cada lance."""
    v = valoracion
    cartas = " ".join(NOMBRES[c] for c in v["mano"])
    j = v["juego"]
    lineas = [
        f"Mano: {cartas}",
        f"  Grande: {v['grande']['nota']:<9} ({v['grande']['detalle']})",
        f"  Chica:  {v['chica']['nota']:<9} ({v['chica']['detalle']})",
        f"  Pares:  {v['pares']['nota']:<9} ({v['pares']['detalle']})",
        f"  {j['lance'].capitalize() + ':':<7} {j['nota']:<9} ({j['detalle']})",
    ]
    return "\n".join(lineas)


if __name__ == "__main__":
    import sys
    mano = [int(x) for x in sys.argv[1:]] or [12, 12, 11, 1]
    print(resumen(valorar_mano(mano)))
