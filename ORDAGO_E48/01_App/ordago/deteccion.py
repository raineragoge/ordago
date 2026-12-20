"""Detección de las cartas con YOLO (lo usan la web y la demo)."""
from ordago.mus import NOMBRES, VALORES_VALIDOS

# Nombres de clase que puede traer el modelo -> valor de la carta
NOMBRE_A_VALOR = {str(v): v for v in VALORES_VALIDOS}
NOMBRE_A_VALOR.update({n: v for v, n in NOMBRES.items()})


def detectar(modelo, imagen, conf=0.5, max_cartas=4):
    """Detecta las cartas de una imagen.

    Devuelve (valores de las `max_cartas` cartas con más confianza,
              lista de detecciones [{valor, confianza, caja}], resultado de YOLO).
    agnostic_nms=True evita que una carta solapada salga dos veces con valores distintos.
    """
    res = modelo.predict(imagen, conf=conf, agnostic_nms=True, verbose=False)[0]
    dets = []
    for caja in res.boxes:
        nombre = str(res.names[int(caja.cls)]).strip().lower()
        if nombre in NOMBRE_A_VALOR:
            dets.append({"valor": NOMBRE_A_VALOR[nombre], "confianza": round(float(caja.conf), 3),
                         "caja": [round(x) for x in caja.xyxy[0].tolist()]})
    dets.sort(key=lambda d: d["confianza"], reverse=True)
    return [d["valor"] for d in dets[:max_cartas]], dets, res
