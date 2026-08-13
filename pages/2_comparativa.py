"""
Statix — Página: Comparativa de Períodos

Permite cargar un segundo archivo de facturación para comparar sus
KPIs contra el período base ya cargado en la sesión.
"""

from __future__ import annotations

import io

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.analyzer import calculate_kpis, compare_periods, monthly_breakdown
from src.reader import load_invoices, validate_invoices

st.set_page_config(
    page_title="Statix · Comparativa",
    page_icon="🔄",
    layout="wide",
)

st.markdown(
    """
    <style>
    [data-testid="metric-container"] {
        background: #1e293b; border: 1px solid #334155;
        border-radius: 10px; padding: 1rem 1.2rem;
    }
    [data-testid="metric-container"] label { color: #94a3b8 !important; }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        color: #f1f5f9 !important; font-size: 1.4rem !important;
    }
    .delta-up   { color: #22c55e !important; }
    .delta-down { color: #f43f5e !important; }
    </style>
    """,
    unsafe_allow_html=True,
)


def fmt(v: float) -> str:
    return f"${v:,.2f}"


def pct_arrow(pct: float | None) -> str:
    if pct is None:
        return "—"
    arrow = "↑" if pct >= 0 else "↓"
    return f"{arrow} {abs(pct):.1f}%"


def render_kpi_delta(label: str, v1: float, v2: float, delta: float, pct: float | None, is_currency=True) -> None:
    """Muestra tarjeta de KPI con delta coloreado."""
    with st.container():
        fmt_fn = fmt if is_currency else str
        delta_str = pct_arrow(pct)
        col_delta = "normal" if delta >= 0 else "inverse"
        st.metric(
            label=label,
            value=fmt_fn(v2) if is_currency else int(v2),
            delta=f"{delta_str}  ({fmt(delta) if is_currency else int(delta)})",
            delta_color=col_delta,
        )


def render_comparison_chart(df1: pd.DataFrame, df2: pd.DataFrame, lbl1: str, lbl2: str) -> None:
    mb1 = monthly_breakdown(df1)
    mb2 = monthly_breakdown(df2)

    if mb1.empty and mb2.empty:
        st.info("Sin datos suficientes para la gráfica de comparativa.")
        return

    # Totales mensuales (suma de tipos)
    def agg_month(mb: pd.DataFrame) -> pd.DataFrame:
        if mb.empty:
            return pd.DataFrame(columns=["mes", "monto"])
        return mb.groupby("mes")["monto"].sum().reset_index()

    agg1 = agg_month(mb1)
    agg2 = agg_month(mb2)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=agg1["mes"], y=agg1["monto"],
        name=lbl1, marker_color="#0ea5e9",
    ))
    fig.add_trace(go.Bar(
        x=agg2["mes"], y=agg2["monto"],
        name=lbl2, marker_color="#a855f7",
    ))
    fig.update_layout(
        barmode="group",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#cbd5e1",
        legend=dict(orientation="h", y=1.1),
        xaxis_title="Mes",
        yaxis_title="Monto Total (MXN)",
        margin=dict(t=30, b=10),
    )
    st.plotly_chart(fig, use_container_width=True)


# ── Main ───────────────────────────────────────────────────────────────────────

