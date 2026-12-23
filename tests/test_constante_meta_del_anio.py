# -*- coding: utf-8 -*-
"""0.30.0: la meta del período de un CONSTANTE es la meta de su propio año.

Regla del formato oficial 3.9 desde el 23-dic-2026. Antes se interpolaba desde
la meta del año anterior."""
import pytest

from extractor_pa.seguimiento.metricas import calc_meta_periodo, metricas_corte


def _segs(*filas, meta_final=100000):
    return [dict(anio=a, trimestre=q, meta_anual=m, meta_final=meta_final,
                 acumulado=v, valor_avance=v) for a, q, m, v in filas]


def _m(tipo, periodicidad, segs, anio, q, lb=0.0, **kw):
    al_corte = [s for s in segs if (s["anio"], s["trimestre"]) <= (anio, q)]
    return metricas_corte(tipo, periodicidad, lb, al_corte, segs, anio, q, **kw)


@pytest.mark.parametrize("mes", [0, 3, 6, 9, 12])
def test_constante_no_interpola_desde_el_anio_anterior(mes):
    assert calc_meta_periodo("Constante", 100000, 140000, mes) == 100000


def test_constante_con_meta_cero_conserva_la_formula_anterior():
    assert calc_meta_periodo("CONSTANTE", 0, 140000, 6) == pytest.approx(70000)
    assert calc_meta_periodo("CONSTANTE", None, 140000, 6) is None


@pytest.mark.parametrize("tipo, esperado", [
    ("CRECIENTE", 120000), ("DECRECIENTE", 120000), ("SUMA", 50000)])
def test_los_demas_tipos_no_cambian(tipo, esperado):
    assert calc_meta_periodo(tipo, 100000, 140000, 6) == pytest.approx(esperado)


def test_caso_san_140000_a_100000():
    segs = _segs((2025, 4, 140000, 140000), (2026, 2, 100000, 100000))
    m25 = _m("Constante", "Trimestral", segs, 2025, 4)
    assert m25["ma"] == 140000 and m25["phv"] == pytest.approx(1.0)
    m = _m("Constante", "Trimestral", segs, 2026, 2)
    assert m["mp"] == m["ma"] == 100000
    assert m["phv"] == m["pav"] == m["tid"] == m["paf"] == pytest.approx(1.0)


def test_anual_a_junio_se_mide_contra_la_meta_del_anio():
    segs = _segs((2025, 4, 80, 80), meta_final=100)
    m = _m("Constante", "Anual", segs, 2026, 2, metas_plan={"2025": 80, "2026": 100})
    assert m["ma"] == 100 and m["av_acum"] == 80
    assert m["phv"] == pytest.approx(0.8)
    assert m["pav"] is None


def test_anio_sin_meta_sostiene_el_ultimo_nivel():
    segs = _segs((2025, 4, 140000, 140000))
    m = _m("Constante", "Trimestral", segs, 2026, 2,
           metas_plan={"2025": 140000, "2026": None, "2027": 100000})
    assert m["ma"] == 140000


def test_antes_de_la_primera_meta_no_exige_nada():
    segs = _segs((2027, 4, 100, None), meta_final=100)
    m = _m("Constante", "Trimestral", segs, 2026, 2)
    assert m["ma"] == 0 and m["tid"] == 0
