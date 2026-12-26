"""
Módulo Exporter — Exportación a Excel formateado.

Genera un Workbook con cuatro hojas:
  1. Resumen       — KPIs y métricas clave
  2. Facturas      — registros válidos
  3. Alertas       — registros inválidos con descripción del error
  4. Anomalías     — focos rojos detectados (si los hay)
"""

from __future__ import annotations

import io
from datetime import datetime

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import (
    Alignment,
    Border,
    Font,
    PatternFill,
    Side,
)
from openpyxl.utils import get_column_letter

# ── Paleta ─────────────────────────────────────────────────────────────────────
_C_HEADER_BG   = "0F172A"   # slate-900
_C_HEADER_FG   = "F1F5F9"   # slate-100
_C_ROW_ODD     = "1E293B"   # slate-800
_C_ROW_EVEN    = "0F172A"   # slate-900
_C_ACCENT      = "0EA5E9"   # sky-500
_C_DANGER      = "F43F5E"   # rose-500
_C_SUCCESS     = "22C55E"   # green-500
_C_TEXT        = "F1F5F9"
_C_MUTED       = "94A3B8"
_C_BORDER      = "334155"   # slate-700

_FMT_CURRENCY  = '$#,##0.00'
_FMT_DATE      = 'YYYY-MM-DD'

# ── Helpers de estilo ──────────────────────────────────────────────────────────

def _fill(hex_color: str) -> PatternFill:
    return PatternFill("solid", fgColor=hex_color)


def _font(bold=False, color=_C_TEXT, size=10) -> Font:
    return Font(name="Calibri", bold=bold, color=color, size=size)


def _border() -> Border:
    side = Side(style="thin", color=_C_BORDER)
    return Border(left=side, right=side, top=side, bottom=side)


def _center() -> Alignment:
    return Alignment(horizontal="center", vertical="center", wrap_text=True)


def _right() -> Alignment:
    return Alignment(horizontal="right", vertical="center")


def _autofit_columns(ws, max_width: int = 42) -> None:
    for col_cells in ws.columns:
        length = max(
            len(str(cell.value or "")) for cell in col_cells
        )
        ws.column_dimensions[get_column_letter(col_cells[0].column)].width = min(
            length + 3, max_width
        )


# ── Escritura de sheets ────────────────────────────────────────────────────────

def _write_header_row(ws, headers: list[str], row: int = 1) -> None:
    for col_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=row, column=col_idx, value=h)
        cell.fill = _fill(_C_HEADER_BG)
        cell.font = _font(bold=True, color=_C_ACCENT)
        cell.alignment = _center()
        cell.border = _border()


def _sanitize_cell(val):
    if isinstance(val, str) and val and val[0] in ("=", "+", "-", "@", "\t", "\r"):
        return f"'{val}"
    return val


def _write_data_row(ws, row_data: list, row_idx: int, currency_cols: set[int]) -> None:
    is_odd = row_idx % 2 == 0
    bg = _C_ROW_ODD if is_odd else _C_ROW_EVEN
    for col_idx, val in enumerate(row_data, start=1):
        cell = ws.cell(row=row_idx, column=col_idx, value=_sanitize_cell(val))
        cell.fill = _fill(bg)
        cell.font = _font()
        cell.border = _border()
        if col_idx in currency_cols:
            cell.number_format = _FMT_CURRENCY
            cell.alignment = _right()
        else:
            cell.alignment = Alignment(vertical="center", wrap_text=False)


def _write_df_to_sheet(
    ws,
    df: pd.DataFrame,
    title: str,
    currency_cols_names: list[str] | None = None,
) -> None:
    """Vuelca un DataFrame en la hoja con formato completo."""
    if df.empty:
        ws["A1"].value = f"Sin registros para '{title}'."
        ws["A1"].font = _font(color=_C_MUTED)
        return

    currency_cols_names = currency_cols_names or []
    headers = list(df.columns)
    currency_idx = {i + 1 for i, h in enumerate(headers) if h in currency_cols_names}

    ws.freeze_panes = "A2"
    _write_header_row(ws, headers, row=1)

    for row_idx, (_, row) in enumerate(df.iterrows(), start=2):
        _write_data_row(ws, list(row), row_idx, currency_idx)

    _autofit_columns(ws)


# ── Hoja Resumen ───────────────────────────────────────────────────────────────

