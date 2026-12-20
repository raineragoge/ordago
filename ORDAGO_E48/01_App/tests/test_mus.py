import pytest

from ordago.mus import puntos, tipo_pares, valorar_mano


def test_puntos_figuras_valen_10():
    assert [puntos(c) for c in (10, 11, 12, 7, 1)] == [10, 10, 10, 7, 1]


def test_a_4_reyes_el_tres_no_es_rey():
    v = valorar_mano([3, 3, 5, 6])
    assert v["grande"]["nota"] == "floja"
    assert v["pares"]["detalle"] == "pareja de tres"


@pytest.mark.parametrize("mano,tipo", [
    ([12, 12, 5, 1], "pareja"),
    ([7, 7, 7, 1], "medias"),
    ([12, 12, 1, 1], "duples"),
    ([4, 4, 4, 4], "duples"),
    ([12, 11, 10, 1], None),
])
def test_tipo_pares(mano, tipo):
    assert tipo_pares(mano)[0] == tipo


def test_juego_31_es_fuerte():
    v = valorar_mano([12, 11, 10, 1])
    assert v["juego"] == {"lance": "juego", "nota": "fuerte", "puntos": 31,
                          "detalle": "juego de 31 (1º de 8 en el orden del juego)"}


def test_sin_juego_va_al_punto():
    v = valorar_mano([1, 1, 2, 3])
    assert v["juego"]["lance"] == "punto" and v["juego"]["puntos"] == 7
    assert v["chica"]["nota"] == "fuerte"


def test_mano_invalida():
    with pytest.raises(ValueError):
        valorar_mano([12, 12, 8, 1])
    with pytest.raises(ValueError):
        valorar_mano([12, 12, 1])
