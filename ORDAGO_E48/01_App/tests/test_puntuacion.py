import pytest

from ordago.puntuacion import puntuar_mano


def test_rango_0_100():
    p = puntuar_mano([12, 12, 11, 1])
    assert all(0 <= v <= 100 for v in p.values())
    assert set(p) == {"grande", "chica", "pares", "juego", "total"}


def test_cuatro_reyes_es_lo_mejor_a_grande_y_pares():
    p = puntuar_mano([12, 12, 12, 12])
    assert p["grande"] == 100 and p["pares"] == 100 and p["chica"] == 0


def test_cuatro_ases_es_lo_mejor_a_chica():
    assert puntuar_mano([1, 1, 1, 1])["chica"] == 100


def test_a_4_reyes_el_tres_no_cuenta_como_rey():
    # Con 3 = rey esta mano sería fuerte a grande; a 4 reyes es muy floja.
    assert puntuar_mano([3, 3, 5, 6])["grande"] < 20


def test_sin_pares_vale_0():
    assert puntuar_mano([12, 11, 10, 1])["pares"] == 0


def test_juego_31_gana_a_casi_todo():
    assert puntuar_mano([12, 11, 10, 1])["juego"] >= 95



def test_explicaciones():
    from ordago.explicacion import explicar
    e = explicar([3, 3, 5, 6])
    assert set(e) == {"resumen", "grande", "chica", "pares", "juego"}
    assert "el tres no cuenta como rey" in e["grande"]
    assert "Punto" in e["juego"]
    assert "31, el mejor juego" in explicar([12, 11, 10, 1])["juego"]
