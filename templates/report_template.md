# 📊 Statix — Reporte de Auditoría Fiscal

> Generado el {{ generated_at }}

---

## Indicadores Clave del Periodo

| Indicador | Monto | Detalle |
|---|---:|---|
| 💰 Ingresos Totales | ${{ "%.2f"|format(kpis.ingresos) }} | {{ kpis.facturas_ingreso }} facturas |
| 💸 Gastos Totales | ${{ "%.2f"|format(kpis.gastos) }} | {{ kpis.facturas_egreso }} facturas |
| 📋 IVA Neto | ${{ "%.2f"|format(kpis.iva_neto) }} | {{ '⚠️ Por pagar' if kpis.iva_neto > 0 else '✅ Saldo a favor' }} |
| 📈 Balance | ${{ "%.2f"|format(kpis.balance) }} | {{ '↑ Superávit' if kpis.balance >= 0 else '↓ Déficit' }} |

---

## 🟢 Facturas Válidas ({{ valid_invoices|length }})

| UUID | Fecha | RFC Emisor | RFC Receptor | Tipo | Total |
|---|---|---|---|---|---:|
{% for inv in valid_invoices -%}
| `{{ inv.uuid }}` | {{ inv.fecha }} | `{{ inv.rfc_emisor }}` | `{{ inv.rfc_receptor }}` | {{ inv.tipo_comprobante }} | ${{ "%.2f"|format(inv.total) }} |
{% endfor %}

---

## 🔴 Alertas de Integridad ({{ invalid_invoices|length }})

{% if invalid_invoices %}
| UUID | Fecha | RFC Emisor | Total | Errores |
|---|---|---|---:|---|
{% for inv in invalid_invoices -%}
| `{{ inv.uuid }}` | {{ inv.fecha }} | `{{ inv.rfc_emisor }}` | ${{ "%.2f"|format(inv.total) }} | {{ inv._errores }} |
{% endfor %}
{% else %}
_No se detectaron alertas de integridad en el periodo._
{% endif %}

---

{% if anomalies %}
## ⚠️ Anomalías Detectadas ({{ anomalies|length }})

| Tipo | UUID | Fecha | RFC Emisor | Total |
|---|---|---|---|---:|
{% for a in anomalies -%}
| **{{ a.tipo_anomalia }}** | `{{ a.uuid }}` | {{ a.fecha }} | `{{ a.rfc_emisor }}` | ${{ "%.2f"|format(a.total) }} |
{% endfor %}

---
{% endif %}

_Reporte generado por Statix · Motor Visual de Auditoría y Analítica Fiscal_
