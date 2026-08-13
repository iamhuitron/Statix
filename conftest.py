"""
Fixtures de pytest compartidos por todos los módulos de prueba.
"""

from __future__ import annotations

import pandas as pd
import pytest


@pytest.fixture
def sample_valid_df() -> pd.DataFrame:
    """DataFrame con 4 facturas válidas (2 Ingreso, 2 Egreso) sobre 2 meses."""
    return pd.DataFrame([
        {
            "uuid": "00000001-valid", "fecha": "2026-01-05",
            "rfc_emisor": "ABC850101AB1", "rfc_receptor": "XYZ900101XY2",
            "subtotal": 50000, "iva": 8000, "retenciones": 0, "total": 58000,
            "tipo_comprobante": "Ingreso",
        },
        {
            "uuid": "00000002-valid", "fecha": "2026-01-10",
            "rfc_emisor": "DEF760101DE3", "rfc_receptor": "GHI880101GH4",
            "subtotal": 30000, "iva": 4800, "retenciones": 0, "total": 34800,
            "tipo_comprobante": "Ingreso",
        },
        {
            "uuid": "00000003-valid", "fecha": "2026-02-05",
            "rfc_emisor": "XYZ900101XY2", "rfc_receptor": "ABC850101AB1",
            "subtotal": 10000, "iva": 1600, "retenciones": 0, "total": 11600,
            "tipo_comprobante": "Egreso",
        },
        {
            "uuid": "00000004-valid", "fecha": "2026-02-15",
            "rfc_emisor": "GHI880101GH4", "rfc_receptor": "DEF760101DE3",
            "subtotal": 12500, "iva": 2000, "retenciones": 0, "total": 14500,
            "tipo_comprobante": "Egreso",
        },
    ])


@pytest.fixture
def sample_invalid_df() -> pd.DataFrame:
    """DataFrame con 2 registros inválidos (total incorrecto y RFC malo)."""
    return pd.DataFrame([
        {
            "uuid": "ERRTEST01", "fecha": "2026-01-20",
            "rfc_emisor": "ABC850101AB1", "rfc_receptor": "XYZ900101XY2",
            "subtotal": 40000, "iva": 6400, "retenciones": 0, "total": 99999,
            "tipo_comprobante": "Ingreso",
            "_errores": "Descuadre fiscal: esperado 46400, encontrado 99999",
        },
        {
            "uuid": "ERRTEST02", "fecha": "2026-01-22",
            "rfc_emisor": "INVALIDO", "rfc_receptor": "XYZ900101XY2",
            "subtotal": 20000, "iva": 3200, "retenciones": 0, "total": 23200,
            "tipo_comprobante": "Ingreso",
            "_errores": "RFC emisor con estructura inválida",
        },
    ])


@pytest.fixture
def sample_kpis() -> dict:
    return {
        "ingresos": 92800.0, "gastos": 26100.0, "iva_neto": 11200.0,
        "balance": 66700.0, "total_facturas": 4,
        "facturas_ingreso": 2, "facturas_egreso": 2,
    }
