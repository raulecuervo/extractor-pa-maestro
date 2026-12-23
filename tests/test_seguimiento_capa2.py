# -*- coding: utf-8 -*-
"""
Capa 2 de la convergencia (MS-32a): fórmulas de `metricas.py` contra los casos
documentados (FORMULAS.md de Alertas / CONTEXTO §10 de SISPP) y semántica de
PRODUCCIÓN de `validacion_seg` v2 (las divergencias corregidas del port v1).
"""
import pytest

from extractor_pa.utilidades import limpiar, limpiar_texto
from extractor_pa.seguimiento import (
    IndicadorSeguimiento,
    MetadatosSeguimiento,
    ResultadoSeguimiento,
    anio_de_serial_excel,
    avance_sin_reportes,
    calc_brecha,
    calc_lb_ficticia_decreciente,
    calc_meta_acum,
    calc_meta_periodo,
    calc_mes,
    calc_paf,
    calc_pct_hasta_vig,
    calc_pct_vigencia,
    calc_sum_metas_prev,
    calc_tid,
    calc_trayectoria_ideal,
    crear_hallazgo,
    hay_meta,
    indicador_desde_dict,
    lb_de_indicador,
    metricas_corte,
    periodo_de_fecha,
    reportes_vigencia,
    sin_iniciar_al_corte,
    trimestre_efectivo,
    trimestre_exigible,
    trimestres_reportados,
    validar_archivo,
    validar_consistencia,
)
from extractor_pa.seguimiento.metricas import parse_lb, safe_float


# ─────────────────────────── helpers de fixtures ───────────────────────────

def _res(*inds, archivo="nuevo.xlsb", politica="PP Demo"):
    return ResultadoSeguimiento(
        MetadatosSeguimiento(archivo_fuente=archivo, nombre_politica=politica),
        indicadores=list(inds))


def _ind(**kw):
    base = dict(codigo="1.1.1", nombre="Indicador demo", sector="Sector X",
                entidad="Entidad Y", estado="Vigente", corte="Q2",
                anio_reporte=2026, tipo_anualizacion="Suma",
                periodicidad="Trimestral")
    base.update(kw)
    return IndicadorSeguimiento(**base)


def _tipos(alertas):
    return [a.tipo for a in alertas]


# ─────────────────────────── conversión numérica ───────────────────────────

def test_safe_float_estricto_como_produccion():
    assert safe_float(1.5) == 1.5
    assert safe_float("2.5") == 2.5
    assert safe_float("1,5") is None      # producción NO tolera coma decimal
    assert safe_float("50%") is None      # ni sufijo %
    assert safe_float(None) is None


def test_parse_lb_y_serial_excel():
    assert parse_lb("12,5") == 12.5
    assert parse_lb("") == 0.0
    assert parse_lb("N/A") == 0.0
    assert anio_de_serial_excel(45658) == 2025      # 2025-01-01
    assert anio_de_serial_excel("no-fecha") is None
    assert anio_de_serial_excel(0) is None


# ─────────────────────────── fórmulas §10.1–§10.4 ───────────────────────────

def test_ejemplo_verificado_contexto_10_6():
    """SUMA, meta 2026=50.000, metas previas Σ=150.000, corte junio (Q2)."""
    mes = calc_mes(2, "Trimestral")
    assert mes == 6
    mp = calc_meta_periodo("SUMA", 50000, None, mes)
    assert mp == 25000
    ma = calc_meta_acum("SUMA", mp, 150000)
    assert ma == 175000
    phv = calc_pct_hasta_vig("SUMA", 25000, ma, 0)
    assert phv == pytest.approx(25000 / 175000)      # ≈ 0.1428 (FRACCIÓN 0–1)
    assert round(phv * 100, 1) == 14.3               # §10.6: 14,3 % en el borde


def test_meta_periodo_interpolada_no_suma():
    # (MV − MV_año_anterior) × mes/12 + MV_año_anterior
    assert calc_meta_periodo("CRECIENTE", 100, 40, 6) == pytest.approx(70)
    # sin meta del año anterior: MV × mes/12
    assert calc_meta_periodo("CONSTANTE", 100, None, 6) == pytest.approx(100)  # 0.30.0: la meta del año
    assert calc_meta_periodo("SUMA", 100, 40, 6) == pytest.approx(50)


def test_calc_mes_lo_define_el_corte():
    """El mes sale del trimestre del reporte, no de la periodicidad.

    Un archivo S1 se guarda en los trimestres [1, 2]; antes un indicador
    semestral o anual devolvía 12 en el trimestre 2 y se evaluaba como si el
    corte fuera diciembre.
    """
    assert calc_mes(1) == 3
    assert calc_mes(2) == 6
    assert calc_mes(3) == 9
    assert calc_mes(4) == 12
    assert calc_mes(5) == 12          # se topa en diciembre
    assert calc_mes(0) == 3           # trimestre inválido bajo → Q1
    assert calc_mes(None) == 12       # sin trimestre, corte de cierre


def test_trimestre_exigible_segun_periodicidad():
    """Hasta qué trimestre del año la periodicidad obliga a haber reportado."""
    for per in ("Mensual", "Bimestral", "Trimestral", None, "Desconocida"):
        assert [trimestre_exigible(t, per) for t in (1, 2, 3, 4)] == [1, 2, 3, 4]
    assert [trimestre_exigible(t, "Semestral") for t in (1, 2, 3, 4)] == [0, 2, 2, 4]
    for per in ("Anual", "anual", "Bienal", "Trienal", "Cuatrienal", "Quinquenal"):
        assert [trimestre_exigible(t, per) for t in (1, 2, 3, 4)] == [0, 0, 0, 4]


def test_calc_mes_regla_del_formato_oficial():
    """La meta del año se prorratea hasta el trimestre más reciente entre el
    último reportado y el último que exige la periodicidad."""
    # Anual a junio sin reporte: todavía no le toca → meta acumulada al año anterior
    assert calc_mes(2, "Anual", set()) == 0
    # Anual que se adelantó y reportó en Q2 → cuenta ese reporte
    assert calc_mes(2, "Anual", {2}) == 6
    # Trimestral que reportó Q1 y no Q2: le tocaba Q2 → se exige el prorrateo a Q2
    assert calc_mes(2, "Trimestral", {1}) == 6
    # Trimestral que solo reportó Q2, visto al corte Q1 → prorrateo a Q1
    assert calc_mes(1, "Trimestral", {2}) == 3
    # Semestral sin reporte en S1 → le tocaba Q2
    assert calc_mes(2, "Semestral", set()) == 6
    assert calc_mes(1, "Semestral", set()) == 0
    # Al cierre del año todos deben haber reportado
    assert calc_mes(4, "Anual", set()) == 12
    # Sin periodicidad se conserva el mes del corte (v0.12)
    assert calc_mes(2) == 6
    assert trimestre_efectivo(2, "Anual", {"2", None, "x"}) == 2


def test_periodo_de_fecha_serial_iso_y_datetime():
    from datetime import date
    assert periodo_de_fecha(46023) == (2026, 1)            # 2026-01-01
    assert periodo_de_fecha("46023.0") == (2026, 1)
    assert periodo_de_fecha("2026-04-15") == (2026, 2)
    assert periodo_de_fecha(date(2025, 12, 31)) == (2025, 4)
    assert periodo_de_fecha("2021") == (2021, 1)
    assert periodo_de_fecha("") is None
    assert periodo_de_fecha("sin fecha") is None


def test_periodo_de_fecha_texto_dia_mes_anio():
    """Una fecha guardada como texto día/mes/año también se lee (Educación
    3.1.5 quedaba sin fecha de inicio); «AAAA/MM/DD» ya no pierde el mes."""
    assert periodo_de_fecha("01/01/2024") == (2024, 1)
    assert periodo_de_fecha("15/05/2024") == (2024, 2)
    assert periodo_de_fecha("1/10/2025") == (2025, 4)
    assert periodo_de_fecha("01-07-2026") == (2026, 3)
    assert periodo_de_fecha("2024/05/01") == (2024, 2)
    assert periodo_de_fecha("2024-05-01 00:00:00") == (2024, 2)


