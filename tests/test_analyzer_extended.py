"""Pruebas para las funciones añadidas en la segunda iteración del Analyzer."""

import pandas as pd
import pytest

from src.analyzer import compare_periods, provider_stats


# ── provider_stats ────────────────────────────────────────────────────────────

def test_provider_stats_columnas_requeridas(sample_valid_df):
    stats = provider_stats(sample_valid_df, col="rfc_emisor")
    for col in ("RFC", "Facturas", "Total", "Promedio", "Pct_Total"):
        assert col in stats.columns


def test_provider_stats_orden_descendente(sample_valid_df):
    stats = provider_stats(sample_valid_df, col="rfc_emisor")
    totals = stats["Total"].tolist()
    assert totals == sorted(totals, reverse=True)


def test_provider_stats_pct_suma_100(sample_valid_df):
    stats = provider_stats(sample_valid_df, col="rfc_emisor")
    assert abs(stats["Pct_Total"].sum() - 100.0) < 0.5


def test_provider_stats_df_vacio():
    stats = provider_stats(pd.DataFrame(), col="rfc_emisor")
    assert stats.empty


# ── compare_periods ───────────────────────────────────────────────────────────

def test_compare_periods_claves_presentes(sample_valid_df):
    comp = compare_periods(sample_valid_df, sample_valid_df)
    for key in ("ingresos", "gastos", "iva_neto", "balance", "total_facturas"):
        assert key in comp
        assert "delta" in comp[key]
        assert "pct_cambio" in comp[key]


def test_compare_periods_mismo_df_delta_cero(sample_valid_df):
    comp = compare_periods(sample_valid_df, sample_valid_df)
    assert comp["ingresos"]["delta"] == pytest.approx(0.0)
    assert comp["gastos"]["delta"] == pytest.approx(0.0)


def test_compare_periods_rfcs_nuevos(sample_valid_df):
    df2 = sample_valid_df.copy()
    df2.loc[0, "rfc_receptor"] = "NVO010101NV1"
    comp = compare_periods(sample_valid_df, df2)
    assert "NVO010101NV1" in comp["rfcs_nuevos"]


def test_compare_periods_rfcs_perdidos(sample_valid_df):
    df1 = sample_valid_df.copy()
    df1.loc[0, "rfc_receptor"] = "OLD010101OL1"
    comp = compare_periods(df1, sample_valid_df)
    assert "OLD010101OL1" in comp["rfcs_perdidos"]
