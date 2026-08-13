"""Pruebas unitarias para el módulo Analyzer (Fase 2)."""

import pandas as pd
import pytest

from src.analyzer import (
    calculate_kpis,
    detect_anomalies,
    monthly_breakdown,
    razon_circulante,
    top_clients,
)

# ── Fixtures ──────────────────────────────────────────────────────────────────

def make_df(rows):
    cols = ["uuid","fecha","rfc_emisor","rfc_receptor",
            "subtotal","iva","retenciones","total","tipo_comprobante"]
    return pd.DataFrame(rows, columns=cols)


SAMPLE = make_df([
    ["u1","2026-01-05","ABC850101AB1","XYZ900101XY2",100,16,0,116,"Ingreso"],
    ["u2","2026-01-10","ABC850101AB1","GHI880101GH4",200,32,0,232,"Ingreso"],
    ["u3","2026-02-05","DEF760101DE3","XYZ900101XY2",50,8,0,58,"Egreso"],
    ["u4","2026-02-15","DEF760101DE3","GHI880101GH4",60,9.6,0,69.6,"Egreso"],
])


# ── calculate_kpis ────────────────────────────────────────────────────────────

def test_kpis_ingresos_correctos():
    kpis = calculate_kpis(SAMPLE)
    assert kpis["ingresos"] == pytest.approx(348.0)


def test_kpis_gastos_correctos():
    kpis = calculate_kpis(SAMPLE)
    assert kpis["gastos"] == pytest.approx(127.6)


def test_kpis_iva_neto():
    kpis = calculate_kpis(SAMPLE)
    # IVA trasladado = 16+32 = 48; IVA acreditable = 8+9.6 = 17.6
    assert kpis["iva_neto"] == pytest.approx(30.4)


def test_kpis_df_vacio():
    kpis = calculate_kpis(pd.DataFrame())
    assert kpis["ingresos"] == 0.0
    assert kpis["total_facturas"] == 0


# ── monthly_breakdown ─────────────────────────────────────────────────────────

def test_monthly_breakdown_meses():
    mb = monthly_breakdown(SAMPLE)
    assert set(mb["mes"]) == {"2026-01", "2026-02"}


def test_monthly_breakdown_tipos():
    mb = monthly_breakdown(SAMPLE)
    tipos = set(mb["tipo_comprobante"].str.lower())
    assert "ingreso" in tipos
    assert "egreso" in tipos


# ── top_clients ───────────────────────────────────────────────────────────────

def test_top_clients_orden():
    top = top_clients(SAMPLE, col="rfc_receptor", n=2)
    assert top.iloc[0]["RFC"] == "GHI880101GH4"  # 232 > 116+58=174 > 69.6


# ── detect_anomalies ──────────────────────────────────────────────────────────

def test_detecta_uuid_duplicado():
    df_dup = make_df([
        ["dup1","2026-01-01","ABC850101AB1","XYZ900101XY2",100,16,0,116,"Ingreso"],
        ["dup1","2026-01-02","ABC850101AB1","XYZ900101XY2",100,16,0,116,"Ingreso"],
    ])
    anom = detect_anomalies(df_dup)
    assert len(anom) == 2
    assert "UUID duplicado" in anom["tipo_anomalia"].values


def test_detecta_gasto_atipico():
    normal = [
        [f"e{i}","2026-01-01","A","B",10,1.6,0,11.6,"Egreso"] for i in range(8)
    ]
    normal.append(["spike","2026-01-01","A","B",50000,8000,0,58000,"Egreso"])
    df_spike = make_df(normal)
    anom = detect_anomalies(df_spike, expense_zscore_threshold=2.5)
    tipos = anom["tipo_anomalia"].tolist()
    assert any("atípico" in t for t in tipos)


def test_sin_anomalias_retorna_vacio():
    anom = detect_anomalies(SAMPLE)
    assert anom.empty


# ── razon_circulante ──────────────────────────────────────────────────────────

def test_razon_circulante_calculo():
    assert razon_circulante(500, 250) == pytest.approx(2.0)


def test_razon_circulante_pasivo_cero():
    assert razon_circulante(100, 0) is None