def test_sin_iniciar_hasta_su_primer_reporte_exigible():
    # Anual que inicia en enero de 2026: a junio aún no reporta → fuera del cálculo
    assert sin_iniciar_al_corte("2026-01-01", "Anual", 2026, 2)
    assert not sin_iniciar_al_corte("2026-01-01", "Anual", 2026, 4)
    # Si ya reportó, entra aunque se haya adelantado
    assert not sin_iniciar_al_corte("2026-01-01", "Anual", 2026, 2, reportado=True)
    # Trimestral que inicia en enero: en Q1 ya le toca
    assert not sin_iniciar_al_corte("2026-01-01", "Trimestral", 2026, 1)
    # Semestral que inicia en abril: le toca en Q2
    assert not sin_iniciar_al_corte("2026-04-01", "Semestral", 2026, 2)
    assert sin_iniciar_al_corte("2026-07-01", "Semestral", 2026, 2)     # arranca después
    # Arrancó en un año anterior: ya pasó su primer punto de medición
    assert not sin_iniciar_al_corte(45658, "Anual", 2026, 2)            # 2025-01-01
    assert not sin_iniciar_al_corte(None, "Anual", 2026, 2)             # sin fecha: entra


def test_trimestres_reportados_ignora_sinteticas_y_vacios():
    segs = [
        dict(anio=2026, trimestre=1, valor_avance=0.0),                 # un 0 es reporte
        dict(anio=2026, trimestre=2, valor_avance=None),
        dict(anio=2025, trimestre=4, valor_avance=10),
        dict(anio=2026, trimestre=3, valor_avance=5, sintetico=1),
        dict(anio=2026, trimestre=4, valor_avance=5),
    ]
    assert trimestres_reportados(segs, 2026, 3) == {1}


def test_phv_con_linea_base():
    # CRECIENTE: LB=50, MA=100, AV=87.5 → (87.5−50)/(100−50) = 0.75
    assert calc_pct_hasta_vig("CRECIENTE", 87.5, 100, 50) == pytest.approx(0.75)
    # DECRECIENTE que baja hacia la meta produce PHV creciente
    assert calc_pct_hasta_vig("DECRECIENTE", 70, 40, 100) == pytest.approx(0.5)
    # denominador 0 → None
    assert calc_pct_hasta_vig("CRECIENTE", 10, 50, 50) is None
    assert calc_pct_hasta_vig("SUMA", 10, 0, 0) is None


def test_sum_metas_prev_con_anio_min():
    metas = {"2019": 10, "2020": 20, "2025": 99}
    assert calc_sum_metas_prev(metas, 2021) == 30
    assert calc_sum_metas_prev(metas, 2021, anio_min=2020) == 20
    assert calc_sum_metas_prev({}, 2021) == 0.0


# ─────────────────────────── fórmulas §10.5 ───────────────────────────

def test_paf_tid_brecha():
    # CRECIENTE: LB=0, meta_final=200
    paf = calc_paf("CRECIENTE", 80, 200, 0)
    tid = calc_tid("CRECIENTE", 100, 200, 0)
    assert paf == pytest.approx(0.4)
    assert tid == pytest.approx(0.5)
    assert calc_brecha(paf, tid) == pytest.approx(-0.1)   # rezago
    # DECRECIENTE: LB=100, meta_final=40, AV=70 → (70−100)/(40−100)=0.5
    assert calc_paf("DECRECIENTE", 70, 40, 100) == pytest.approx(0.5)
    # meta_final None/0 → None
    assert calc_paf("SUMA", 10, None, 0) is None
    assert calc_tid("SUMA", 10, 0, 0) is None
    assert calc_brecha(None, 0.5) is None


def test_trayectoria_ideal():
    assert calc_trayectoria_ideal("CRECIENTE", 70, None, 200, 0) == pytest.approx(0.35)
    # CONSTANTE/SUMA usa MA (o MP si MA es None)
    assert calc_trayectoria_ideal("SUMA", 25, 175, 500, 0) == pytest.approx(0.35)
    assert calc_trayectoria_ideal("SUMA", 25, None, 500, 0) == pytest.approx(0.05)


# ─────────────────────────── LB ficticia (RN-CUA-009) ───────────────────────────

def test_lb_ficticia_decreciente():
    metas = {"2020": 100, "2021": 80, "2022": 60}
    # (MetaInicial − MetaFinal)/(AñoFinal − AñoInicial + 1) + MetaInicial
    assert calc_lb_ficticia_decreciente(metas, 40) == pytest.approx((100 - 40) / 3 + 100)
    # sin meta_final explícita usa la última meta anual (60)
    assert calc_lb_ficticia_decreciente(metas) == pytest.approx((100 - 60) / 3 + 100)
    # anio_fin explícito manda sobre el último año con meta
    assert calc_lb_ficticia_decreciente(metas, 40, anio_fin=2025) == pytest.approx((100 - 40) / 6 + 100)
    assert calc_lb_ficticia_decreciente({}, 40) is None
    assert calc_lb_ficticia_decreciente({"final": 40}, None) is None


def test_lb_de_indicador():
    # LB explícita gana siempre (con coma decimal)
    assert lb_de_indicador("12,5", "DECRECIENTE") == 12.5
    # DECRECIENTE sin LB → ficticia
    metas = {"2020": 100, "2021": 80, "2022": 60}
    assert lb_de_indicador(None, "Decreciente", metas, 40) == pytest.approx(120.0)
    # otros tipos sin LB → 0.0
    assert lb_de_indicador("", "CRECIENTE", metas, 40) == 0.0
    # DECRECIENTE sin LB y sin metas → 0.0
    assert lb_de_indicador(None, "DECRECIENTE", {}, None) == 0.0


# ─────────────────────────── núcleo al corte ───────────────────────────

def test_metricas_corte_suma():
    """Réplica del flujo de _calc_metricas_indicador para SUMA con acumulado."""
    segs = [
        dict(anio=2025, trimestre=4, meta_anual=150000, meta_final=500000,
             acumulado=150000, valor_avance=40000),
        dict(anio=2026, trimestre=1, meta_anual=50000, meta_final=500000,
             acumulado=160000, valor_avance=10000),
        dict(anio=2026, trimestre=2, meta_anual=50000, meta_final=500000,
             acumulado=175000, valor_avance=15000),
    ]
    m = metricas_corte("SUMA", "Trimestral", 0.0, segs, segs, 2026, 2)
    assert m["meta_anual"] == 50000
    assert m["mp"] == pytest.approx(25000)
    assert m["ma"] == pytest.approx(175000)          # 150000 + 25000
    assert m["av_acum"] == 175000                    # acumulado explícito al corte
    assert m["phv"] == pytest.approx(1.0)
    assert m["paf"] == pytest.approx(175000 / 500000)
    assert m["tid"] == pytest.approx(175000 / 500000)
    assert m["brecha"] == pytest.approx(0.0)
    assert m["periodo_str"] == "2026 Q2"


def test_metricas_corte_suma_sin_acumulado_reconstruye():
    segs = [
        dict(anio=2025, trimestre=4, meta_anual=100, meta_final=400,
             acumulado=100, valor_avance=30),
        dict(anio=2026, trimestre=1, meta_anual=100, meta_final=400,
             acumulado=None, valor_avance=10),
        dict(anio=2026, trimestre=2, meta_anual=100, meta_final=400,
             acumulado=None, valor_avance=20),
    ]
    m = metricas_corte("SUMA", "Trimestral", 0.0, segs, segs, 2026, 2)
    # 2026 no trae acumulado: el del cierre de 2025 (100) + lo reportado en 2026
    assert m["av_acum"] == pytest.approx(130)
    segs_sin_acum = [dict(s, acumulado=None) for s in segs]
    m2 = metricas_corte("SUMA", "Trimestral", 0.0, segs_sin_acum, segs_sin_acum, 2026, 2)
    # sin ningún acumulado: la suma de todos los reportes hasta el corte
    assert m2["av_acum"] == pytest.approx(60)


