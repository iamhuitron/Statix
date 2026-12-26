"""Pruebas unitarias para el módulo Exporter (Excel)."""

import io

import pandas as pd
import pytest
from openpyxl import load_workbook

from src.exporter import export_excel


def test_excel_devuelve_bytes(sample_valid_df, sample_invalid_df, sample_kpis):
    result = export_excel(sample_kpis, sample_valid_df, sample_invalid_df, pd.DataFrame())
    assert isinstance(result, bytes)
    assert len(result) > 0


def test_excel_se_puede_leer_con_openpyxl(sample_valid_df, sample_invalid_df, sample_kpis):
    result = export_excel(sample_kpis, sample_valid_df, sample_invalid_df, pd.DataFrame())
    wb = load_workbook(io.BytesIO(result))
    assert "Resumen" in wb.sheetnames


def test_excel_contiene_hoja_facturas(sample_valid_df, sample_invalid_df, sample_kpis):
    result = export_excel(sample_kpis, sample_valid_df, sample_invalid_df, pd.DataFrame())
    wb = load_workbook(io.BytesIO(result))
    assert "Facturas Válidas" in wb.sheetnames


def test_excel_contiene_hoja_alertas(sample_valid_df, sample_invalid_df, sample_kpis):
    result = export_excel(sample_kpis, sample_valid_df, sample_invalid_df, pd.DataFrame())
    wb = load_workbook(io.BytesIO(result))
    assert "Alertas de Integridad" in wb.sheetnames


def test_excel_sin_anomalias_no_crea_hoja(sample_valid_df, sample_invalid_df, sample_kpis):
    result = export_excel(sample_kpis, sample_valid_df, sample_invalid_df, pd.DataFrame())
    wb = load_workbook(io.BytesIO(result))
    assert "Anomalías" not in wb.sheetnames


def test_excel_con_anomalias_crea_hoja(sample_valid_df, sample_invalid_df, sample_kpis):
    anom = pd.DataFrame([{
        "tipo_anomalia": "UUID duplicado",
        "uuid": "00000001-valid", "fecha": "2026-01-05",
        "rfc_emisor": "ABC850101AB1", "rfc_receptor": "XYZ900101XY2",
        "subtotal": 50000, "iva": 8000, "retenciones": 0,
        "total": 58000, "tipo_comprobante": "Ingreso",
    }])
    result = export_excel(sample_kpis, sample_valid_df, sample_invalid_df, anom)
    wb = load_workbook(io.BytesIO(result))
    assert "Anomalías" in wb.sheetnames


def test_excel_resumen_contiene_kpis(sample_valid_df, sample_invalid_df, sample_kpis):
    result = export_excel(sample_kpis, sample_valid_df, sample_invalid_df, pd.DataFrame())
    wb = load_workbook(io.BytesIO(result))
    ws = wb["Resumen"]
    cell_values = [ws.cell(row=r, column=1).value for r in range(1, 12)]
    assert any("Ingreso" in str(v) for v in cell_values if v)


def test_excel_facturas_tiene_filas_de_datos(sample_valid_df, sample_invalid_df, sample_kpis):
    result = export_excel(sample_kpis, sample_valid_df, sample_invalid_df, pd.DataFrame())
    wb = load_workbook(io.BytesIO(result))
    ws = wb["Facturas Válidas"]
    # Fila 1 = encabezados, resto = datos
    assert ws.max_row >= len(sample_valid_df) + 1


def test_excel_sanitizes_formula_injection_cells(sample_valid_df, sample_kpis):
    evil = sample_valid_df.copy()
    evil.loc[0, "rfc_emisor"] = "=cmd|'/C calc'!A0"
    result = export_excel(sample_kpis, evil, pd.DataFrame(), pd.DataFrame())
    wb = load_workbook(io.BytesIO(result))
    ws = wb["Facturas Válidas"]
    headers = [ws.cell(row=1, column=c).value for c in range(1, ws.max_column + 1)]
    col_idx = headers.index("rfc_emisor") + 1
    assert ws.cell(row=2, column=col_idx).value == "'=cmd|'/C calc'!A0"
