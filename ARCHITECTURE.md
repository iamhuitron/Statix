# 🏛️ Statix Architecture & System Topology

Municipal fiscal audit analytics and automated invoice reconciliation engine. Built with Python 3.12, Streamlit, Pandas, OpenPyXL, and Jinja2, designed to bridge the gap between municipal government ledger books, bank statements, and SAT CFDI electronic invoices.

---

## 1. Technology Stack

| Layer | Technology | Details |
| :--- | :--- | :--- |
| **Runtime & Core** | Python 3.12+ | Vectorized tabular computing and strict fiscal validation |
| **Interactive UI** | Streamlit | Multi-page analytical dashboard with real-time KPI rendering |
| **Data Engine** | `pandas` & `numpy` | High-speed tabular aggregation, anomaly detection, multi-period deltas |
| **Validation Engine** | Regex & Anexo 20 rules | Strict RFC validation (Moral/Física), duplicate UUIDs, tax math check |
| **Reporting & Export** | `openpyxl` & `jinja2` | Formatted multi-tab Excel workbooks, executive HTML & Markdown summaries |
| **Test Suite** | `pytest` | 42 unit and integration tests covering fiscal anomalies and report generation |

---

## 2. System Topology & Component Graph

```mermaid
flowchart TD
    subgraph DataInputs["Ingestion Layer"]
        CSV["CFDI Invoices Dataset (CSV / XML Exports)"]
        Periods["Comparative Period Datasets (T1 vs T2)"]
    end

    subgraph CoreEngine["statix Core (src/)"]
        Reader["Fiscal Reader & Validator (src/reader.py)"]
        Analyzer["Analytical Engine & Anomaly Detector (src/analyzer.py)"]
        Exporter["Excel Workbook Builder (src/exporter.py)"]
        Writer["Executive Report Generator (src/writer.py)"]
    end

    subgraph Presentation["Presentation & Dashboard Layer"]
        App["Main Dashboard (app.py)"]
        Prov["Supplier Analytics (pages/1_proveedores.py)"]
        Comp["Period Comparison (pages/2_comparativa.py)"]
    end

    subgraph Deliverables["Audit Deliverables"]
        ExcelOut["Multi-Sheet Excel Audit (.xlsx)"]
        HTMLOut["Executive Compliance Report (.html)"]
    end

    CSV --> Reader
    Periods --> Reader
    Reader --> Analyzer
    Analyzer --> App
    Analyzer --> Prov
    Analyzer --> Comp
    Analyzer --> Exporter
    Analyzer --> Writer
    Exporter --> ExcelOut
    Writer --> HTMLOut
```

---

## 3. Audit & Data Lifecycle

```mermaid
sequenceDiagram
    autonumber
    actor Auditor as Municipal Auditor / Analyst
    participant UI as Streamlit Dashboard
    participant Reader as Fiscal Reader
    participant Analyzer as Analytical Engine
    participant Exporter as Excel / HTML Builder

    Auditor->>UI: Uploads invoice batch or CSV
    UI->>Reader: load_invoices()
    Reader->>Reader: Validate RFC format (Persona Moral / Física)
    Reader->>Reader: Check Anexo 20 math: |Subtotal + IVA - Total| < $0.01
    Reader->>Reader: Flag duplicate UUIDs or empty keys
    Reader-->>Analyzer: Clean validated DataFrame
    Analyzer->>Analyzer: Calculate Net VAT, Total Incomes vs Expenses
    Analyzer->>Analyzer: Flag atypical expenses (> 2 std devs from mean)
    Analyzer->>Analyzer: Compute liquidity & working capital ratios
    Analyzer-->>UI: Render interactive KPI metrics & charts
    Auditor->>UI: Clicks "Descargar Auditoría Excel"
    UI->>Exporter: export_audit_workbook()
    Exporter-->>Auditor: Formatted .xlsx with color-coded alerts
```

---

## 4. Directory Structure & Module Breakdown

```
statix/
├── src/                      # Core analytics and business logic
│   ├── reader.py             # CSV/CFDI parsing, RFC regex validation, Anexo 20 math checks
│   ├── analyzer.py           # Fiscal KPIs, anomaly detection, supplier metrics, ratios
│   ├── exporter.py           # Excel workbook generator with OpenPyXL (facturas, alertas, KPIs)
│   └── writer.py             # Executive reporting in HTML and Markdown via Jinja2
├── pages/                    # Multi-page Streamlit views
│   ├── 1_proveedores.py      # Supplier concentration, top-N spend, Pareto breakdown
│   └── 2_comparativa.py      # Period-over-period budget and revenue variance (T1 vs T2)
├── templates/                # Report generation templates
│   ├── report_template.html  # Self-contained printable executive report
│   └── report_template.md    # Markdown export for documentation
├── tests/                    # Comprehensive unit tests (42 tests, 100% pass)
│   ├── test_reader.py        # RFC regex, fiscal reconciliation, column assertions
│   ├── test_analyzer.py      # Net VAT, liquidity ratios, anomaly detection
│   ├── test_analyzer_extended.py # Provider stats and multi-period deltas
│   ├── test_exporter.py      # OpenPyXL binary integrity and alert tabs
│   └── test_writer.py        # HTML and Markdown templating tests
├── data/sample_cfdi.csv      # Canonical fiscal test dataset
├── app.py                    # Main Streamlit web application entrypoint
├── conftest.py               # Pytest shared fixtures
├── pytest.ini                # Pytest configuration
└── requirements.txt          # Python dependencies
```
