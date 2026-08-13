"""
Módulo Analyzer — Fase 2: Tablero de auditoría dinámica.

Calcula KPIs financieros, genera la serie temporal mensual para gráficas,
identifica los principales clientes y detecta anomalías sobre el conjunto
de facturas válidas.
"""

from __future__ import annotations

import pandas as pd


# ── KPIs principales ───────────────────────────────────────────────────────────

def calculate_kpis(df: pd.DataFrame) -> dict:
    """Calcula los indicadores clave del periodo filtrado.

    Returns:
        dict con:
            ingresos         — suma de totales tipo Ingreso
            gastos           — suma de totales tipo Egreso
            iva_neto         — IVA trasladado − IVA acreditable
            balance          — ingresos − gastos
            total_facturas   — número de facturas en el DataFrame
            facturas_ingreso — facturas tipo Ingreso
            facturas_egreso  — facturas tipo Egreso
    """
    if df.empty:
        return {
            "ingresos": 0.0, "gastos": 0.0, "iva_neto": 0.0,
            "balance": 0.0, "total_facturas": 0,
            "facturas_ingreso": 0, "facturas_egreso": 0,
        }

    tipo = df["tipo_comprobante"].astype(str).str.strip().str.lower()
    mask_i = tipo == "ingreso"
    mask_e = tipo == "egreso"

    ingresos = float(df.loc[mask_i, "total"].sum())
    gastos = float(df.loc[mask_e, "total"].sum())
    iva_neto = float(df.loc[mask_i, "iva"].sum() - df.loc[mask_e, "iva"].sum())

    return {
        "ingresos": ingresos,
        "gastos": gastos,
        "iva_neto": iva_neto,
        "balance": ingresos - gastos,
        "total_facturas": len(df),
        "facturas_ingreso": int(mask_i.sum()),
        "facturas_egreso": int(mask_e.sum()),
    }


# ── Serie temporal ─────────────────────────────────────────────────────────────

