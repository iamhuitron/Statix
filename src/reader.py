"""
Módulo Reader — Fase 1: Carga e integridad de datos.

Responsable de leer archivos CSV/JSON de facturación (CFDI) y
separar los registros en facturas válidas y alertas de integridad.
"""

from __future__ import annotations

import io
import re
from decimal import Decimal, InvalidOperation

import pandas as pd

# RFC mexicano persona física (13 chars) o moral (12 chars)
RFC_PATTERN = re.compile(r"^([A-ZÑ&]{3,4})\d{6}([A-Z\d]{3})$")

REQUIRED_COLUMNS = [
    "uuid",
    "fecha",
    "rfc_emisor",
    "rfc_receptor",
    "subtotal",
    "iva",
    "retenciones",
    "total",
    "tipo_comprobante",
]


def load_invoices(uploaded_file) -> pd.DataFrame:
    """Carga un archivo CSV o JSON en un DataFrame.

    Maneja archivos subidos vía Streamlit (UploadedFile) y objetos
    BytesIO simples, además de encodings latinos comunes en archivos
    de facturación mexicana.
    """
    raw = uploaded_file.read()
    name = getattr(uploaded_file, "name", "file.csv").lower()

    if name.endswith(".json"):
        df = pd.read_json(io.BytesIO(raw))
    else:
        # Intentar encodings frecuentes en archivos SAT / contables
        for enc in ("utf-8-sig", "latin-1", "utf-8"):
            try:
                df = pd.read_csv(io.BytesIO(raw), encoding=enc)
                break
            except (UnicodeDecodeError, Exception):
                continue
        else:
            raise ValueError("No se pudo leer el archivo CSV. Revisa su codificación.")

    # Normalizar nombres de columnas
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    # Normalizar campos numéricos (comas → punto, quitar $ y espacios)
    for col in ("subtotal", "iva", "retenciones", "total"):
        if col in df.columns:
            df[col] = (
                df[col]
                .astype(str)
                .str.replace(r"[\$,\s]", "", regex=True)
                .str.replace(",", ".")
            )
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def _to_decimal(value) -> Decimal | None:
    """Convierte un valor a Decimal de forma segura."""
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return None


def _is_valid_rfc(rfc: object) -> bool:
    if not isinstance(rfc, str):
        return False
    return bool(RFC_PATTERN.match(rfc.strip().upper()))


def validate_invoices(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Audita cada fila y separa registros en válidos e inválidos.

    Valida:
    - Ecuación fiscal: Total = Subtotal + IVA - Retenciones
    - Estructura de RFC emisor y receptor (regex SAT)
    - Presencia del Folio Fiscal (UUID)
    - Valores numéricos no nulos

    Returns:
        (valid_df, invalid_df) — ambos con el mismo schema; invalid_df
        incluye la columna extra '_errores' con descripción detallada.
    """
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Faltan columnas requeridas: {missing}")

    error_list: list[str] = []
    valid_flags: list[bool] = []

    for _, row in df.iterrows():
        row_errors: list[str] = []

        subtotal = _to_decimal(row.get("subtotal"))
        iva = _to_decimal(row.get("iva"))
        retenciones = _to_decimal(row.get("retenciones")) or Decimal("0")
        total = _to_decimal(row.get("total"))

        if subtotal is None or iva is None or total is None:
            row_errors.append("Valores numéricos inválidos o nulos")
        else:
            esperado = subtotal + iva - retenciones
            if esperado != total:
                row_errors.append(
                    f"Descuadre fiscal: esperado {esperado}, encontrado {total}"
                )

        if not _is_valid_rfc(row.get("rfc_emisor", "")):
            row_errors.append("RFC emisor con estructura inválida")

        if not _is_valid_rfc(row.get("rfc_receptor", "")):
            row_errors.append("RFC receptor con estructura inválida")

        uuid_val = row.get("uuid")
        if pd.isna(uuid_val) or not str(uuid_val).strip():
            row_errors.append("Folio Fiscal (UUID) ausente")

        error_list.append("; ".join(row_errors))
        valid_flags.append(len(row_errors) == 0)

    df = df.copy()
    df["_errores"] = error_list
    mask = pd.Series(valid_flags, index=df.index)

    valid_df = df[mask].drop(columns=["_errores"]).reset_index(drop=True)
    invalid_df = df[~mask].reset_index(drop=True)

    return valid_df, invalid_df