def _write_resumen(ws, kpis: dict) -> None:
    # Título
    ws.merge_cells("A1:C1")
    title_cell = ws["A1"]
    title_cell.value = "Statix — Reporte de Auditoría Fiscal"
    title_cell.font = Font(name="Calibri", bold=True, size=16, color=_C_ACCENT)
    title_cell.alignment = _center()
    title_cell.fill = _fill(_C_HEADER_BG)

    # Subtítulo
    ws.merge_cells("A2:C2")
    date_cell = ws["A2"]
    date_cell.value = f"Generado el {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    date_cell.font = _font(color=_C_MUTED)
    date_cell.alignment = _center()
    date_cell.fill = _fill(_C_HEADER_BG)

    ws.append([])  # fila vacía (row 3)

    # Headers de KPI
    kpi_headers = ["Indicador", "Valor", "Nota"]
    _write_header_row(ws, kpi_headers, row=4)

    kpi_rows = [
        ("Ingresos Totales",   kpis["ingresos"],       f"{kpis['facturas_ingreso']} facturas"),
        ("Gastos Totales",     kpis["gastos"],         f"{kpis['facturas_egreso']} facturas"),
        ("IVA Neto",           kpis["iva_neto"],       "Por pagar" if kpis["iva_neto"] > 0 else "Saldo a favor"),
        ("Balance",            kpis["balance"],        "Superávit" if kpis["balance"] >= 0 else "Déficit"),
        ("Total Facturas",     kpis["total_facturas"], "válidas en el periodo"),
    ]

    for row_offset, (label, value, note) in enumerate(kpi_rows, start=5):
        ws.cell(row=row_offset, column=1, value=label).font = _font()
        val_cell = ws.cell(row=row_offset, column=2, value=value)
        val_cell.number_format = _FMT_CURRENCY if isinstance(value, float) else "General"
        val_cell.font = Font(name="Calibri", bold=True, size=11, color=_C_TEXT)
        val_cell.alignment = _right()
        ws.cell(row=row_offset, column=3, value=note).font = _font(color=_C_MUTED)

        for col in range(1, 4):
            cell = ws.cell(row=row_offset, column=col)
            is_odd = row_offset % 2 == 0
            cell.fill = _fill(_C_ROW_ODD if is_odd else _C_ROW_EVEN)
            cell.border = _border()

    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 22


# ── API pública ────────────────────────────────────────────────────────────────

def export_excel(
    kpis: dict,
    valid_df: pd.DataFrame,
    invalid_df: pd.DataFrame,
    anomalies: pd.DataFrame,
) -> bytes:
    """Genera un Workbook Excel formateado y lo devuelve como bytes.

    Args:
        kpis:       Resultado de ``calculate_kpis()``.
        valid_df:   DataFrame de facturas válidas.
        invalid_df: DataFrame de alertas de integridad.
        anomalies:  DataFrame de anomalías detectadas.

    Returns:
        Bytes del archivo .xlsx listo para descarga.
    """
    wb = Workbook()

    # ── Hoja 1: Resumen ────────────────────────────────────────────────
    ws_resumen = wb.active
    ws_resumen.title = "Resumen"
    ws_resumen.sheet_view.showGridLines = False
    _write_resumen(ws_resumen, kpis)

    # ── Hoja 2: Facturas Válidas ───────────────────────────────────────
    ws_valid = wb.create_sheet("Facturas Válidas")
    ws_valid.sheet_view.showGridLines = False
    _write_df_to_sheet(
        ws_valid, valid_df, "Facturas Válidas",
        currency_cols_names=["subtotal", "iva", "retenciones", "total"],
    )

    # ── Hoja 3: Alertas de Integridad ─────────────────────────────────
    ws_invalid = wb.create_sheet("Alertas de Integridad")
    ws_invalid.sheet_view.showGridLines = False
    _write_df_to_sheet(
        ws_invalid, invalid_df, "Alertas",
        currency_cols_names=["subtotal", "iva", "retenciones", "total"],
    )

    # ── Hoja 4: Anomalías (opcional) ──────────────────────────────────
    if not anomalies.empty:
        ws_anom = wb.create_sheet("Anomalías")
        ws_anom.sheet_view.showGridLines = False
        _write_df_to_sheet(
            ws_anom, anomalies, "Anomalías",
            currency_cols_names=["total"],
        )

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