def test_suma_corte_intermedio_no_toma_el_acumulado_del_anio_completo():
    """DDHH 1.2.1 (Suma anual): el archivo trae «Acumulado 2022» = 6.804 en
    todas las filas de 2022, pero el reporte de 2022 (3.100) es de Q4. A 2022
    Q1 el avance es lo del cierre de 2021."""
    segs = [dict(anio=2021, trimestre=4, meta_anual=2000, meta_final=32000,
                 acumulado=3704, valor_avance=2000)]
    segs += [dict(anio=2022, trimestre=q, meta_anual=2000, meta_final=32000,
                  acumulado=6804, valor_avance=3100 if q == 4 else None) for q in (1, 2, 3, 4)]
    al_q1 = [s for s in segs if (s["anio"], s["trimestre"]) <= (2022, 1)]
    assert metricas_corte("Suma", "Anual", 0.0, al_q1, segs, 2022, 1)["av_acum"] == 3704
    # Al cierre del año el acumulado del archivo vale tal cual
    assert metricas_corte("Suma", "Anual", 0.0, segs, segs, 2022, 4)["av_acum"] == 6804


def test_suma_ignora_el_acumulado_de_una_fila_sintetica():
    """AFRO 1.3.10 (Suma trimestral, 2025): reporta Q1 a Q3 (acumulado 0,191) y
    el Q4 es sintético. El acumulado sintético (0,111, solo lo del año) no cuenta."""
    segs = [dict(anio=2024, trimestre=4, meta_anual=0.1, meta_final=1,
                 acumulado=0.08, valor_avance=0.02)]
    segs += [dict(anio=2025, trimestre=q, meta_anual=0.1, meta_final=1,
                  acumulado=0.191, valor_avance=0.037) for q in (1, 2, 3)]
    segs.append(dict(anio=2025, trimestre=4, meta_anual=0.1, meta_final=1,
                     acumulado=0.111, valor_avance=0.0, sintetico=1))
    m = metricas_corte("Suma", "Trimestral", 0.0, segs, segs, 2025, 4)
    assert m["av_acum"] == pytest.approx(0.191)


def test_metricas_corte_creciente_con_lb():
    """Sin meta previa, un CRECIENTE interpola desde su línea base, no desde 0.

    Antes ``meta_prev`` quedaba en None → 0 y MP salía 100×6/12 = 50, que es la
    propia línea base: la trayectoria pedía avance nulo y el indicador aparecía
    sobre-ejecutado. Ahora el piso es LB = 50, así que a mitad de año se espera
    la mitad del camino entre 50 y 100.
    """
    segs = [
        dict(anio=2026, trimestre=2, meta_anual=100, meta_final=200,
             acumulado=None, valor_avance=87.5),
    ]
    m = metricas_corte("Creciente", "Trimestral", 50.0, segs, segs, 2026, 2)
    # MP = (100−50)×6/12 + 50 = 75 → MA = 75
    assert m["ma"] == pytest.approx(75)
    assert m["phv"] == pytest.approx((87.5 - 50) / (75 - 50))
    assert m["paf"] == pytest.approx((87.5 - 50) / (200 - 50))
    assert m["tid"] == pytest.approx((75 - 50) / (200 - 50))


def _segs_anual_suma():
    """PP DDHH 1.2.1: Suma anual, 2.000 por año 2019-2026, meta final 32.000.
    Acumulado 18.107 a 2025; en el archivo S1-2026 no reporta todavía."""
    segs = [dict(anio=y, trimestre=4, meta_anual=2000, meta_final=32000,
                 acumulado=None, valor_avance=None) for y in range(2019, 2026)]
    segs[-1].update(acumulado=18107, valor_avance=2479)
    segs += [dict(anio=2026, trimestre=q, meta_anual=2000, meta_final=32000,
                  acumulado=18107, valor_avance=None) for q in (1, 2)]
    return segs


def test_metricas_corte_anual_sin_reporte_a_junio():
    """Como el formato oficial: la trayectoria se queda en lo acumulado a 2025
    (14.000/32.000 = 43,75 %) y no suma medio 2026 que aún no se debe."""
    segs = _segs_anual_suma()
    m = metricas_corte("Suma", "Anual", 0.0, segs, segs, 2026, 2)
    assert m["trimestre_efectivo"] == 0
    assert m["ma"] == pytest.approx(14000)
    assert m["tid"] == pytest.approx(0.4375)
    assert m["paf"] == pytest.approx(18107 / 32000)


def test_metricas_corte_anual_que_reporta_en_junio():
    segs = _segs_anual_suma()
    segs[-1]["valor_avance"] = 900                       # reporta en Q2
    m = metricas_corte("Suma", "Anual", 0.0, segs, segs, 2026, 2)
    assert m["trimestre_efectivo"] == 2
    assert m["ma"] == pytest.approx(15000)               # 14.000 + 2.000 × 6/12


def test_metricas_corte_creciente_anual_sin_reporte_usa_meta_anterior():
    segs = [dict(anio=2025, trimestre=4, meta_anual=0.4, meta_final=1.0,
                 acumulado=None, valor_avance=0.45),
            dict(anio=2026, trimestre=2, meta_anual=0.5, meta_final=1.0,
                 acumulado=None, valor_avance=None)]
    m = metricas_corte("Creciente", "Anual", 0.0, segs, segs, 2026, 2)
    assert m["mp"] == pytest.approx(0.4)                 # nivel de 2025, sin prorrateo
    assert m["tid"] == pytest.approx(0.4)


def test_metricas_corte_sin_iniciar_solo_con_fecha_inicio():
    segs = [dict(anio=2026, trimestre=2, meta_anual=2, meta_final=18,
                 acumulado=None, valor_avance=None)]
    assert metricas_corte("Suma", "Anual", 0.0, segs, segs, 2026, 2,
                          fecha_inicio="2026-01-01")["sin_iniciar"]
    assert not metricas_corte("Suma", "Anual", 0.0, segs, segs, 2026, 2)["sin_iniciar"]


def _segs_nivel(metas, meta_final, avances):
    """Una fila Q4 por año con meta (None = año sin programar) y su avance."""
    return [dict(anio=y, trimestre=4, meta_anual=mv, meta_final=meta_final,
                 acumulado=None, valor_avance=avances.get(y))
            for y, mv in sorted(metas.items())]


def test_hay_meta():
    assert hay_meta(5, "Creciente")
    assert not hay_meta(None, "Creciente")
    assert not hay_meta(0, "Creciente", 5)          # 0 de relleno
    assert not hay_meta(0, "Decreciente", 3)        # bajo la meta final: relleno
    assert hay_meta(0, "Decreciente", 0)            # busca llegar a cero
    assert hay_meta("0", "DECRECIENTE", 0.0)


def test_anio_sin_meta_sostiene_el_ultimo_nivel_programado():
    """Mujer 10.1.9 (DECRECIENTE): el plan no programa 2022 ni 2023. En 2022 se
    exige el nivel de 2021 (0,25), no la meta de 2024 (0,15), que daba una
    trayectoria del 100 % dos años antes de tiempo."""
    segs = _segs_nivel({2020: 0.2586, 2021: 0.25, 2022: None, 2023: None, 2024: 0.15},
                       0.15, {2020: 0.30, 2021: 0.27, 2022: 0.26})
    al_corte = [s for s in segs if s["anio"] <= 2022]
    m = metricas_corte("Decreciente", "Anual", 0.3, al_corte, segs, 2022, 4)
    assert m["meta_anual"] == pytest.approx(0.25)
    assert m["ma"] == pytest.approx(0.25)
    assert m["tid"] == pytest.approx((0.25 - 0.3) / (0.15 - 0.3))


def test_creciente_sin_meta_en_el_anio_no_mira_el_futuro():
    """Cultura Ciudadana 2.2.5: metas 2021=20, 2023=25, 2025=40. En 2024 el nivel
    exigido es 25, el último programado; antes se tomaba el 40 de 2025."""
    segs = _segs_nivel({2021: 20, 2023: 25, 2024: None, 2025: 40}, 90, {2024: 32})
    al_corte = [s for s in segs if s["anio"] <= 2024]
    m = metricas_corte("Creciente", "Anual", 0.0, al_corte, segs, 2024, 4)
    assert m["ma"] == pytest.approx(25)
    assert m["phv"] == pytest.approx(32 / 25)
    assert m["tid"] == pytest.approx(25 / 90)


