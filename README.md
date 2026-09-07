# Cashew BI 📊

An interactive personal finance dashboard and business intelligence tool built with [Streamlit](https://streamlit.io/) and [Altair](https://altair-viz.github.io/), tailored for analyzing income, expenses, and cash flow exported from the [Cashew](https://github.com/jameskokoska/Cashew) expense tracker app.

---

## 🌟 Features

- **Executive Spending KPIs**:
  - **Actual Spend (YTD)**: Total expenses incurred year-to-date up to the latest recorded transaction.
  - **Daily Burn Rate**: Average daily expenditure compared year-over-year with automatic percentage difference badges ($\uparrow$ / $\downarrow$).
  - **Projected Full Year Spend**: Annual expense forecast calculated using run-rate pacing against previous year's total.
- **Visual Cash Flow Analytics**:
  - **Monthly Cash Flow**: Bi-directional bar chart contrasting monthly income against expenses over time.
  - **Year-over-Year (YoY) Income Comparison**: Clustered bar charts breaking down monthly earnings across multiple years.
- **Fast & Cached Data Pipeline**:
  - Uses `@st.cache_data` for quick data ingestion and instant page reloads.
  - Automatic column normalization and date parsing.
- **Custom Aesthetic**:
  - Clean UI with subtle borders and custom pastel palette (Pastel Red, Green, and Blue).
  - Responsive container sizing and sticky status bar displaying latest data synchronization date.

---

## 📁 Project Structure

```text
Cashew BI/
├── app.py                  # Main Streamlit application entrypoint
├── config/
│   └── colors.py           # Color constants and pastel themes
├── data/                   # Data directory for exported Cashew CSVs
│   └── data.csv            # Default dataset file
├── plots/
│   ├── __init__.py         # Plots package exports
│   ├── bidirectional.py    # Monthly Cash Flow bidirectional bar chart
│   └── yoy_plots.py        # Year-over-Year comparison bar charts
├── utils/
│   ├── helper.py           # Data transformations, pivots, and metric math
│   ├── loader.py           # CSV ingestion, normalization, and caching
│   └── metrics.py          # Custom HTML/CSS styled KPI metric cards
├── todo.md                 # Project backlog and planned enhancements
└── README.md               # Project documentation
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+ (tested on Python 3.13)
- [Git](https://git-scm.com/)

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/martinetmayank/cashew_dashboard.git
   cd cashew_dashboard
   ```

2. **Create and activate a virtual environment**:
   - **macOS / Linux**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```
   - **Windows (PowerShell)**:
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```

3. **Install dependencies**:
   ```bash
   pip install streamlit pandas altair
   ```

---

## 💻 Usage

1. **Run the Streamlit application**:
   ```bash
   streamlit run app.py
   ```

2. **Upload your data**:
   Open `http://localhost:8501` in your browser. Use the **Upload Data (CSV)** section to upload your Cashew export CSV.

3. **Explore your finances**:
   The dashboard immediately calculates and populates your spending summary, cash flow, and YoY income analytics.

---

## 📊 Expected Data Schema

The data loader expects standard CSV exports from Cashew containing the following columns:

| Column | Type | Description |
| :--- | :--- | :--- |
| `Account` | `string` | Payment account (e.g., Bank, Credit Card, UPI) |
| `Amount` | `float` | Transaction value |
| `Title` | `string` | Transaction title or payee |
| `Date` | `datetime` | Timestamp of transaction |
| `Income` | `boolean` | `true` for income, `false` for expense |
| `Category Name` | `string` | Primary transaction category |
| `Subcategory Name` | `string` | Transaction subcategory |

---

## 🗺️ Roadmap

- [x] In-app file uploader to dynamically load CSV exports without hardcoded files.
- [ ] SQLite (`.sql`/`.db`) database export import support.
- [ ] Category-wise and account-wise expense breakdown charts.
- [ ] Consolidated single-card executive summary banner option.
- [ ] Multi-currency support and budget variance tracking.

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

