"""Explicaciones en lenguaje sencillo de la puntuación de cada lance en la Mesa.

motor.simular llama a estas funciones y añade a cada lance una lista de frases
(`explicacion`) y al resultado un `contexto` común (posición, señas, descartes).
"""
from collections import Counter
from ordago.mus import NOMBRES, ORDEN_JUEGO, tipo_pares, puntos

JUGADORES = ['Yo', 'Rival 1', 'Compañero', 'Rival 2']
QUIEN = ['Tú', 'Rival 1', 'Tu compañero', 'Rival 2']
PLURAL = {1: 'ases', 2: 'doses', 3: 'treses', 4: 'cuatros', 5: 'cincos', 6: 'seises',
          7: 'sietes', 10: 'sotas', 11: 'caballos', 12: 'reyes'}
SENAS = {'rr': 'dos reyes', 'aa': 'dos ases', 'rrr': 'tres reyes', 'aaa': 'tres ases',
         'trio': 'medias', 'duples': 'duples', 'poker': 'cuatro iguales', '31': '31',
         'juego': 'juego', '30': '30 al punto', 'ciego': 'ciego (sin pares ni juego)'}


def _n(x):
    """Número con coma decimal, sin decimales sobrantes."""
    x = round(float(x), 1)
    return (str(int(x)) if x == int(x) else str(x)).replace('.', ',')