def test_antes_de_su_primera_meta_no_se_exige_avance():
    """Salud Mental 2.2.2: inicia en 2024 y su primera meta es la de 2025. En
    2024 el plan no le pide nada: MA = LB y trayectoria 0 %; lo que avance es
    adelanto. Antes se le exigía ya la meta de 2025."""
    segs = _segs_nivel({2024: None, 2025: 6}, 20, {2024: 2})
    m = metricas_corte("Creciente", "Semestral", 0.0, segs[:1], segs, 2024, 4)
    assert m["ma"] == pytest.approx(0.0)
    assert m["tid"] == pytest.approx(0.0)
    assert m["paf"] == pytest.approx(2 / 20)
    # CONSTANTE: el punto de partida es 0
    k = metricas_corte("Constante", "Anual", 0.0, segs[:1], segs, 2024, 4)
    assert k["ma"] == pytest.approx(0.0) and k["tid"] == pytest.approx(0.0)
    # La meta futura puede venir solo del plan (sin fila de ese año)
    p = metricas_corte("Creciente", "Anual", 5.0, segs[:1], segs[:1], 2024, 4,
                       metas_plan={"2025": 6, "final": 20})
    assert p["ma"] == pytest.approx(5.0) and p["tid"] == pytest.approx(0.0)


def test_sin_metas_anuales_en_el_plan_no_hay_trayectoria():
    segs = _segs_nivel({2024: None, 2025: None}, 1, {2024: 1})
    m = metricas_corte("Constante", "Anual", 0.0, segs, segs, 2025, 4)
    assert m["ma"] is None and m["tid"] is None and m["phv"] is None


def test_ceros_de_relleno_siguen_sin_contar_como_meta():
    """CTI 3.1.1 (CRECIENTE, LB 3): metas 4 y 5 y luego 0 en los años sin
    programar. El 0 no es meta: el nivel exigido sigue en 5."""
    segs = _segs_nivel({2019: 4, 2020: 5, 2021: 0, 2022: 0, 2023: 0}, 5, {2022: 5})
    al_corte = [s for s in segs if s["anio"] <= 2022]
    m = metricas_corte("Creciente", "Anual", 3.0, al_corte, segs, 2022, 4)
    assert m["ma"] == pytest.approx(5)
    assert m["phv"] == pytest.approx(1.0)
    assert m["tid"] == pytest.approx(1.0)


def test_decreciente_con_meta_final_cero():
    """LB 20 → meta final 0 (metas 2025=10, 2026=0), avance 4 al cierre de 2026.
    Antes: PAF y TID vacíos (pesaba 0 en la política), PHV 160 % y trayectoria 50 %."""
    segs = _segs_nivel({2025: 10, 2026: 0}, 0, {2025: 12, 2026: 4})
    m = metricas_corte("Decreciente", "Anual", 20.0, segs, segs, 2026, 4)
    assert m["meta_anual"] == 0
    assert m["ma"] == pytest.approx(0)
    assert m["phv"] == pytest.approx((4 - 20) / (0 - 20))      # 80 %
    assert m["paf"] == pytest.approx(0.8)
    assert m["tid"] == pytest.approx(1.0)
    assert m["tray"] == pytest.approx(1.0)
    assert m["brecha"] == pytest.approx(-0.2)
    # A mitad de camino (2025): MA 10 → trayectoria 50 %
    m25 = metricas_corte("Decreciente", "Anual", 20.0, segs[:1], segs, 2025, 4)
    assert m25["tid"] == pytest.approx(0.5)


def test_meta_final_cero_con_linea_base():
    assert calc_paf("DECRECIENTE", 4, 0, 20) == pytest.approx(0.8)
    assert calc_tid("DECRECIENTE", 0, 0, 20) == pytest.approx(1.0)
    assert calc_trayectoria_ideal("DECRECIENTE", 10, 10, 0, 20) == pytest.approx(0.5)
    # Sin línea base que la separe, una meta final 0 no se puede leer
    assert calc_paf("DECRECIENTE", 4, 0, 0) is None
    assert calc_paf("CONSTANTE", 4, 0, 0) is None
    assert calc_tid("SUMA", 4, 0, 0) is None


def test_constante_sin_reportes_avance_cero():
    """CONSTANTE con LB 382, meta 0,2 y sin ningún reporte hasta el corte.
    Antes AV tomaba la LB: PHV = 382/0,2 = 1910 (191.000 %) y PAF igual."""
    segs = [dict(anio=2026, trimestre=q, meta_anual=0.2, meta_final=0.2,
                 acumulado=None, valor_avance=None) for q in (1, 2)]
    m = metricas_corte("Constante", "Semestral", 382.0, segs, segs, 2026, 2)
    assert m["ma"] == pytest.approx(0.2)
    assert m["meta_final"] == pytest.approx(0.2)
    assert m["av_acum"] == 0.0
    assert m["phv"] == 0.0
    assert m["paf"] == 0.0
    # Le tocaba reportar en Q2 y no lo hizo: cuenta un reporte de 0 (0.26.0)
    assert m["pav"] == 0.0
    assert m["tid"] == pytest.approx(1.0)    # MA/MF: no depende de la LB


def test_constante_sin_reportes_con_meta_cero_deja_el_pct_vacio():
    segs = [dict(anio=2026, trimestre=2, meta_anual=0.0, meta_final=0.0,
                 acumulado=None, valor_avance=None)]
    m = metricas_corte("Constante", "Semestral", 382.0, segs, segs, 2026, 2)
    assert m["av_acum"] == 0.0
    assert m["phv"] is None and m["paf"] is None


def test_constante_con_reportes_no_cambia():
    """MV 95, último reporte 90: AV es el último reporte, como siempre."""
    segs = [dict(anio=2026, trimestre=1, meta_anual=95, meta_final=95,
                 acumulado=None, valor_avance=80),
            dict(anio=2026, trimestre=2, meta_anual=95, meta_final=95,
                 acumulado=None, valor_avance=90)]
    m = metricas_corte("Constante", "Trimestral", 0.0, segs, segs, 2026, 2)
    assert m["av_acum"] == 90
    assert m["ma"] == pytest.approx(95)
    assert m["phv"] == pytest.approx(90 / 95)
    assert m["paf"] == pytest.approx(90 / 95)
    assert m["pav"] == pytest.approx(90 / 95)
    assert m["tid"] == pytest.approx(1.0)


@pytest.mark.parametrize("metas, avances, anio", [
    ({2026: 0.2}, {}, 2026),                       # sin reportes
    ({2026: 95}, {2026: 90}, 2026),                # con reporte
    ({2025: 90, 2026: 95}, {2025: 88}, 2026),      # reportó solo el año anterior
    ({2025: None, 2026: 95}, {}, 2025),            # antes de su primera meta
    ({2024: 90, 2025: None, 2026: 95}, {}, 2025),  # año sin meta: sostiene 2024
])
def test_constante_nunca_lee_la_linea_base(metas, avances, anio):
    segs = _segs_nivel(metas, 95, avances)
    al_corte = [s for s in segs if s["anio"] <= anio]
    sin_lb = metricas_corte("Constante", "Anual", 0.0, al_corte, segs, anio, 4)
    con_lb = metricas_corte("Constante", "Anual", 382.0, al_corte, segs, anio, 4)
    assert con_lb == sin_lb


@pytest.mark.parametrize("tipo, lb, metas, mf", [
    ("Creciente", 50.0, {2026: 100}, 200),
    ("Decreciente", 20.0, {2026: 10}, 0),
])
def test_creciente_y_decreciente_sin_reportes_siguen_en_la_lb(tipo, lb, metas, mf):
    segs = _segs_nivel(metas, mf, {})
    m = metricas_corte(tipo, "Anual", lb, segs, segs, 2026, 4)
    assert m["av_acum"] == lb
    assert m["phv"] == pytest.approx(0.0)    # (LB − LB)/(MA − LB)
    assert m["paf"] == pytest.approx(0.0)


def test_avance_sin_reportes():
    assert avance_sin_reportes("CONSTANTE", 382.0) == 0.0
    assert avance_sin_reportes(" constante ", 382.0) == 0.0
    assert avance_sin_reportes("Creciente", 382.0) == 382.0
    assert avance_sin_reportes("DECRECIENTE", 20.0) == 20.0


def test_trayectoria_ideal_es_tid():
    for tipo, mp, ma, mf, lb in [("SUMA", 25, 175, 500, 0), ("CONSTANTE", 95, 95, 95, 0),
                                 ("CRECIENTE", 40, 40, 50, 10), ("DECRECIENTE", 10, 10, 0, 20)]:
        assert calc_trayectoria_ideal(tipo, mp, ma, mf, lb) == calc_tid(tipo, ma, mf, lb)


