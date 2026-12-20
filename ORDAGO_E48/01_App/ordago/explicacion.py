"""Explicaciones para el jugador: por qué cada lance tiene esa valoración y esos puntos.

Mus a 4 reyes: el tres no cuenta como rey ni el dos como as.
"""
from ordago.mus import NOMBRES, ORDEN_JUEGO, puntos, tipo_pares, valorar_mano
from ordago.puntuacion import puntuar_mano

PLURAL = {1: "ases", 2: "doses", 3: "treses", 4: "cuatros", 5: "cincos", 6: "seises",
          7: "sietes", 10: "sotas", 11: "caballos", 12: "reyes"}
NOMBRE_LANCE = {"grande": "Grande", "chica": "Chica", "pares": "Pares", "juego": "Juego"}


def _gana(p):
    return f"Ganas este lance contra {p} de cada 100 manos rivales al azar."


def explicar_grande(mano, p):
    reyes = mano.count(12)
    alta = max(mano)
    if reyes >= 2:
        txt = (f"Llevas {reyes} reyes: para ganarte, el rival necesitaría todavía más reyes "
               f"(o los mismos y mejores cartas detrás), y eso casi nunca pasa.")
    elif reyes == 1:
        segunda = sorted(mano, reverse=True)[1]
        txt = (f"Llevas 1 rey. Ganas a todas las manos sin rey, pero pierdes contra las que tienen "
               f"2 reyes o 1 rey y una segunda carta mejor que tu {NOMBRES[segunda]}. "
               f"Por eso es media: los puntos salen altos porque la mayoría de rivales no llevan rey, "
               f"pero si el rival lleva rey ya no es segura.")
    else:
        txt = (f"No llevas ningún rey y tu carta más alta es {NOMBRES[alta]}. "
               f"Cualquier mano con un rey te gana, y más de un tercio de las manos llevan al menos uno.")
    if 3 in mano:
        txt += " Ojo: a 4 reyes el tres no cuenta como rey."
    return f"{txt} {_gana(p)}"


def explicar_chica(mano, p):
    ases = mano.count(1)
    baja = min(mano)
    if ases >= 2:
        txt = f"Llevas {ases} ases, lo mejor para Chica: solo te gana un rival con más ases, o con los mismos y cartas más bajas detrás."
    elif ases == 1:
        segunda = sorted(mano)[1]
        txt = (f"Llevas 1 as. Ganas a las manos sin as, pero pierdes contra 2 ases "
               f"o 1 as con una segunda carta más baja que tu {NOMBRES[segunda]}.")
    elif baja == 2:
        txt = "No llevas ases, pero tu carta más baja es un dos: solo te ganan las manos con as o con doses mejores."
    else:
        txt = (f"No llevas ases y tu carta más baja es {NOMBRES[baja]}. "
               f"Para Chica interesan cartas bajas (as, dos, tres).")
    if 2 in mano:
        txt += " Ojo: a 4 reyes el dos no cuenta como as."
    return f"{txt} {_gana(p)}"


def explicar_pares(mano, p):
    tipo, valores = tipo_pares(mano)
    if tipo is None:
        return ("No tienes cartas repetidas, así que no juegas a Pares (0 puntos). "
                "Orden de los pares: duples > medias > pareja.")
    if tipo == "pareja":
        v = valores[0]
        txt = (f"Pareja de {PLURAL[v]}: es el par más bajo (pareja < medias < duples). "
               f"Te ganan las parejas más altas, las medias y los duples.")
        txt += " Una pareja de reyes o caballos ya es media; las demás parejas son flojas." if v < 11 else \
               " Al ser de las parejas más altas, la valoramos como media."
        txt += (" Los puntos pueden salir altos porque muchos rivales no llevan pares, "
                "pero si el rival también tiene, una pareja baja suele perder.")
    elif tipo == "medias":
        txt = (f"Medias de {PLURAL[valores[0]]} (3 iguales): solo te ganan las medias más altas "
               f"y los duples. Por eso es fuerte.")
    else:
        if len(valores) == 1:
            txt = f"Cuatro {PLURAL[valores[0]]}: cuentan como duples, la mejor jugada de Pares."
        else:
            txt = (f"Duples ({PLURAL[valores[0]]} y {PLURAL[valores[1]]}): la mejor jugada de Pares; "
                   f"solo te ganan duples más altos.")
    return f"{txt} {_gana(p)}"


def explicar_juego(mano, p):
    total = sum(puntos(c) for c in mano)
    figuras = sum(1 for c in mano if c >= 10)
    suma = " + ".join(str(puntos(c)) for c in sorted(mano, reverse=True))
    if total >= 31:
        pos = ORDEN_JUEGO.index(total) + 1
        if total == 31:
            txt = f"Sumas {suma} = 31, el mejor juego posible. Solo empatas con otro 31."
        elif total in (32, 40):
            txt = (f"Sumas {suma} = {total}: es juego y de los buenos ({pos}º de 8). "
                   f"Te gana un 31{' o un 32' if total == 40 else ''}.")
        else:
            txt = (f"Sumas {suma} = {total}: es juego, pero de los peores ({pos}º de 8). "
                   f"El orden es 31 > 32 > 40 > 37 > 36 > 35 > 34 > 33.")
        return f"{txt} {_gana(p)}"
    txt = (f"Sumas {suma} = {total}: no llegas a 31, así que no tienes juego y se juega al Punto "
           f"(gana la suma más alta, máximo 30). Cualquier mano con juego te gana.")
    if figuras < 2:
        txt += " Las figuras valen 10: con más sotas, caballos o reyes sumarías más."
    return f"{txt} {_gana(p)}"


def resumen_mano(mano, p):
    lances = {k: p[k] for k in NOMBRE_LANCE}
    mejor = max(lances, key=lances.get)
    peor = min(lances, key=lances.get)
    notas = valorar_mano(mano)
    fuertes = [NOMBRE_LANCE[k] for k in NOMBRE_LANCE if notas[k]["nota"] == "fuerte"]
    if p["total"] >= 70:
        nivel = "Muy buena mano"
    elif p["total"] >= 50:
        nivel = "Mano decente"
    elif p["total"] >= 35:
        nivel = "Mano normalita"
    else:
        nivel = "Mano floja"
    txt = f"{nivel} ({p['total']}/100). Tu mejor lance es {NOMBRE_LANCE[mejor]} ({lances[mejor]}) "
    txt += f"y el peor {NOMBRE_LANCE[peor]} ({lances[peor]})."
    if fuertes:
        lista = fuertes[0] if len(fuertes) == 1 else ", ".join(fuertes[:-1]) + " y " + fuertes[-1]
        txt += f" Es una mano para apostar a {lista}."
    else:
        txt += " No tiene ningún lance fuerte: mejor no arriesgar mucho."
    return txt


def explicar(mano):
    """Devuelve {'resumen': str, 'grande': str, 'chica': str, 'pares': str, 'juego': str}."""
    mano = valorar_mano(mano)["mano"]
    p = puntuar_mano(mano)
    return {
        "resumen": resumen_mano(mano, p),
        "grande": explicar_grande(mano, p["grande"]),
        "chica": explicar_chica(mano, p["chica"]),
        "pares": explicar_pares(mano, p["pares"]),
        "juego": explicar_juego(mano, p["juego"]),
    }


if __name__ == "__main__":
    import sys
    mano = [int(x) for x in sys.argv[1:]] or [12, 12, 11, 1]
    for k, v in explicar(mano).items():
        print(f"{k}: {v}")