def _lista(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' y ' + xs[-1]


def _cartas(mano, reverse):
    return _lista(NOMBRES[c] for c in sorted(mano, reverse=reverse))


def contexto(pos, senas, fuera, decl):
    orden = [(pos + i) % 4 for i in range(4)]
    puesto = orden.index(0) + 1
    f = [("Eres mano (hablas el primero). " if pos == 0 else f"{QUIEN[pos]} es mano y tú hablas en el puesto {puesto} de 4. ")
         + "En un empate gana quien esté más cerca de la mano"
         + (", así que tú ganas todos tus empates." if pos == 0 else
            ", así que tú pierdes todos tus empates." if pos == 1 else ".")]
    if senas:
        f.append('Tu compañero ha hecho seña de ' + _lista(SENAS[s] for s in senas)
                 + ': solo se simulan repartos en los que su mano lo cumple.')
    if fuera:
        f.append('Ya han salido ' + _lista(NOMBRES[c] for c in sorted(fuera, reverse=True))
                 + ' en descartes: esas cartas no se reparten a nadie.')
    dichos = []
    for i in (1, 2, 3):
        for k, lance in enumerate(('pares', 'juego')):
            if decl[i][k]:
                dichos.append(f"{JUGADORES[i]} {'tiene' if decl[i][k] == 1 else 'no tiene'} {lance}")
    if dichos:
        f.append('Se tienen en cuenta las declaraciones: ' + _lista(dichos) + '.')
    return f


def _tu_mano(k, mano):
    if k == 0:
        r = mano.count(12)
        return (f"En Grande gana la carta más alta. Tus cartas de mayor a menor: {_cartas(mano, True)}. "
                + (f"Llevas {r} rey{'es' if r > 1 else ''}, que es lo que más pesa." if r else
                   "No llevas ningún rey, así que cualquier rival con rey te gana."))
    if k == 1:
        a = mano.count(1)
        return (f"En Chica gana la carta más baja. Tus cartas de menor a mayor: {_cartas(mano, False)}. "
                + (f"Llevas {a} as{'es' if a > 1 else ''}, que es lo que más pesa." if a else
                   "No llevas ningún as, así que cualquier rival con as te gana."))
    if k == 2:
        tipo, valores = tipo_pares(mano)
        if tipo is None:
            return "No llevas pares: en este lance solo puede ganar tu compañero."
        tantos = {'pareja': 1, 'medias': 2, 'duples': 3}[tipo]
        return (f"Llevas {tipo} de {_lista(PLURAL[v] for v in valores)}"
                f" ({tantos} piedra{'s' if tantos > 1 else ''} de tantos si gana tu pareja).")
    total = sum(puntos(c) for c in mano)
    if total >= 31:
        return (f"Sumas {total}: tienes juego, el {ORDEN_JUEGO.index(total) + 1}.º de 8 en el orden "
                f"31 > 32 > 40 > 37 > 36 > 35 > 34 > 33 ({3 if total == 31 else 2} piedras de tantos).")
    return f"Sumas {total}: no tienes juego. Si nadie en la mesa tiene juego se juega al punto (gana la suma más alta)."


def _piedras(k, estado, cantidad, deje, lado, nombre):
    if estado == 'rechazado':
        quien = 'Tu pareja' if lado == 0 else 'La pareja rival'
        return f"Lance ya cerrado con un «no quiero»: {quien.lower()} cobra {deje} piedra{'s' if deje > 1 else ''} de deje."
    if estado.startswith('ordago'):
        return "Hay órdago" + (" pendiente, que se calcula como aceptado" if 'pendiente' in estado else " aceptado") + ": quien gane este lance gana la partida."
    tantos = {0: '', 1: '',
              2: ' más los tantos de pares de los dos jugadores de la pareja ganadora (pareja 1, medias 2, duples 3)',
              3: (' más los tantos (31 vale 3, otro juego 2)' if nombre == 'Juego' else
                  ' más 1 piedra del punto' if nombre == 'Punto' else
                  ' más los tantos (31 vale 3, otro juego 2, o 1 si se va al punto)')}[k]
    if estado in ('aceptado', 'pendiente'):
        extra = ' (el envite pendiente se calcula como si se aceptara)' if estado == 'pendiente' else ''
        return f"Hay un envite de {cantidad} piedras{extra}: el ganador cobra esas {cantidad}{tantos}."
    if k < 2:
        return "Sin envite, el lance se juega al paso y el ganador cobra 1 piedra."
    return "Sin envite, el ganador cobra solo" + (tantos.replace(' más', '', 1) if tantos else ' los tantos') + '.'


def lance(k, mano, info, n, gana_yo, gana_comp, estado, cantidad, deje, lado):
    """Frases que explican la probabilidad y las piedras de un lance."""
    f = [_tu_mano(k, mano)]
    prob = info['prob']
    if estado == 'rechazado':
        f.append(_piedras(k, estado, cantidad, deje, lado, info['nombre']))
        return f
    frase = f"Tu pareja gana este lance en el {_n(prob)} % de los {n:,} repartos simulados".replace(f"{n:,}", f"{n:,}".replace(',', '.'))
    if prob > 0 and gana_yo + gana_comp > 0:
        frase += f": con tu mano en el {_n(gana_yo)} % y con la de tu compañero en el {_n(gana_comp)} %"
    f.append(frase + '.')
    if k == 2 and info['sin']:
        f.append(f"En el {_n(info['sin'])} % de los repartos nadie tiene pares y el lance no se juega.")
    if k == 3 and info['nombre'] == 'Juego / Punto':
        f.append("Si alguien tiene juego se juega al juego; si nadie lo tiene, al punto.")
    f.append(_piedras(k, estado, cantidad, deje, lado, info['nombre']))
    if info['ve'] is not None:
        ve = info['ve']
        f.append(f"Valor esperado (VE) {'+' if ve > 0 else ''}{_n(ve)} piedras: lo que gana tu pareja menos lo que gana la rival, "
                 "de media por reparto.")
    nota = 'a favor' if prob >= 60 else 'en contra' if prob <= 40 else 'equilibrado'
    f.append(f"Resumen: lance {nota} para tu pareja"
             + (" (por encima del 60 %)." if nota == 'a favor' else " (por debajo del 40 %)." if nota == 'en contra' else " (entre el 40 y el 60 %)."))
    if info.get('consejo'):
        f.append(f"Si quieres, de media te llevas {_n(info['ve'])} piedras; si no quieres, {_n(info['no'])} "
                 f"(pierdes el deje y los tantos del rival). Por eso el consejo es «{info['consejo']}».")
    return f