# ─────────────────────────── hallazgos: shape make_finding ───────────────────────────

def test_crear_hallazgo_shape_exacto_make_finding():
    h = crear_hallazgo(
        "ERROR_RETROACTIVO", codigo="1.1.1", politica="PP Demo",
        sector="Sector X", entidad="Entidad Y", nombre="N" * 200,
        campo="Avance 2024 Q4", val_base=0.2, val_nuevo="X" * 300,
        periodo="2024 Q4", detalle="cambió", archivo="nuevo.xlsb")
    f = h.as_finding()
    assert f == {
        "tipo": "ERROR_RETROACTIVO",
        "severidad": "Error",
        "descripcion": "Error – Valor histórico modificado",
        "codigo": "1.1.1",
        "politica": "PP Demo",
        "sector": "Sector X",
        "entidad": "Entidad Y",
        "nombre": "N" * 120,          # truncado [:120] de make_finding
        "campo": "Avance 2024 Q4",
        "val_base": "0.2",            # str() como make_finding
        "val_nuevo": "X" * 200,       # truncado [:200]
        "periodo": "2024 Q4",
        "detalle": "cambió",
        "file_nuevo": "nuevo.xlsb",
    }
    # compatibilidad con la Alerta v1
    assert h.nivel == "ERROR"
    assert h.codigo_ip == "1.1.1"
    assert h.valor == "0.2 | " + "X" * 200


def test_crear_hallazgo_identitarios_crudos_como_make_finding():
    """make_finding NO coerciona codigo/politica/sector/entidad: None se
    conserva (paridad byte a byte con la tabla alertas de producción)."""
    h = crear_hallazgo("INFO_IND_NUEVO", codigo="1.1", politica="PP",
                       sector=None, entidad=None, nombre="X", archivo="a.xlsb")
    f = h.as_finding()
    assert f["sector"] is None and f["entidad"] is None
    assert h.codigo_ip == "1.1"     # la propiedad de compatibilidad sí tolera None


# ─────────────────────────── validaciones: semántica de producción ───────────────────────────

def test_avance_meta_sin_meta_omite_todo_el_chequeo():
    """Divergencia (a) corregida: meta None/0 → early-return, NI pct_vigencia."""
    ind = _ind(metas={}, pct_vigencia={"2026": 1.5},
               avances={"2026_Q1": 10, "2026_Q2": 20})
    alertas = validar_archivo(_res(ind))
    assert "ADVERTENCIA_AVANCE" not in _tipos(alertas)
    assert "ADVERTENCIA_LIMITE_VIG" not in _tipos(alertas)
    # con meta sí se evalúa
    ind2 = _ind(metas={"2026": 10}, pct_vigencia={"2026": 1.5},
                avances={"2026_Q1": 3, "2026_Q2": 4})
    assert "ADVERTENCIA_AVANCE" in _tipos(validar_archivo(_res(ind2)))


def test_retroactividad_salta_base_vacia():
    """Divergencia (b) corregida: base vacía no alerta; base 0 SÍ alerta."""
    base = _res(_ind(anio_reporte=2025, corte="Q4",
                     avances={"2025_Q1": "", "2025_Q2": None, "2025_Q3": 0, "2025_Q4": 5},
                     acumulados={"2025": ""}),
                archivo="base.xlsb")
    nuevo = _res(_ind(anio_reporte=2026, corte="Q1",
                      avances={"2025_Q1": 9, "2025_Q2": 9, "2025_Q3": 7, "2025_Q4": 5},
                      acumulados={"2025": 30}))
    retro = [a for a in validar_consistencia(base, nuevo) if a.tipo == "ERROR_RETROACTIVO"]
    # solo Q3 (0→7): los vacíos ""/None no alertan; Q4 no cambió; acumulado "" tampoco
    assert len(retro) == 1
    assert retro[0].campo == "Avance 2025 Q3"
    assert retro[0].val_base == "0"
    assert retro[0].val_nuevo == "7"


def test_estabilidad_conserva_tildes_y_compara_upper():
    """Divergencia (d): producción conserva tildes → 'Educación' ≠ 'Educacion'."""
    base = _res(_ind(sector="Educación"), archivo="base.xlsb")
    nuevo = _res(_ind(sector="EDUCACION"))
    tipos = _tipos(validar_consistencia(base, nuevo))
    assert "ERROR_ESTABILIDAD" in tipos
    # solo cambia mayúsculas/espacios → NO alerta
    base2 = _res(_ind(sector="Educación  Distrital"), archivo="base.xlsb")
    nuevo2 = _res(_ind(sector="EDUCACIÓN DISTRITAL"))
    assert "ERROR_ESTABILIDAD" not in _tipos(validar_consistencia(base2, nuevo2))


def test_estabilidad_etiquetas_de_produccion():
    base = _res(_ind(ponderacion="10", linea_base="5"), archivo="base.xlsb")
    nuevo = _res(_ind(ponderacion="20", linea_base="7"))
    campos = {a.campo for a in validar_consistencia(base, nuevo)
              if a.tipo == "ERROR_ESTABILIDAD"}
    assert campos == {"Ponderación (%)", "Valor Línea Base"}


def test_no_numerico_estricto():
    """Divergencia (e): '1,5' NO es numérico para producción."""
    ind = _ind(avances={"2026_Q1": "1,5", "2026_Q2": "2.5"})
    alertas = [a for a in validar_archivo(_res(ind)) if a.tipo == "ERROR_NO_NUMERICO"]
    assert len(alertas) == 1
    assert alertas[0].campo == "Avance 2026 Q1"
    assert alertas[0].detalle.startswith("El valor '1,5' no es numérico")


def test_acumulado_usa_fecha_inicio_para_anio_de_arranque():
    """Divergencia (c): el año de inicio sale de fecha_inicio, no de min(metas)."""
    # metas desde 2019, pero fecha_inicio 2025 → solo suma metas 2025-2026 (=20)
    ind = _ind(fecha_inicio="2025-01-01", corte="Q2", anio_reporte=2026,
               acumulados={"2026": 25},
               metas={"2019": 100, "2025": 10, "2026": 10},
               avances={"2026_Q1": 5})
    tipos = _tipos(validar_archivo(_res(ind)))
    assert "ADVERTENCIA_ACUM_META_VIG" in tipos       # 25 > 20
    # sin fecha_inicio: fallback a anio_min=2018 → suma 120 → no alerta
    ind2 = _ind(fecha_inicio=None, corte="Q2", anio_reporte=2026,
                acumulados={"2026": 25},
                metas={"2019": 100, "2025": 10, "2026": 10},
                avances={"2026_Q1": 5})
    assert "ADVERTENCIA_ACUM_META_VIG" not in _tipos(validar_archivo(_res(ind2)))


def test_acumulado_supera_meta_final():
    ind = _ind(corte="Q2", anio_reporte=2026, meta_final=20,
               acumulados={"2026": 25}, metas={"2026": 30},
               avances={"2026_Q1": 25})
    assert "ADVERTENCIA_ACUM_META_FIN" in _tipos(validar_archivo(_res(ind)))


def test_pct_hasta_vig_fuera_de_rango_y_etiqueta():
    ind = _ind(metas={"2026": 100}, pct_vigencia={"2026": 0.30},
               avances={"2026_Q1": 30}, acumulados={"2026": 30})
    bajos = [a for a in validar_archivo(_res(ind))
             if a.tipo == "ADVERTENCIA_PCT_HASTA_VIG"]
    assert len(bajos) == 1
    assert bajos[0].campo == "% Avance Hasta Vigencia 2026"   # etiqueta de producción
    assert "inferior al 50%" in bajos[0].detalle


