"""Pruebas unitarias para el módulo Writer (Fase 3)."""

import pandas as pd
import pytest

from src.writer import render_html_report, render_markdown_report

KPIS = {
    "ingresos": 58000.0, "gastos": 11600.0, "iva_neto": 6400.0,
    "balance": 46400.0, "total_facturas": 2, "facturas_ingreso": 1, "facturas_egreso": 1,
}
VALID = pd.DataFrame([{
    "uuid": "u1", "fecha": "2026-01-01", "rfc_emisor": "ABC850101AB1",
    "rfc_receptor": "XYZ900101XY2", "subtotal": 50000, "iva": 8000,
    "retenciones": 0, "total": 58000, "tipo_comprobante": "Ingreso",
}])
INVALID = pd.DataFrame([{
    "uuid": "u2", "fecha": "2026-01-02", "rfc_emisor": "BAD",
    "rfc_receptor": "XYZ900101XY2", "subtotal": 100, "iva": 16,
    "retenciones": 0, "total": 999, "tipo_comprobante": "Ingreso",
    "_errores": "Descuadre fiscal: esperado 116, encontrado 999",
}])
ANOM = pd.DataFrame()


def test_html_contiene_secciones_clave():
    html = render_html_report(KPIS, VALID, INVALID, ANOM)
    assert "Statix" in html
    assert "ABC850101AB1" in html
    assert "58,000.00" in html or "58000.00" in html
    assert "Descuadre fiscal" in html


def test_markdown_contiene_tabla_de_kpis():
    md = render_markdown_report(KPIS, VALID, INVALID, ANOM)
    assert "Ingresos Totales" in md
    assert "ABC850101AB1" in md
    assert "58000.00" in md


def test_html_sin_anomalias_no_muestra_seccion():
    html = render_html_report(KPIS, VALID, INVALID, ANOM)
    assert "Anomalías Detectadas" not in html


def test_html_con_anomalias_muestra_seccion():
    anom = pd.DataFrame([{
        "tipo_anomalia": "UUID duplicado", "uuid": "u1", "fecha": "2026-01-01",
        "rfc_emisor": "ABC850101AB1", "rfc_receptor": "XYZ900101XY2",
        "subtotal": 50000, "iva": 8000, "retenciones": 0,
        "total": 58000, "tipo_comprobante": "Ingreso",
    }])
    html = render_html_report(KPIS, VALID, INVALID, anom)
    assert "UUID duplicado" in html
