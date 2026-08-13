# 📊 Statix

**Motor Visual de Auditoría y Analítica Fiscal**

Statix transforma archivos crudos de facturación CFDI (CSV / JSON) en tableros de control interactivos y reportes ejecutivos exportables, con un stack 100% Python.

---

## 📑 Tabla de Contenidos

- [Descripción](#-descripción)
- [Stack Tecnológico](#-stack-tecnológico)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Instalación](#-instalación)
- [Uso](#-uso)
- [Formato de Datos Esperado](#-formato-de-datos-esperado)
- [Hoja de Ruta](#-hoja-de-ruta)
- [Pruebas](#-pruebas)

---

## 📌 Descripción

Statix automatiza la detección de discrepancias impositivas, calcula KPIs financieros y ofrece una interfaz gráfica de auditoría sin necesidad de servidores ni licencias costosas.

## 🛠️ Stack Tecnológico

| Componente | Tecnología | Propósito |
|---|---|---|
| Interfaz de Usuario | [Streamlit](https://streamlit.io/) | App web interactiva, dark theme |
| Motor de Datos | [Pandas](https://pandas.pydata.org/) | Manipulación y filtrado de registros |
| Gráficas | [Plotly](https://plotly.com/python/) | Visualizaciones interactivas |
| Precisión Financiera | `decimal` (stdlib) | Aritmética exacta para auditoría fiscal |
| Motor de Reportes | [Jinja2](https://jinja.palletsprojects.com/) | Exportación HTML y Markdown |

## 🗂️ Estructura del Proyecto

```
statix/
├── app.py                          # Punto de entrada Streamlit (Fases 1–3)
├── requirements.txt
├── pytest.ini
├── src/
│   ├── reader.py                    # Fase 1 — Carga, sanitización y validación RFC
│   ├── analyzer.py                  # Fase 2 — KPIs, gráficas, anomalías, razón circulante
│   └── writer.py                    # Fase 3 — Exportación HTML/Markdown
├── templates/
│   ├── report_template.html         # Reporte "Classic Elegant" (dark theme)
│   └── report_template.md
├── data/
│   └── sample_cfdi.csv              # 31 facturas de demostración (CFDI realistas)
├── tests/
│   ├── test_reader.py               # 10 pruebas
│   ├── test_analyzer.py             # 10 pruebas
│   └── test_writer.py               # 4 pruebas
└── .streamlit/
    └── config.toml                  # Tema visual
```

## ⚙️ Instalación

```bash
git clone https://github.com/<tu-usuario>/statix.git
cd statix

python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

## ▶️ Uso

```bash
streamlit run app.py
```

Abre el navegador en `http://localhost:8501`.

- Arrastra tu archivo `.csv` o `.json` de facturación CFDI, o
- Pulsa **Cargar ejemplo** para explorar el tablero con datos de demostración.

## 📋 Formato de Datos Esperado

Columnas mínimas requeridas:

| Columna | Tipo | Descripción |
|---|---|---|
| `uuid` | str | Folio Fiscal del CFDI (UUID) |
| `fecha` | date | Fecha de emisión (`YYYY-MM-DD`) |
| `rfc_emisor` | str | RFC del emisor (12–13 chars, regex SAT) |
| `rfc_receptor` | str | RFC del receptor |
| `subtotal` | float | Monto base antes de impuestos |
| `iva` | float | IVA trasladado |
| `retenciones` | float | Retenciones aplicadas |
| `total` | float | `Subtotal + IVA - Retenciones` |
| `tipo_comprobante` | str | `Ingreso` o `Egreso` |

### Validaciones automáticas

- **Ecuación fiscal:** `Total = Subtotal + IVA - Retenciones`
- **RFC:** estructura legal según patrón del SAT (persona física y moral)
- **UUID:** presencia obligatoria del Folio Fiscal
- **Anomalías:** UUID duplicados y picos de gasto por z-score (σ > 2.5)

## 🗺️ Hoja de Ruta

- [x] **Fase 1 — MVP Visual:** Carga de archivos, sanitización y filtro de integridad.
- [x] **Fase 2 — Tablero de Auditoría:** KPIs, gráfica mensual, top clientes, razón circulante, detección de anomalías.
- [x] **Fase 3 — Exportación Ejecutiva:** Reportes HTML (Classic Elegant) y Markdown descargables.

## 🧪 Pruebas

```bash
pytest
```

La suite cubre Reader, Analyzer y Writer con 24+ pruebas unitarias.

## 📄 Licencia

MIT License — Consulta el archivo [LICENSE](./LICENSE).
