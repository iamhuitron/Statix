"""Pruebas unitarias para el módulo Reader (Fase 1)."""

import io

import pandas as pd
import pytest

from src.reader import _is_valid_rfc, load_invoices, validate_invoices

# ── RFC ───────────────────────────────────────────────────────────────────────

def test_rfc_valido_persona_moral():
    assert _is_valid_rfc("ABC850101AB1")


def test_rfc_valido_persona_fisica():
    assert _is_valid_rfc("VECJ880326XXX")


def test_rfc_invalido_formato():
    assert not _is_valid_rfc("123-INVALIDO")


def test_rfc_invalido_tipo():
    assert not _is_valid_rfc(None)


# ── validate_invoices ─────────────────────────────────────────────────────────

def _df(overrides: dict) -> pd.DataFrame:
    base = {
        "uuid": "11111111-1111-1111-1111-111111111111",
        "fecha": "2026-01-01",
        "rfc_emisor": "ABC850101AB1",
        "rfc_receptor": "XYZ900101XY2",
        "subtotal": 100,
        "iva": 16,
        "retenciones": 0,
        "total": 116,
        "tipo_comprobante": "Ingreso",
    }
    base.update(overrides)
    return pd.DataFrame([base])


def test_factura_correcta_pasa_validacion():
    valid, invalid = validate_invoices(_df({}))
    assert len(valid) == 1
    assert invalid.empty


def test_descuadre_fiscal_detectado():
    valid, invalid = validate_invoices(_df({"total": 999}))
    assert valid.empty
    assert "Descuadre fiscal" in invalid.iloc[0]["_errores"]


def test_rfc_emisor_invalido_detectado():
    valid, invalid = validate_invoices(_df({"rfc_emisor": "INVALIDO"}))
    assert valid.empty
    assert "RFC emisor" in invalid.iloc[0]["_errores"]


def test_uuid_vacio_detectado():
    valid, invalid = validate_invoices(_df({"uuid": ""}))
    assert valid.empty
    assert "UUID" in invalid.iloc[0]["_errores"]


def test_columnas_faltantes_lanza_error():
    df_sin_col = pd.DataFrame([{"uuid": "x", "fecha": "2026-01-01"}])
    with pytest.raises(ValueError, match="Faltan columnas"):
        validate_invoices(df_sin_col)


def test_load_invoices_csv():
    csv_content = (
        "uuid,fecha,rfc_emisor,rfc_receptor,subtotal,iva,retenciones,total,tipo_comprobante\n"
        "aaa-01,2026-01-01,ABC850101AB1,XYZ900101XY2,100,16,0,116,Ingreso\n"
    )
    f = io.BytesIO(csv_content.encode())
    f.name = "test.csv"
    df = load_invoices(f)
    assert "uuid" in df.columns
    assert len(df) == 1


def test_nan_values_flagged_as_invalid_numeric_not_mismatch():
    valid, invalid = validate_invoices(_df({"subtotal": float("nan")}))
    assert valid.empty
    assert "Valores numéricos inválidos o nulos" in invalid.iloc[0]["_errores"]
