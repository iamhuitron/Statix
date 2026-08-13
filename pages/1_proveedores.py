"""
Statix — Página: Análisis de Proveedores y Clientes

Muestra estadísticas agregadas por RFC emisor y receptor,
con drill-down detallado por entidad seleccionada.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analyzer import monthly_breakdown, provider_stats

st.set_page_config(
    page_title="Statix · Proveedores",
    page_icon="🏢",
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
    </style>
    """,
    unsafe_allow_html=True,
)


def fmt(v: float) -> str:
    return f"${v:,.2f}"


def render_entity_tab(
    valid_df: pd.DataFrame,
    col: str,
    label: str,
) -> None:
    """Renderiza la pestaña de un tipo de entidad (emisor o receptor)."""

    stats = provider_stats(valid_df, col=col)

    if stats.empty:
        st.info(f"No hay datos de {label} en el periodo actual.")
        return

    # ── Métricas rápidas ──────────────────────────────────────────────
    m1, m2, m3 = st.columns(3)
    m1.metric(f"Total {label}s únicos", len(stats))
    m2.metric("Mayor volumen", fmt(stats["Total"].max()))
    m3.metric("Promedio por factura", fmt(stats["Promedio"].mean()))

    st.divider()

    # ── Gráfica + Tabla ───────────────────────────────────────────────
    chart_col, table_col = st.columns([2, 3])

    with chart_col:
        st.markdown(f"#### Top 10 {label}s por Volumen")
        top10 = stats.head(10)
        fig = px.bar(
            top10,
            x="Total",
            y="RFC",
            orientation="h",
            color="Total",
            color_continuous_scale="Blues",
            labels={"Total": "Total (MXN)", "RFC": label},
        )
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#cbd5e1",
            coloraxis_showscale=False,
            yaxis={"categoryorder": "total ascending"},
            margin=dict(t=10, b=10, l=10, r=10),
        )
        st.plotly_chart(fig, use_container_width=True)

    with table_col:
        st.markdown(f"#### Tabla de {label}s")
        st.dataframe(
            stats.rename(columns={
                "Facturas": "# Facturas",
                "Pct_Total": "% del Total",
                "Primera_Factura": "Primera",
                "Ultima_Factura": "Última",
            }),
            use_container_width=True,
            hide_index=True,
            column_config={
                "Total":     st.column_config.NumberColumn("Total", format="$%.2f"),
                "Promedio":  st.column_config.NumberColumn("Promedio", format="$%.2f"),
                "Minimo":    st.column_config.NumberColumn("Mínimo", format="$%.2f"),
                "Maximo":    st.column_config.NumberColumn("Máximo", format="$%.2f"),
                "% del Total": st.column_config.NumberColumn("% Total", format="%.1f%%"),
            },
            height=360,
        )

    # ── Drill-down ────────────────────────────────────────────────────
    st.divider()
    st.markdown(f"#### 🔍 Detalle por {label}")

    rfc_list = stats["RFC"].tolist()
    selected = st.selectbox(
        f"Selecciona un {label}",
        options=rfc_list,
        key=f"select_{col}",
    )

    if selected:
        rfc_df = valid_df[valid_df[col] == selected].copy()

        # KPIs del RFC seleccionado
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Facturas", len(rfc_df))
        k2.metric("Total acumulado", fmt(rfc_df["total"].sum()))
        k3.metric("Promedio por factura", fmt(rfc_df["total"].mean()))
        k4.metric("Máximo registrado", fmt(rfc_df["total"].max()))

        # Tendencia mensual del RFC seleccionado
        mb = monthly_breakdown(rfc_df)
        if not mb.empty:
            fig2 = px.line(
                mb,
                x="mes",
                y="monto",
                color="tipo_comprobante",
                markers=True,
                labels={"mes": "Mes", "monto": "Monto (MXN)", "tipo_comprobante": "Tipo"},
                color_discrete_map={"Ingreso": "#0ea5e9", "Egreso": "#f43f5e"},
            )
            fig2.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#cbd5e1",
                margin=dict(t=10, b=10),
            )
            st.plotly_chart(fig2, use_container_width=True)

        # Tabla de facturas del RFC
        st.dataframe(
            rfc_df.drop(columns=["_errores"], errors="ignore"),
            use_container_width=True,
            hide_index=True,
            column_config={
                "total":      st.column_config.NumberColumn("Total", format="$%.2f"),
                "subtotal":   st.column_config.NumberColumn("Subtotal", format="$%.2f"),
                "iva":        st.column_config.NumberColumn("IVA", format="$%.2f"),
                "retenciones": st.column_config.NumberColumn("Retenciones", format="$%.2f"),
            },
            height=300,
        )


# ── Main ───────────────────────────────────────────────────────────────────────

def main() -> None:
    st.markdown("## 🏢 Análisis de Proveedores y Clientes")
    st.caption("Estadísticas agregadas por RFC con drill-down por entidad.")

    if "valid_df" not in st.session_state:
        st.warning(
            "⚠️ No hay datos cargados. Regresa a la **página principal** y carga un archivo."
        )
        if st.button("← Ir a la página principal"):
            st.switch_page("app.py")
        return

    valid_df: pd.DataFrame = st.session_state["valid_df"]

    tab_emisor, tab_receptor = st.tabs(["📤 Por Proveedor (RFC Emisor)", "📥 Por Cliente (RFC Receptor)"])

    with tab_emisor:
        render_entity_tab(valid_df, col="rfc_emisor", label="Proveedor")

    with tab_receptor:
        render_entity_tab(valid_df, col="rfc_receptor", label="Cliente")


main()