def main() -> None:
    st.markdown("## 🔄 Comparativa de Períodos")
    st.caption(
        "Compara los KPIs del archivo cargado en la página principal "
        "contra un segundo período de facturación."
    )

    if "valid_df" not in st.session_state:
        st.warning(
            "⚠️ No hay datos cargados. Regresa a la **página principal** y carga un archivo."
        )
        if st.button("← Ir a la página principal"):
            st.switch_page("app.py")
        return

    valid_df_p1: pd.DataFrame = st.session_state["valid_df"]
    kpis_p1 = calculate_kpis(valid_df_p1)

    # ── Carga del segundo período ──────────────────────────────────────
    st.markdown("### 📂 Cargar Segundo Período")

    col_up, col_sample = st.columns([4, 1])
    with col_up:
        file2 = st.file_uploader(
            "Archivo del segundo período (CSV o JSON)",
            type=["csv", "json"],
            key="uploader_p2",
            label_visibility="collapsed",
        )
    with col_sample:
        if st.button("📂 Mismo ejemplo", use_container_width=True, key="sample_p2"):
            import os
            sample_path = os.path.join(os.path.dirname(__file__), "..", "data", "sample_cfdi.csv")
            if os.path.exists(sample_path):
                with open(sample_path, "rb") as f:
                    buf = io.BytesIO(f.read())
                    buf.name = "sample_cfdi.csv"
                st.session_state["file2_buf"] = buf

    if file2 is None and "file2_buf" not in st.session_state:
        st.info(
            "💡 Carga un segundo archivo para ver la comparativa. "
            "Puedes usar el botón **Mismo ejemplo** para comparar el mismo dataset consigo mismo (demo)."
        )
        return

    if file2 is not None:
        valid_df_p2, _ = validate_invoices(load_invoices(file2))
        st.session_state["valid_df_p2"] = valid_df_p2
        period_label_2 = getattr(file2, "name", "Período 2")
    elif "file2_buf" in st.session_state:
        buf = st.session_state["file2_buf"]
        buf.seek(0)
        valid_df_p2, _ = validate_invoices(load_invoices(buf))
        period_label_2 = "sample_cfdi.csv (demo)"
    else:
        return

    kpis_p2 = calculate_kpis(valid_df_p2)
    comparison = compare_periods(valid_df_p1, valid_df_p2)

    # ── Etiquetas de período ───────────────────────────────────────────
    st.divider()
    lbl1 = st.session_state.get("period_label_1", "Período 1")
    lbl2 = period_label_2

    p_col1, p_col2 = st.columns(2)
    p_col1.markdown(f"**🔵 {lbl1}**")
    p_col2.markdown(f"**🟣 {lbl2}**")

    # ── KPIs delta ────────────────────────────────────────────────────
    st.markdown("### 📊 Variación de Indicadores Clave")
    k1, k2, k3, k4, k5 = st.columns(5)
    delta_cols = {
        "ingresos":      ("💰 Ingresos", True,  k1),
        "gastos":        ("💸 Gastos",   True,  k2),
        "iva_neto":      ("📋 IVA Neto", True,  k3),
        "balance":       ("📈 Balance",  True,  k4),
        "total_facturas":("📄 Facturas", False, k5),
    }
    for key, (label, is_curr, col) in delta_cols.items():
        d = comparison[key]
        with col:
            render_kpi_delta(label, d["periodo_1"], d["periodo_2"], d["delta"], d["pct_cambio"], is_curr)

    st.divider()

    # ── Gráfica comparativa ────────────────────────────────────────────
    st.markdown("### 📅 Flujo Mensual — Comparativa")
    render_comparison_chart(valid_df_p1, valid_df_p2, lbl1, lbl2)

    st.divider()

    # ── RFC nuevos / perdidos ──────────────────────────────────────────
    st.markdown("### 🔁 Movimiento de Clientes (RFC Receptor)")
    rfc_col1, rfc_col2 = st.columns(2)

    with rfc_col1:
        nuevos = comparison.get("rfcs_nuevos", [])
        st.markdown(f"**✅ RFC Nuevos en {lbl2}** — {len(nuevos)}")
        if nuevos:
            st.dataframe(pd.DataFrame({"RFC": nuevos}), hide_index=True, use_container_width=True)
        else:
            st.caption("Sin RFC nuevos respecto al período anterior.")

    with rfc_col2:
        perdidos = comparison.get("rfcs_perdidos", [])
        st.markdown(f"**❌ RFC Perdidos vs {lbl1}** — {len(perdidos)}")
        if perdidos:
            st.dataframe(pd.DataFrame({"RFC": perdidos}), hide_index=True, use_container_width=True)
        else:
            st.caption("No se perdió ningún RFC respecto al período anterior.")

    # ── Tabla lado a lado ─────────────────────────────────────────────
    st.divider()
    st.markdown("### 📋 Resumen Numérico Completo")
    rows = []
    for key, (label, is_curr, _) in delta_cols.items():
        d = comparison[key]
        rows.append({
            "Indicador": label,
            lbl1: fmt(d["periodo_1"]) if is_curr else int(d["periodo_1"]),
            lbl2: fmt(d["periodo_2"]) if is_curr else int(d["periodo_2"]),
            "Delta": fmt(d["delta"]) if is_curr else int(d["delta"]),
            "Cambio %": pct_arrow(d["pct_cambio"]),
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)


main()