def test_alertas_con_los_umbrales_de_quien_valida():
    """Con el semáforo del aplicativo (rojo 40, naranja 110) cambian el piso y
    el techo de las alertas, y el texto dice el umbral usado."""
    u = {"rojo": 40, "amarillo": 60, "naranja": 110}
    ind = _ind(metas={"2026": 100}, pct_vigencia={"2026": 0.45},
               avances={"2026_Q1": 45}, acumulados={"2026": 45})
    assert "ADVERTENCIA_PCT_HASTA_VIG" in _tipos(validar_archivo(_res(ind)))       # < 50 %
    assert "ADVERTENCIA_PCT_HASTA_VIG" not in _tipos(validar_archivo(_res(ind), umbrales=u))
    alto = _ind(metas={"2026": 100}, pct_vigencia={"2026": 1.15},
                avances={"2026_Q1": 60, "2026_Q2": 55}, acumulados={"2026": 115})
    assert "ADVERTENCIA_AVANCE" not in _tipos(validar_archivo(_res(alto)))          # ≤ 125 %
    con_u = validar_archivo(_res(alto), umbrales=u)
    assert {"ADVERTENCIA_AVANCE", "ADVERTENCIA_LIMITE_VIG", "ADVERTENCIA_PCT_HASTA_VIG"} <= set(_tipos(con_u))
    assert any("supera el 110%" in a.detalle for a in con_u)
    assert any("supera 110% de la meta" in a.detalle for a in con_u)
    base = _res(alto, archivo="base.xlsb")
    assert "ADVERTENCIA_AVANCE" in _tipos(validar_consistencia(base, _res(alto), umbrales=u))


def test_limites_de_semaforo():
    from extractor_pa.seguimiento.validacion_seg import limites_de_semaforo
    assert limites_de_semaforo() == (0.5, 1.25)
    assert limites_de_semaforo({"rojo": 40, "amarillo": 60, "naranja": 110}) == (0.4, 1.1)
    assert limites_de_semaforo({"rojo": 62.5}) == (0.625, 1.25)


def test_cualitativo_solo_vigentes_y_periodicidad():
    ind = _ind(estado="Vigente", periodicidad="Trimestral", corte="Q2",
               cualitativos={"2026_Q1": "texto"})       # falta Q2
    cual = [a for a in validar_archivo(_res(ind)) if a.tipo == "ADVERTENCIA_CUAL"]
    assert [c.campo for c in cual] == ["Cualitativo 2026 Q2"]
    # no vigente → nada
    ind2 = _ind(estado="No vigente", cualitativos={})
    assert "ADVERTENCIA_CUAL" not in _tipos(validar_archivo(_res(ind2)))
    # semestral: solo el trimestre de corte
    ind3 = _ind(periodicidad="Semestral", corte="Q2", cualitativos={})
    cual3 = [a for a in validar_archivo(_res(ind3)) if a.tipo == "ADVERTENCIA_CUAL"]
    assert [c.campo for c in cual3] == ["Cualitativo 2026 Q2"]


def test_discrepancia_pct():
    """El denominador es la meta DEL PERÍODO, no la meta anual completa.

    El indicador es Suma con corte Q2: a junio le corresponde la mitad de la
    meta del año (100×6/12 = 50), y lleva 50 reportados → 100 %. Antes se
    dividía el acumulado entre la meta anual entera (50/100 = 50 %), sin mirar
    el tipo de anualización ni el corte.
    """
    ind = _ind(metas={"2026": 100}, acumulados={"2026": 50},
               pct_vigencia={"2026": 0.60}, avances={"2026_Q1": 50})
    disc = [a for a in validar_archivo(_res(ind))
            if a.tipo == "ADVERTENCIA_DISCREPANCIA_PCT"]
    assert len(disc) == 1
    assert disc[0].val_base == "Calculado=1.000 (suma de reportes=50/meta del periodo=50)"
    assert disc[0].val_nuevo == "Reportado=0.600"


def test_discrepancia_pct_no_usa_notacion_cientifica():
    """Las cifras grandes deben leerse: 50899 y no 5.09e+04."""
    ind = _ind(metas={"2026": 101798}, acumulados={"2026": 50899},
               pct_vigencia={"2026": 0.10}, avances={"2026_Q1": 50899})
    disc = [a for a in validar_archivo(_res(ind))
            if a.tipo == "ADVERTENCIA_DISCREPANCIA_PCT"]
    assert len(disc) == 1
    assert "50899" in disc[0].val_base
    assert "e+" not in disc[0].val_base


# ─────────────────────────── % de avance en la vigencia (PAV) ───────────────────────────

def test_pct_vigencia_contra_la_meta_del_periodo():
    """PAV divide por la meta del período (MP), no por la meta del año entero.

    Es la cuenta de la columna «Porcentaje de Avance en la Vigencia» del Excel
    del SDP: DDHH 2.5.3 (Suma trimestral) da 193,4 % a S1-26 y con la meta
    anual completa quedaba en 96,7 %."""
    # SUMA: Σ reportes del año / MP (a Q2 de un trimestral, MP = MV·6/12)
    assert calc_pct_vigencia("Suma", 50, 0, [30, 20]) == pytest.approx(1.0)
    # CONSTANTE: último reporte / MP
    assert calc_pct_vigencia("Constante", 95, 0, [80, 90]) == pytest.approx(90 / 95)
    # CRECIENTE: (último − LB)/(MP − LB); MP = 30 + (50 − 30)·6/12 = 40
    assert calc_pct_vigencia("Creciente", 40, 10, [38]) == pytest.approx(28 / 30)
    # DECRECIENTE: (último − LB)/(MP − LB), también con meta 0
    assert calc_pct_vigencia("Decreciente", 15, 20, [12]) == pytest.approx(1.6)
    assert calc_pct_vigencia("Decreciente", 0, 20, [5]) == pytest.approx(0.75)


def test_pct_vigencia_vacio():
    assert calc_pct_vigencia("Suma", 50, 0, []) is None             # no reportó en el año
    assert calc_pct_vigencia("Constante", 95, 0, [None]) is None
    assert calc_pct_vigencia("Suma", None, 0, [5]) is None          # sin meta
    assert calc_pct_vigencia("Suma", 0, 0, [5]) is None
    assert calc_pct_vigencia("Constante", 0, 0, [5]) is None
    assert calc_pct_vigencia("Creciente", 10, 10, [12]) is None     # MP = LB


def test_reportes_vigencia():
    segs = [dict(anio=2025, trimestre=4, valor_avance=9),
            dict(anio=2026, trimestre=2, valor_avance=4),
            dict(anio=2026, trimestre=1, valor_avance=3),
            dict(anio=2026, trimestre=3, valor_avance=None),
            dict(anio=2026, trimestre=4, valor_avance=0, sintetico=1)]
    assert reportes_vigencia(segs, 2026, 1) == [3]
    assert reportes_vigencia(segs, 2026) == [3, 4]      # en orden; la sintética no es reporte
    assert reportes_vigencia(segs, 2024) == []


def test_metricas_corte_trae_pav():
    segs = [dict(anio=2026, trimestre=q, meta_anual=100, meta_final=400,
                 acumulado=None, valor_avance=v) for q, v in ((1, 30), (2, 20))]
    m = metricas_corte("Suma", "Trimestral", 0.0, segs, segs, 2026, 2)
    assert m["mp"] == pytest.approx(50)
    assert m["pav"] == pytest.approx(1.0)
    # Sin reportes en un año que le exige reporte, un CRECIENTE repite su
    # último valor (0.26.0): 10 contra la meta de 20 → 50 %.
    nivel = _segs_nivel({2025: 10, 2026: 20}, 20, {2025: 10})
    m = metricas_corte("Creciente", "Anual", 0.0, nivel, nivel, 2026, 4)
    assert m["pav"] == pytest.approx(0.5) and m["phv"] is not None
    # Si en el año aún no le toca reportar, sigue sin PAV.
    m = metricas_corte("Creciente", "Anual", 0.0, nivel, nivel, 2026, 2)
    assert m["pav"] is None


def test_pct_vigencia_inicio_a_mitad_de_anio():
    """Un semestral que inicia en septiembre reporta en Q4 (S2): a ese corte la
    meta del período es la del año completo."""
    segs = [dict(anio=2025, trimestre=4, meta_anual=10, meta_final=30,
                 acumulado=5, valor_avance=5)]
    m = metricas_corte("Suma", "Semestral", 0.0, segs, segs, 2025, 4,
                       fecha_inicio="2025-09-15")
    assert not m["sin_iniciar"]
    assert m["trimestre_efectivo"] == 4 and m["mp"] == pytest.approx(10)
    assert m["pav"] == pytest.approx(0.5)


