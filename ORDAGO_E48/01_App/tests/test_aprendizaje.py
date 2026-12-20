import random

from ordago import aprendizaje


def test_mano_aleatoria_valida():
    rng = random.Random(0)
    for _ in range(50):
        mano = aprendizaje.mano_aleatoria(rng)
        assert len(mano) == 4 and all(mano.count(c) <= 4 for c in mano)


def test_corregir_y_metricas(tmp_path):
    ruta = tmp_path / "hist.csv"
    mano = [12, 12, 11, 1]   # grande fuerte, chica media, pares media, juego fuerte
    bien = {"grande": "fuerte", "chica": "media", "pares": "media", "juego": "fuerte"}
    mal = {"grande": "floja", "chica": "media", "pares": "sin pares", "juego": "fuerte"}
    aprendizaje.guardar(ruta, "ana", mano, aprendizaje.corregir(mano, mal))
    aprendizaje.guardar(ruta, "ana", mano, aprendizaje.corregir(mano, bien))
    aprendizaje.guardar(ruta, "otro", mano, aprendizaje.corregir(mano, bien))
    m = aprendizaje.metricas(aprendizaje.cargar(ruta, "ana"))
    assert m["manos"] == 2
    assert m["pct_global"] == 75
    assert m["pct_inicio"] == 50 and m["pct_final"] == 100
    assert m["peor_lance"] in ("grande", "pares")


def test_sin_historial(tmp_path):
    assert aprendizaje.metricas(aprendizaje.cargar(tmp_path / "no.csv")) is None
