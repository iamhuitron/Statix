# 📊 Statix — Visual Fiscal Audit & Anomaly Detection Engine

<p align="left">
  <strong>Interactive CFDI Tax Reconciliation, Z-Score Outlier Detection & Multi-Sheet Excel Ledger Suite</strong><br>
  Engineered by <a href="https://github.com/iamhuitron"><strong>Ian Miguel Delgado Huitrón</strong></a> (<code>@iamhuitron</code>) · Co-Founder at <a href="https://github.com/Xaol-Studio"><strong>@Xaol-Studio</strong></a>
</p>

<p align="left">
  <a href="https://github.com/iamhuitron"><img src="https://img.shields.io/badge/AUTHOR-@iamhuitron-1D1A16?style=for-the-badge&logo=github&logoColor=D4B87A&labelColor=141210" alt="Author" /></a>
  <a href="https://github.com/Xaol-Studio"><img src="https://img.shields.io/badge/STUDIO-@Xaol--Studio-B89758?style=for-the-badge&logo=github&logoColor=FAF8F5&labelColor=141210" alt="Studio" /></a>
</p>

<p align="left">
  <img src="https://img.shields.io/badge/Python-3.12-1D1A16?style=flat-square&logo=python&logoColor=D4B87A&labelColor=141210" alt="Python" />
  <img src="https://img.shields.io/badge/Streamlit-1.42-1D1A16?style=flat-square&logo=streamlit&logoColor=D4B87A&labelColor=141210" alt="Streamlit" />
  <img src="https://img.shields.io/badge/Math-Exact_Decimal_&_Z--Score-611624?style=flat-square&labelColor=141210&logoColor=FAF8F5" alt="Math" />
  <img src="https://img.shields.io/badge/Tests-42_Passing-1B3B2B?style=flat-square&logo=pytest&logoColor=D4B87A&labelColor=141210" alt="Tests" />
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-1D1A16?style=flat-square&labelColor=141210&logoColor=D4B87A" alt="License" /></a>
</p>

Statix transforma archivos crudos de facturación CFDI (CSV / JSON) en tableros de control interactivos y reportes ejecutivos exportables, con un stack 100% Python.

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#141210', 'primaryTextColor': '#FAF8F5', 'primaryBorderColor': '#B89758', 'lineColor': '#B89758', 'secondaryColor': '#1D1A16', 'tertiaryColor': '#0D0C0A', 'mainBkg': '#141210', 'nodeBorder': '#B89758', 'clusterBkg': '#0D0C0A', 'clusterBorder': '#262420', 'titleColor': '#D4B87A', 'edgeLabelBackground': '#141210', 'fontFamily': 'JetBrains Mono, Plus Jakarta Sans, sans-serif' }}}%%
flowchart LR
    A["CFDI CSV / JSON Input"] --> B["Phase 1: Reader<br/>RFC Regex & Decimal Sanitization"]
    B --> C["Phase 2: Analyzer<br/>Tax Math · Z-Score (σ > 2.5) · KPIs"]
    C --> D["Phase 3: Exporter & Writer<br/>Multi-Tab .xlsx · Editorial HTML/MD"]
```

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
| Exportador XLSX | [openpyxl](https://openpyxl.readthedocs.io/) | Libros contables con formato y semáforos |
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
│   ├── exporter.py                  # Fase 3 — Exportación multipestaña a Microsoft Excel (.xlsx)
│   └── writer.py                    # Fase 3 — Exportación ejecutiva HTML y Markdown
├── templates/
│   ├── report_template.html         # Reporte "Classic Elegant" (dark theme)
│   └── report_template.md
├── data/
│   └── sample_cfdi.csv              # 31 facturas de demostración (CFDI realistas)
├── tests/
│   ├── test_reader.py               # 10 pruebas
│   ├── test_analyzer.py             # 12 pruebas
│   ├── test_analyzer_extended.py    # 8 pruebas
│   ├── test_exporter.py             # 8 pruebas
│   └── test_writer.py               # 4 pruebas
└── .streamlit/
    └── config.toml                  # Tema visual
```

## ⚙️ Instalación

```bash
git clone https://github.com/iamhuitron/statix.git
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
- [x] **Fase 3 — Exportación Ejecutiva:** Reportes HTML (Classic Elegant), Markdown y libros contables Excel multihoja (.xlsx) descargables.

## 🧪 Pruebas

```bash
pytest
```

La suite cubre Reader, Analyzer, Exporter (Openpyxl) y Writer con 42 pruebas unitarias automatizadas (100% de cobertura funcional).

## 📄 Licencia

MIT License — Consulta el archivo [LICENSE](./LICENSE).