def test_limite_vigencia_contra_la_meta_del_periodo():
    """ADVERTENCIA_LIMITE_VIG es la contraparte calculada de ADVERTENCIA_AVANCE:
    compara el avance en la vigencia (contra MP) con el techo del semáforo."""
    # Suma trimestral a Q2: 70 reportados contra MP 50 → 140 % (con la meta del
    # año entera eran 70 % y no saltaba).
    ind = _ind(metas={"2026": 100}, avances={"2026_Q1": 40, "2026_Q2": 30})
    lim = [a for a in validar_archivo(_res(ind)) if a.tipo == "ADVERTENCIA_LIMITE_VIG"]
    assert len(lim) == 1
    assert lim[0].val_base == "Meta del periodo=50"
    assert lim[0].val_nuevo == "Suma=70 (140.0%)"
    assert "supera 125% de la meta" in lim[0].detalle
    # Decreciente por encima de su meta va atrasado, no sobre ejecutado:
    # LB 20, MP 12,5 a Q2 y reporta 14 → 80 %.
    dec = dict(tipo_anualizacion="Decreciente", linea_base="20", meta_final=10,
               metas={"2025": 15, "2026": 10})
    atrasado = _ind(avances={"2026_Q1": 14}, **dec)
    assert "ADVERTENCIA_LIMITE_VIG" not in _tipos(validar_archivo(_res(atrasado)))
    adelantado = _ind(avances={"2026_Q1": 5}, **dec)        # (5 − 20)/(12,5 − 20) = 200 %
    assert "ADVERTENCIA_LIMITE_VIG" in _tipos(validar_archivo(_res(adelantado)))


def test_cambio_de_meta_genera_advertencia():
    """Un ajuste al plan cambia el denominador de todos los porcentajes."""
    base = _res(_ind(metas={"2025": 10, "2026": 10, "final": 30}), archivo="base.xlsb")
    nuevo = _res(_ind(metas={"2025": 10, "2026": 15, "final": 45}))
    camb = [a for a in validar_consistencia(base, nuevo)
            if a.tipo == "ADVERTENCIA_CAMBIO_META"]
    assert [c.campo for c in camb] == ["Meta 2026", "Meta final"]
    assert camb[0].val_base == "10" and camb[0].val_nuevo == "15"
    assert camb[0].periodo == "2026"
    assert camb[1].periodo == ""      # la meta final no cuelga de una vigencia
    assert camb[0].severidad == "Advertencia"


def test_meta_nueva_o_igual_no_genera_advertencia():
    """Una vigencia que aparece por primera vez no es un cambio de meta."""
    base = _res(_ind(metas={"2025": 10, "final": 30}), archivo="base.xlsb")
    nuevo = _res(_ind(metas={"2025": 10, "2027": 12, "final": 30}))
    assert not [a for a in validar_consistencia(base, nuevo)
                if a.tipo == "ADVERTENCIA_CAMBIO_META"]


def test_meta_retirada_y_movida_de_anio():
    """PP DDHH 5.6.5: el archivo 2025 dejó la meta 27 en 2019 y el de 2026 la
    corrigió a 2020. PP DDHH 4.6.2: el plan 2026 retiró la meta 2020."""
    base = _res(_ind(codigo="5.6.5", metas={"2019": 27, "2021": 26, "2025": 28}),
                _ind(codigo="4.6.2", metas={"2020": 1, "2021": 1, "2025": 1}),
                archivo="base.xlsb")
    nuevo = _res(_ind(codigo="5.6.5", metas={"2020": 27, "2021": 26, "2025": 28, "2026": 27}),
                 _ind(codigo="4.6.2", metas={"2021": 1, "2025": 1, "2026": 1}))
    nuevo.metadatos.anios_detectados = list(range(2018, 2027))   # la plantilla cubre 2019
    camb = [(a.codigo, a.campo, a.val_base, a.val_nuevo)
            for a in validar_consistencia(base, nuevo)
            if a.tipo == "ADVERTENCIA_CAMBIO_META"]
    assert camb == [
        ("5.6.5", "Meta 2019", "27", "vacía"),
        ("5.6.5", "Meta 2020", "vacía", "27"),
        ("4.6.2", "Meta 2020", "1", "vacía"),
    ]   # la meta 2026 es una vigencia nueva: no es un cambio


def test_meta_fuera_de_la_plantilla_no_se_da_por_retirada():
    """Si el archivo nuevo ya no trae la columna 2018, esa meta no se retiró."""
    base = _res(_ind(metas={"2018": 5, "2019": 5}), archivo="base.xlsb")
    nuevo = _res(_ind(metas={"2019": 5, "2020": 5}))
    assert not [a for a in validar_consistencia(base, nuevo)
                if a.tipo == "ADVERTENCIA_CAMBIO_META"]


def test_meta_sin_reporte_respeta_la_periodicidad():
    """Solo se exige el reporte que la periodicidad pide al corte."""
    def sin_rep(**kw):
        ind = _ind(metas={"2026": 10}, fecha_inicio="2019-01-01", **kw)
        return [a for a in validar_archivo(_res(ind))
                if a.tipo == "ADVERTENCIA_META_SIN_REP"]

    # Anual a junio: todavía no le toca
    assert sin_rep(periodicidad="Anual", avances={}) == []
    # Anual al cierre sin reporte: sí
    assert [a.val_nuevo for a in sin_rep(periodicidad="Anual", corte="Q4", avances={})] \
        == ["Sin reporte en Q4"]
    # Trimestral que reportó Q1 pero no Q2
    alerta = sin_rep(periodicidad="Trimestral", avances={"2026_Q1": 3})
    assert [a.val_nuevo for a in alerta] == ["Sin reporte en Q2"]
    assert alerta[0].periodo == "2026 Q2"
    assert "prorrateada" in alerta[0].detalle
    # Semestral sin reporte en S1
    assert [a.val_nuevo for a in sin_rep(periodicidad="Semestral", avances={})] \
        == ["Sin reporte en Q2"]
    # Trimestral completo: nada
    assert sin_rep(periodicidad="Trimestral", avances={"2026_Q1": 3, "2026_Q2": 0}) == []


def test_meta_sin_reporte_respeta_inicio_y_fin():
    def sin_rep(**kw):
        ind = _ind(metas={"2026": 10}, periodicidad="Trimestral", avances={}, **kw)
        return [a.val_nuevo for a in validar_archivo(_res(ind))
                if a.tipo == "ADVERTENCIA_META_SIN_REP"]

    assert sin_rep(fecha_inicio="2026-04-01") == ["Sin reporte en Q2"]   # Q1 no aplica
    assert sin_rep(fecha_inicio="2026-01-01", fecha_fin="2026-03-31") == ["Sin reporte en Q1"]
    assert sin_rep(fecha_inicio="2026-07-01") == []


def test_meta_no_numerica_no_genera_advertencia():
    """Pasar de vacío a texto no es un cambio de meta."""
    base = _res(_ind(metas={"2026": "", "final": 30}), archivo="base.xlsb")
    nuevo = _res(_ind(metas={"2026": "N/A", "final": 30}))
    assert not [a for a in validar_consistencia(base, nuevo)
                if a.tipo == "ADVERTENCIA_CAMBIO_META"]


def test_cambio_de_estado_queda_registrado():
    base = _res(_ind(estado="Vigente"), archivo="base.xlsb")
    nuevo = _res(_ind(estado="No Vigente", ponderacion=0))
    est = [a for a in validar_consistencia(base, nuevo)
           if a.tipo == "INFO_CAMBIO_ESTADO"]
    assert len(est) == 1
    assert est[0].val_base == "Vigente" and est[0].val_nuevo == "No Vigente"
    assert est[0].severidad == "Info"


def test_estado_igual_no_genera_alerta():
    base = _res(_ind(estado="Vigente"), archivo="base.xlsb")
    assert not [a for a in validar_consistencia(base, _res(_ind(estado="vigente")))
                if a.tipo == "INFO_CAMBIO_ESTADO"]


