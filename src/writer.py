"""
Módulo Writer — Fase 3: Motor de exportación ejecutiva.

Renderiza los resultados de la auditoría en reportes portátiles
HTML (Classic Elegant) y Markdown usando plantillas Jinja2.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
from jinja2 import Environment, FileSystemLoader, select_autoescape

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"

_env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=select_autoescape(["html"]),
)


def _build_context(
    kpis: dict,
    valid_df: pd.DataFrame,
    invalid_df: pd.DataFrame,
    anomalies: pd.DataFrame,
) -> dict:
    return {
        "kpis": kpis,
        "valid_invoices": valid_df.to_dict(orient="records"),
        "invalid_invoices": invalid_df.to_dict(orient="records"),
        "anomalies": anomalies.to_dict(orient="records") if not anomalies.empty else [],
        "generated_at": datetime.now().strftime("%d/%m/%Y %H:%M"),
    }


def render_html_report(
    kpis: dict,
    valid_df: pd.DataFrame,
    invalid_df: pd.DataFrame,
    anomalies: pd.DataFrame,
) -> str:
    """Genera el reporte HTML autocontenido 'Classic Elegant'."""
    template = _env.get_template("report_template.html")
    return template.render(**_build_context(kpis, valid_df, invalid_df, anomalies))


def render_markdown_report(
    kpis: dict,
    valid_df: pd.DataFrame,
    invalid_df: pd.DataFrame,
    anomalies: pd.DataFrame,
) -> str:
    """Genera el reporte en Markdown para Notion o minutas de trabajo."""
    # Desactivar autoescaping para Markdown
    md_env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))
    template = md_env.get_template("report_template.md")
    return template.render(**_build_context(kpis, valid_df, invalid_df, anomalies))
