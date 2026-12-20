from motor import simular


def test_cada_lance_trae_explicacion():
    r = simular(dict(mano=[12, 12, 7, 5], senas=['rr']), 1500)
    assert any('dos reyes' in t for t in r['contexto'])
    for l in r['lances']:
        assert l['explicacion'] and all(isinstance(t, str) for t in l['explicacion'])
    assert 'pareja de reyes' in r['lances'][2]['explicacion'][0]


def test_explica_consejo_y_reparto():
    bets = [{}, {}, {}, {'estado': 'pendiente', 'cantidad': 2, 'lado': 1, 'deje': 1}]
    r = simular(dict(mano=[10, 11, 12, 1], pos=2, decl=[[0, 0], [1, 1], [0, 0], [0, 0]], bets=bets), 1500)
    assert any('consejo' in t for t in r['lances'][3]['explicacion'])
    assert 'con la de tu compañero' in r['lances'][1]['explicacion'][1]