def test_info_nuevo_faltante_textos_de_produccion():
    base = _res(_ind(codigo="9.9.9"), archivo="base.xlsb")
    nuevo = _res(_ind(codigo="8.8.8"))
    alertas = validar_consistencia(base, nuevo)
    nuevos = [a for a in alertas if a.tipo == "INFO_IND_NUEVO"]
    faltan = [a for a in alertas if a.tipo == "INFO_IND_FALTANTE"]
    assert len(nuevos) == 1 and len(faltan) == 1
    assert nuevos[0].detalle.startswith("Indicador 8.8.8 presente en este archivo")
    assert "recargue el archivo base" in nuevos[0].detalle
    assert faltan[0].detalle == "Presente en la base, ausente en el nuevo archivo"
    # la política del finding sale de los metadatos del archivo nuevo
    assert nuevos[0].politica == "PP Demo"
    assert nuevos[0].archivo == "nuevo.xlsb"


def test_indicador_desde_dict_mapea_claves_de_alertas():
    d = {
        "codigo": "1.1", "file": "x.xlsb", "corte": "Q2", "anio_reporte": 2026,
        "estado": "Vigente", "tipo_anual": "Decreciente",
        "periodicidad": "Trimestral", "fecha_inicio": 45658, "fecha_fin": None,
        "linea_base": "", "ind_esperado": "IE", "nombre": "Nom", "sector": "S",
        "entidad": "E", "ponderacion": 10, "politica": "PP",
        "avances": {"2026_Q1": 5}, "acumulados": {"2026": 5},
        "metas": {"2026": 10, "final": 40}, "pct_vigencia": {"2026": 0.5},
        "cualitativos": {"2026_Q1": "ok"}, "avance_enfoques": {},
    }
    ind = indicador_desde_dict(d)
    assert ind.indicador_esperado == "IE"
    assert ind.tipo_anualizacion == "Decreciente"
    assert ind.meta_final == 40
    assert "final" not in ind.metas and ind.metas["2026"] == 10
    assert ind.avances == {"2026_Q1": 5}
    # el dict original no se muta
    assert d["metas"] == {"2026": 10, "final": 40}


# ───────── reglas de vigencia y sector-entidad (posteriores a MS-32b) ─────────
# Portadas desde las reglas locales de alertas-seguimientos (2026-08-15) para que las
# dos aplicaciones validen igual desde la librería, en vez de duplicarlas.

def test_no_vigente_puede_bajar_ponderacion_a_cero():
    base = _ind(estado="Vigente", ponderacion=1.5)
    nuevo = _ind(estado="No Vigente", ponderacion=0)
    tipos = _tipos(validar_consistencia(_res(base), _res(nuevo)))
    assert "ERROR_ESTABILIDAD" not in tipos


def test_no_vigente_puede_adelantar_su_fecha_de_fin():
    base = _ind(estado="Vigente", fecha_fin="31/12/2033", ponderacion=1.5)
    nuevo = _ind(estado="No Vigente", fecha_fin="31/12/2026", ponderacion=1.5)
    tipos = _tipos(validar_consistencia(_res(base), _res(nuevo)))
    assert "ERROR_ESTABILIDAD" not in tipos


def test_no_vigente_no_puede_cambiar_cualquier_campo():
    """La excepción es acotada: cambiar el nombre sigue siendo un error."""
    base = _ind(estado="Vigente", nombre="Nombre original", ponderacion=1.5)
    nuevo = _ind(estado="No Vigente", nombre="Nombre distinto", ponderacion=1.5)
    hallazgos = [h for h in validar_consistencia(_res(base), _res(nuevo))
                 if h.tipo == "ERROR_ESTABILIDAD"]
    assert [h.campo for h in hallazgos] == ["Nombre del Indicador"]


def test_vigente_sin_ponderacion_es_error():
    tipos = _tipos(validar_archivo(_res(_ind(estado="Vigente", ponderacion=0))))
    assert "ERROR_PONDERACION_OBLIGATORIA" in tipos
    tipos = _tipos(validar_archivo(_res(_ind(estado="Vigente", ponderacion=None))))
    assert "ERROR_PONDERACION_OBLIGATORIA" in tipos


def test_vigente_con_ponderacion_no_alerta():
    tipos = _tipos(validar_archivo(_res(_ind(estado="Vigente", ponderacion=1.5))))
    assert "ERROR_PONDERACION_OBLIGATORIA" not in tipos


def test_no_vigente_sin_ponderacion_no_alerta():
    tipos = _tipos(validar_archivo(_res(_ind(estado="No Vigente", ponderacion=0))))
    assert "ERROR_PONDERACION_OBLIGATORIA" not in tipos


def test_sector_que_no_corresponde_a_la_entidad():
    mapa = {"secretaria distrital de integracion social": "Integración Social"}
    ind = _ind(entidad="Secretaría Distrital de Integración Social", sector="Salud")
    hallazgos = [h for h in validar_archivo(_res(ind), entidad_sector=mapa)
                 if h.tipo == "ADVERTENCIA_SECTOR_ENTIDAD"]
    assert len(hallazgos) == 1
    assert hallazgos[0].val_base == "Integración Social"   # el oficial
    assert hallazgos[0].val_nuevo == "Salud"               # lo que trae el archivo


def test_sector_correcto_no_alerta_aunque_difiera_en_tildes():
    mapa = {"secretaria distrital de integracion social": "Integración Social"}
    ind = _ind(entidad="SECRETARIA DISTRITAL DE INTEGRACION SOCIAL", sector="INTEGRACION SOCIAL")
    tipos = _tipos(validar_archivo(_res(ind), entidad_sector=mapa))
    assert "ADVERTENCIA_SECTOR_ENTIDAD" not in tipos


def test_sin_catalogo_la_regla_de_sector_no_corre():
    """Es opt-in: quien no inyecte el catálogo no cambia de comportamiento."""
    ind = _ind(entidad="Cualquiera", sector="Salud")
    assert "ADVERTENCIA_SECTOR_ENTIDAD" not in _tipos(validar_archivo(_res(ind)))


# ──────────────────── columnas de texto con valores numéricos ────────────────
#
# Regresión: la PP de Educación S1-2026 trae el nombre del indicador 3.1.1 como
# el float 0.0057, y `crear_hallazgo` reventaba con
# `TypeError: 'float' object is not subscriptable`. La corrección de origen es
# `utilidades.limpiar_texto`, que el extractor usa en las columnas que el
# modelo declara `Optional[str]`; `crear_hallazgo` queda además defendido.

def test_limpiar_texto_coerciona_numeros_a_str():
    assert limpiar_texto(0.0057) == "0.0057"
    assert limpiar_texto(2026) == "2026"
    assert limpiar_texto("  Indicador   demo ") == "Indicador demo"
    assert limpiar_texto(None) is None
    assert limpiar_texto("N/A") is None          # los nulos siguen siendo None
    assert limpiar_texto("-") is None


def test_limpiar_conserva_los_numeros_donde_si_importan():
    """`limpiar` no cambia: Ponderación y Línea Base siguen llegando numéricas."""
    assert limpiar(0.0057) == 0.0057
    assert isinstance(limpiar(0.0057), float)


def test_crear_hallazgo_no_revienta_con_nombre_numerico():
    h = crear_hallazgo("ADVERTENCIA_ESCALA", codigo="3.1.1", nombre=0.0057)
    assert h.nombre == "0.0057"


def test_crear_hallazgo_mantiene_la_paridad_con_textos():
    """Para un str el `str()` defensivo es la identidad."""
    largo = "x" * 200
    h = crear_hallazgo("ADVERTENCIA_ESCALA", codigo="1.1.1", nombre=largo,
                       campo="Avance 2026 Q2", periodo="2026 Q2", detalle="d")
    assert h.nombre == largo[:120]
    assert (h.campo, h.periodo, h.detalle) == ("Avance 2026 Q2", "2026 Q2", "d")
    vacio = crear_hallazgo("ADVERTENCIA_ESCALA", codigo="1.1.1")
    assert (vacio.nombre, vacio.campo, vacio.periodo, vacio.detalle) == ("", "", "", "")


def test_validar_archivo_con_campos_de_texto_numericos():
    """Un indicador con texto numérico no debe tumbar la validación."""
    ind = _ind(nombre=0.0057, sector=123, entidad=456,
               avances={"2026_Q1": 0.5}, metas={"2026": 15.0})
    alertas = validar_archivo(_res(ind))
    assert all(isinstance(a.nombre, str) for a in alertas)