def monthly_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega totales por mes y tipo de comprobante para gráficas.

    Returns:
        DataFrame con columnas: mes (str YYYY-MM), tipo_comprobante, monto
    """
    if df.empty:
        return pd.DataFrame(columns=["mes", "tipo_comprobante", "monto"])

    work = df.copy()
    work["fecha_dt"] = pd.to_datetime(work["fecha"], errors="coerce")
    work = work.dropna(subset=["fecha_dt"])
    work["mes"] = work["fecha_dt"].dt.to_period("M").astype(str)
    work["tipo"] = work["tipo_comprobante"].astype(str).str.strip().str.capitalize()

    result = (
        work.groupby(["mes", "tipo"])["total"]
        .sum()
        .reset_index()
        .rename(columns={"tipo": "tipo_comprobante", "total": "monto"})
        .sort_values("mes")
    )
    return result


# ── Top clientes ───────────────────────────────────────────────────────────────

def top_clients(
    df: pd.DataFrame,
    col: str = "rfc_receptor",
    n: int = 5,
) -> pd.DataFrame:
    """Devuelve los N RFC con mayor monto total acumulado.

    Args:
        df:  DataFrame de facturas válidas (ya filtrado).
        col: Columna de RFC a agrupar ('rfc_receptor' o 'rfc_emisor').
        n:   Número de registros a devolver.

    Returns:
        DataFrame con columnas: RFC, Total, Porcentaje
    """
    if df.empty or col not in df.columns:
        return pd.DataFrame(columns=["RFC", "Total", "Porcentaje"])

    result = (
        df.groupby(col)["total"]
        .sum()
        .sort_values(ascending=False)
        .head(n)
        .reset_index()
        .rename(columns={col: "RFC", "total": "Total"})
    )
    total_sum = result["Total"].sum()
    result["Porcentaje"] = (
        result["Total"] / total_sum * 100 if total_sum else 0
    ).round(1)
    return result


# ── Detección de anomalías ─────────────────────────────────────────────────────

def detect_anomalies(
    df: pd.DataFrame,
    expense_zscore_threshold: float = 2.5,
) -> pd.DataFrame:
    """Detecta dos categorías de anomalías:

    1. **UUID duplicado**: más de un registro con el mismo Folio Fiscal.
    2. **Gasto atípico**: facturas de tipo Egreso con z-score por encima
       del umbral indicado (valor predeterminado 2.5 σ).

    Returns:
        DataFrame con todos los campos originales más la columna
        'tipo_anomalia' describiendo el foco rojo detectado.
    """
    if df.empty:
        return pd.DataFrame()

    records: list[dict] = []

    # ── UUID duplicados ──────────────────────────────────────────────────
    dup_mask = df.duplicated(subset=["uuid"], keep=False)
    for _, row in df[dup_mask].iterrows():
        records.append({**row.to_dict(), "tipo_anomalia": "UUID duplicado"})

    # ── Picos de gasto ───────────────────────────────────────────────────
    tipo = df["tipo_comprobante"].astype(str).str.strip().str.lower()
    gastos_df = df[tipo == "egreso"]

    if len(gastos_df) > 2:
        media = gastos_df["total"].mean()
        desv = gastos_df["total"].std(ddof=1)
        if desv and desv > 0:
            z_scores = (gastos_df["total"] - media).abs() / desv
            spikes = gastos_df[z_scores > expense_zscore_threshold]
            for _, row in spikes.iterrows():
                # Evitar duplicar si ya fue capturado por UUID duplicado
                if not dup_mask.get(row.name, False):
                    records.append({
                        **row.to_dict(),
                        "tipo_anomalia": (
                            f"Gasto atípico "
                            f"(z={((row['total'] - media) / desv):.1f}σ)"
                        ),
                    })

    if not records:
        return pd.DataFrame()

    anomalies = pd.DataFrame(records).drop_duplicates()
    # Ordenar columnas relevantes al frente
    priority = ["tipo_anomalia", "uuid", "fecha", "rfc_emisor", "rfc_receptor", "total"]
    cols = priority + [c for c in anomalies.columns if c not in priority]
    return anomalies[[c for c in cols if c in anomalies.columns]]


# ── Estadísticas por proveedor / cliente ──────────────────────────────────────

def provider_stats(
    df: pd.DataFrame,
    col: str = "rfc_emisor",
) -> pd.DataFrame:
    """Genera estadísticas agregadas por RFC.

    Args:
        df:  DataFrame de facturas válidas.
        col: Columna a agrupar (``'rfc_emisor'`` o ``'rfc_receptor'``).

    Returns:
        DataFrame con columnas:
            RFC, Facturas, Total, Promedio, Mínimo, Máximo,
            Primera Factura, Última Factura, % del Total
    """
    if df.empty or col not in df.columns:
        return pd.DataFrame()

    work = df.copy()
    work["fecha_dt"] = pd.to_datetime(work["fecha"], errors="coerce")

    stats = (
        work.groupby(col)
        .agg(
            Facturas=("uuid", "count"),
            Total=("total", "sum"),
            Promedio=("total", "mean"),
            Minimo=("total", "min"),
            Maximo=("total", "max"),
            Primera_Factura=("fecha_dt", "min"),
            Ultima_Factura=("fecha_dt", "max"),
        )
        .reset_index()
        .rename(columns={col: "RFC"})
    )

    grand_total = stats["Total"].sum()
    stats["Pct_Total"] = (
        (stats["Total"] / grand_total * 100).round(1) if grand_total else 0.0
    )
    stats["Primera_Factura"] = stats["Primera_Factura"].dt.strftime("%Y-%m-%d")
    stats["Ultima_Factura"] = stats["Ultima_Factura"].dt.strftime("%Y-%m-%d")
    for col_num in ("Total", "Promedio", "Minimo", "Maximo"):
        stats[col_num] = stats[col_num].round(2)

    return stats.sort_values("Total", ascending=False).reset_index(drop=True)


# ── Comparativa multi-período ──────────────────────────────────────────────────

def compare_periods(
    df1: pd.DataFrame,
    df2: pd.DataFrame,
) -> dict:
    """Compara los KPIs de dos períodos y calcula los deltas.

    Returns:
        Dict con claves: ingresos, gastos, iva_neto, balance, total_facturas.
        Cada clave contiene:
            - periodo_1   — valor del primer período
            - periodo_2   — valor del segundo período
            - delta       — diferencia (p2 − p1)
            - pct_cambio  — cambio porcentual (None si p1 == 0)

    También incluye:
        - rfcs_nuevos   — RFC receptores presentes en p2 pero no en p1
        - rfcs_perdidos — RFC receptores presentes en p1 pero no en p2
    """
    kpis1 = calculate_kpis(df1)
    kpis2 = calculate_kpis(df2)

    comparison: dict = {}
    for key in ("ingresos", "gastos", "iva_neto", "balance", "total_facturas"):
        v1 = kpis1[key]
        v2 = kpis2[key]
        delta = v2 - v1
        pct = round(delta / v1 * 100, 1) if v1 else None
        comparison[key] = {
            "periodo_1": v1,
            "periodo_2": v2,
            "delta": delta,
            "pct_cambio": pct,
        }

    rfcs1 = set(df1["rfc_receptor"].dropna()) if not df1.empty else set()
    rfcs2 = set(df2["rfc_receptor"].dropna()) if not df2.empty else set()
    comparison["rfcs_nuevos"] = sorted(rfcs2 - rfcs1)
    comparison["rfcs_perdidos"] = sorted(rfcs1 - rfcs2)

    return comparison


# ── Razón circulante ───────────────────────────────────────────────────────────

def razon_circulante(
    activo_circulante: float,
    pasivo_circulante: float,
) -> float | None:
    """Calcula la Razón Circulante para medir liquidez inmediata.

        Razón Circulante = Activo Circulante / Pasivo Circulante

    Returns:
        Resultado numérico o None si el pasivo es cero.
    """
    if not pasivo_circulante:
        return None
    return round(activo_circulante / pasivo_circulante, 4)
