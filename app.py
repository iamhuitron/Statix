"""
Statix — Motor Visual de Auditoría y Analítica Fiscal
Punto de entrada principal de la aplicación Streamlit.
"""

from __future__ import annotations

import io
import os

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analyzer import (
    calculate_kpis,
    detect_anomalies,
    monthly_breakdown,
    razon_circulante,
    top_clients,
)
from src.reader import load_invoices, validate_invoices
from src.exporter import export_excel
from src.writer import render_html_report, render_markdown_report

# ── Configuración de página ────────────────────────────────────────────────────
st.set_page_config(
    page_title="Statix · Auditoría Fiscal",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

SAMPLE_PATH = os.path.join(os.path.dirname(__file__), "data", "sample_cfdi.csv")

# ── Estilos extra ──────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    [data-testid="metric-container"] {
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 1rem 1.2rem;
    }
    [data-testid="metric-container"] label { color: #94a3b8 !important; }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        color: #f1f5f9 !important; font-size: 1.6rem !important;
    }
    div.stTabs [data-baseweb="tab-list"] { gap: 8px; }
    div.stTabs [data-baseweb="tab"] {
        border-radius: 6px 6px 0 0;
        padding: 6px 20px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ── Helpers ────────────────────────────────────────────────────────────────────

def apply_filters(
    df: pd.DataFrame,
    date_range: tuple,
    rfc_filter: list[str],
    tipo_filter: list[str],
) -> pd.DataFrame:
    """Aplica los filtros del sidebar sobre el DataFrame de facturas válidas."""
    work = df.copy()
    work["_fecha_dt"] = pd.to_datetime(work["fecha"], errors="coerce")

    if len(date_range) == 2:
        start, end = date_range
        work = work[
            (work["_fecha_dt"].dt.date >= start)
            & (work["_fecha_dt"].dt.date <= end)
        ]

    if rfc_filter:
        work = work[work["rfc_receptor"].isin(rfc_filter)]

    if tipo_filter:
        work = work[
            work["tipo_comprobante"].str.strip().str.lower().isin(
                [t.lower() for t in tipo_filter]
            )
        ]

    return work.drop(columns=["_fecha_dt"], errors="ignore").reset_index(drop=True)


def load_file(file_obj) -> tuple[pd.DataFrame, pd.DataFrame]:
    df_raw = load_invoices(file_obj)
    return validate_invoices(df_raw)


def fmt(amount: float) -> str:
    return f"${amount:,.2f}"


# ── Sidebar ────────────────────────────────────────────────────────────────────

def render_sidebar(valid_df: pd.DataFrame | None) -> tuple:
    with st.sidebar:
        st.markdown("## 📊 Statix")
        st.caption("Motor de Auditoría Fiscal")
        st.divider()

        if valid_df is None or valid_df.empty:
            st.info("Carga un archivo para activar los filtros.")
            return (), [], []

        st.markdown("### 🔍 Filtros")

        # Rango de fechas
        fechas = pd.to_datetime(valid_df["fecha"], errors="coerce").dropna()
        min_d = fechas.min().date()
        max_d = fechas.max().date()
        date_range = st.date_input(
            "Periodo",
            value=(min_d, max_d),
            min_value=min_d,
            max_value=max_d,
        )

        # RFC receptor
        rfc_options = sorted(valid_df["rfc_receptor"].dropna().unique())
        rfc_filter = st.multiselect(
            "RFC Receptor",
            options=rfc_options,
            placeholder="Todos",
        )

        # Tipo de comprobante
        tipo_options = sorted(
            valid_df["tipo_comprobante"].astype(str).str.capitalize().unique()
        )
        tipo_filter = st.multiselect(
            "Tipo de Comprobante",
            options=tipo_options,
            default=tipo_options,
        )

        st.divider()
        st.caption(f"{len(valid_df)} facturas válidas cargadas")

        return date_range, rfc_filter, tipo_filter


# ── Tabs ───────────────────────────────────────────────────────────────────────

def tab_resumen(filtered_df: pd.DataFrame, kpis: dict, anomalies: pd.DataFrame) -> None:
    # ── KPIs ──────────────────────────────────────────────────────────────
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("💰 Ingresos", fmt(kpis["ingresos"]))
    k2.metric("💸 Gastos", fmt(kpis["gastos"]))

    iva_delta = "⚠️ Por pagar" if kpis["iva_neto"] > 0 else "✅ Saldo a favor"
    k3.metric("📋 IVA Neto", fmt(kpis["iva_neto"]), delta=iva_delta)

    balance_delta = "superávit" if kpis["balance"] >= 0 else "déficit"
    k4.metric(
        "📈 Balance",
        fmt(kpis["balance"]),
        delta=balance_delta,
        delta_color="normal" if kpis["balance"] >= 0 else "inverse",
    )

    st.divider()

    # ── Gráficas ──────────────────────────────────────────────────────────
    col_a, col_b = st.columns([3, 2])

    with col_a:
        st.markdown("#### Flujo Mensual")
        monthly = monthly_breakdown(filtered_df)
        if not monthly.empty:
            fig = px.bar(
                monthly,
                x="mes",
                y="monto",
                color="tipo_comprobante",
                barmode="group",
                color_discrete_map={"Ingreso": "#0ea5e9", "Egreso": "#f43f5e"},
                labels={"mes": "Mes", "monto": "Monto (MXN)", "tipo_comprobante": "Tipo"},
            )
            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#cbd5e1",
                legend_title_text="",
                margin=dict(t=10, b=10),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Sin datos para la gráfica mensual en el periodo seleccionado.")

    with col_b:
        st.markdown("#### Top 5 Receptores")
        top = top_clients(filtered_df, col="rfc_receptor", n=5)
        if not top.empty:
            fig2 = px.pie(
                top,
                values="Total",
                names="RFC",
                color_discrete_sequence=px.colors.sequential.Blues_r,
                hole=0.4,
            )
            fig2.update_traces(textposition="inside", textinfo="percent+label")
            fig2.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#cbd5e1",
                showlegend=False,
                margin=dict(t=10, b=10),
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("Sin datos de clientes en el periodo.")

    # ── Razón Circulante ─────────────────────────────────────────────────
    st.divider()
    with st.expander("📐 Calculadora de Razón Circulante"):
        st.caption(
            "Determina la liquidez inmediata de la entidad auditada. "
            "Ingresa los valores del balance general del periodo."
        )
        rc1, rc2 = st.columns(2)
        activo = rc1.number_input(
            "Activo Circulante ($)", min_value=0.0, step=10_000.0, format="%.2f"
        )
        pasivo = rc2.number_input(
            "Pasivo Circulante ($)", min_value=0.01, step=10_000.0, format="%.2f", value=1.0
        )
        rc = razon_circulante(activo, pasivo)
        if rc is not None:
            if rc >= 2.0:
                st.success(f"✅ Razón Circulante: **{rc:.2f}** — Liquidez sólida (≥ 2.0)")
            elif rc >= 1.0:
                st.warning(f"⚠️ Razón Circulante: **{rc:.2f}** — Liquidez ajustada (1.0 – 1.99)")
            else:
                st.error(f"🚨 Razón Circulante: **{rc:.2f}** — Riesgo de insolvencia (< 1.0)")


def tab_facturas(valid_df: pd.DataFrame, invalid_df: pd.DataFrame) -> None:
    c1, c2 = st.columns([1, 1])
    c1.markdown(f"### 🟢 Facturas Válidas — {len(valid_df)}")
    c2.markdown(f"### 🔴 Alertas de Integridad — {len(invalid_df)}")

    col_cfg = {
        "total": st.column_config.NumberColumn("Total", format="$%.2f"),
        "subtotal": st.column_config.NumberColumn("Subtotal", format="$%.2f"),
        "iva": st.column_config.NumberColumn("IVA", format="$%.2f"),
        "retenciones": st.column_config.NumberColumn("Retenciones", format="$%.2f"),
    }

    with c1:
        if not valid_df.empty:
            st.dataframe(
                valid_df,
                use_container_width=True,
                column_config=col_cfg,
                height=420,
            )
        else:
            st.info("No hay facturas válidas en el periodo seleccionado.")

    with c2:
        if not invalid_df.empty:
            err_cfg = {**col_cfg, "_errores": st.column_config.TextColumn("Errores detectados")}
            st.dataframe(
                invalid_df,
                use_container_width=True,
                column_config=err_cfg,
                height=420,
            )
        else:
            st.success("No se detectaron registros con errores.")


def tab_anomalias(anomalies: pd.DataFrame) -> None:
    if anomalies.empty:
        st.success("✅ No se detectaron anomalías en las facturas válidas del periodo.")
        return

    st.warning(
        f"Se encontraron **{len(anomalies)}** registros con focos rojos "
        "en el periodo seleccionado."
    )

    tipo_col = st.column_config.TextColumn("Tipo de Anomalía", width="medium")
    total_col = st.column_config.NumberColumn("Total", format="$%.2f")

    st.dataframe(
        anomalies,
        use_container_width=True,
        column_config={"tipo_anomalia": tipo_col, "total": total_col},
        height=380,
    )

    # Resumen de tipos
    st.markdown("#### Resumen por Tipo")
    resumen = (
        anomalies.groupby("tipo_anomalia")
        .size()
        .reset_index(name="Cantidad")
        .rename(columns={"tipo_anomalia": "Tipo de Anomalía"})
    )
    st.dataframe(resumen, use_container_width=True, hide_index=True)


def tab_exportar(
    kpis: dict,
    valid_df: pd.DataFrame,
    invalid_df: pd.DataFrame,
    anomalies: pd.DataFrame,
) -> None:
    st.markdown("Descarga el reporte de auditoría en el formato que necesites.")

    html_col, md_col, xl_col = st.columns(3)

    with html_col:
        st.markdown("#### 🌐 Reporte HTML")
        st.caption(
            "Página web autocontenida, responsiva y estilizada. "
            "Ideal para enviar a clientes o directivos por correo."
        )
        html_bytes = render_html_report(kpis, valid_df, invalid_df, anomalies).encode()
        st.download_button(
            "⬇️ Descargar reporte.html",
            data=html_bytes,
            file_name="statix_reporte.html",
            mime="text/html",
            use_container_width=True,
        )

    with md_col:
        st.markdown("#### 📝 Reporte Markdown")
        st.caption(
            "Archivo de texto plano con tablas formateadas. "
            "Listo para documentar en Notion o minutas de trabajo."
        )
        md_bytes = render_markdown_report(kpis, valid_df, invalid_df, anomalies).encode()
        st.download_button(
            "⬇️ Descargar reporte.md",
            data=md_bytes,
            file_name="statix_reporte.md",
            mime="text/markdown",
            use_container_width=True,
        )

    with xl_col:
        st.markdown("#### 📊 Workbook Excel")
        st.caption(
            "Archivo .xlsx con 4 hojas formateadas: Resumen, Facturas, "
            "Alertas y Anomalías. Listo para compartir con contadores."
        )
        xl_bytes = export_excel(kpis, valid_df, invalid_df, anomalies)
        st.download_button(
            "⬇️ Descargar reporte.xlsx",
            data=xl_bytes,
            file_name="statix_reporte.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

    st.divider()
    st.markdown("#### Vista previa del reporte HTML")
    with st.expander("Mostrar HTML"):
        html_str = render_html_report(kpis, valid_df, invalid_df, anomalies)
        st.html(html_str)


# ── Main ───────────────────────────────────────────────────────────────────────

def main() -> None:
    st.markdown("## 📊 Statix — Motor de Auditoría Fiscal")
    st.caption("Carga un archivo de facturación CFDI para iniciar el análisis.")

    # ── Carga de archivos ──────────────────────────────────────────────────
    up_col, sample_col = st.columns([4, 1])

    with up_col:
        uploaded_file = st.file_uploader(
            "Arrastra tu archivo de facturación (CSV o JSON)",
            type=["csv", "json"],
            label_visibility="collapsed",
        )

    with sample_col:
        use_sample = st.button("📂 Cargar ejemplo", use_container_width=True)

    # ── Determinar fuente de datos ─────────────────────────────────────────
    if use_sample and os.path.exists(SAMPLE_PATH):
        with open(SAMPLE_PATH, "rb") as f:
            raw = f.read()
        sample_io = io.BytesIO(raw)
        sample_io.name = "sample_cfdi.csv"
        valid_df, invalid_df = load_file(sample_io)
        st.session_state["valid_df"] = valid_df
        st.session_state["invalid_df"] = invalid_df
    elif uploaded_file is not None:
        valid_df, invalid_df = load_file(uploaded_file)
        st.session_state["valid_df"] = valid_df
        st.session_state["invalid_df"] = invalid_df

    if "valid_df" not in st.session_state:
        st.info(
            "💡 Sin datos cargados. Arrastra un archivo CSV/JSON o usa el botón "
            "**Cargar ejemplo** para explorar el tablero con datos de demostración."
        )
        return

    valid_df: pd.DataFrame = st.session_state["valid_df"]
    invalid_df: pd.DataFrame = st.session_state["invalid_df"]

    # ── Sidebar con filtros ────────────────────────────────────────────────
    date_range, rfc_filter, tipo_filter = render_sidebar(valid_df)

    # ── Aplicar filtros ────────────────────────────────────────────────────
    filtered_df = apply_filters(valid_df, date_range, rfc_filter, tipo_filter)
    kpis = calculate_kpis(filtered_df)
    anomalies = detect_anomalies(filtered_df)

    # ── Tabs principales ───────────────────────────────────────────────────
    tabs = st.tabs(["📊 Resumen", "📄 Facturas", "⚠️ Anomalías", "⬇️ Exportar"])

    with tabs[0]:
        tab_resumen(filtered_df, kpis, anomalies)

    with tabs[1]:
        tab_facturas(filtered_df, invalid_df)

    with tabs[2]:
        tab_anomalias(anomalies)

    with tabs[3]:
        tab_exportar(kpis, filtered_df, invalid_df, anomalies)


if __name__ == "__main__":
    main()
