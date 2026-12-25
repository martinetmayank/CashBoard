"""Centralized UI and chart configuration parameters.

Adjust these constants to tweak layout, legend density, number formatting,
and visual sizing without editing chart logic directly.
"""

from typing import Literal

# ---------------------------------------------------------------------------
# General Dashboard Settings
# ---------------------------------------------------------------------------

# Number formatting style used across ALL charts, tooltips, and KPI cards.
#   - "indian"        -> 1,23,456 grouping with k / L (Lakhs) / Cr (Crores)
#   - "international" -> 1,234,567 grouping with k / M / B
NUMBER_FORMAT: Literal["indian", "international"] = "indian"

# Currency symbol prepended to formatted amounts and currency axes.
CURRENCY_SYMBOL: str = "₹"

# Number of most recent years of data to display across the dashboard
# (including the donut chart's year multi-select options and defaults).
# WARNING: Increasing N_YEARS above 3 may clutter legends, make bars/lanes
# cramped, or break spacing in YoY and Scatter/Box plots.
N_YEARS: int = 3

# Shared month labels and ordering used across charts and data helpers.
MONTH_NAMES: dict[int, str] = {
    1: "Jan",
    2: "Feb",
    3: "Mar",
    4: "Apr",
    5: "May",
    6: "Jun",
    7: "Jul",
    8: "Aug",
    9: "Sep",
    10: "Oct",
    11: "Nov",
    12: "Dec",
}
MONTH_ORDER: list[str] = list(MONTH_NAMES.values())
MONTH_LABEL_EXPR: str = (
    "['','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']"
    "[datum.value]"
)

# ---------------------------------------------------------------------------
# Data Ingestion Settings
# ---------------------------------------------------------------------------

# Expected columns retained from Cashew CSV exports.
DATA_COLUMNS: list[str] = [
    "account",
    "amount",
    "title",
    "date",
    "income",
    "category_name",
    "subcategory_name",
]

# String values parsed as True when normalizing the `income` column.
TRUTHY_STRINGS: tuple[str, ...] = ("true", "1", "t", "yes")

# Optional transaction metadata fields shown in scatter/box hover tooltips.
OPTIONAL_META_COLS: list[tuple[str, str]] = [
    ("title", "Title"),
    ("category_name", "Category"),
    ("subcategory_name", "Subcategory"),
    ("account", "Account"),
]

# ---------------------------------------------------------------------------
# Layout & Spacing
# ---------------------------------------------------------------------------

PAGE_TITLE: str = "Cashew Dashboard"
CASHFLOW_DONUT_COL_RATIOS: list[float] = [3.2, 1.0]
DONUT_FILTER_COL_RATIOS: list[float] = [2.2, 1.0]
YOY_COL_RATIOS: list[int] = [1, 1]
DIST_TOGGLE_COL_RATIOS: list[int] = [5, 1]
SUMMARY_BOTTOM_PADDING: int = 30
FOOTER_SPACER_HEIGHT: int = 30

# Show an early-year volatility note on the KPI card when fewer than this many
# days have elapsed in the latest data year.
EARLY_YEAR_NOTE_DAYS: int = 30

# ---------------------------------------------------------------------------
# Chart Defaults
# ---------------------------------------------------------------------------

DEFAULT_CHART_HEIGHT: int = 450
SCATTER_CHART_HEIGHT: int = 500
RUN_CHASE_CURVE_TENSION: float = 0.75
RUN_CHASE_TENSION_INTERPOLATIONS: set[str] = {
    "cardinal",
    "cardinal-open",
    "cardinal-closed",
    "bundle",
}

# ---------------------------------------------------------------------------
# Category Breakup Donut Chart
# ---------------------------------------------------------------------------

# Number of columns used for the donut chart's bottom legend.
DONUT_LEGEND_COLUMNS: int = 3

# Append each category's percentage share next to its legend label
# (e.g., "Shopping (29%)").
DONUT_SHOW_LEGEND_PERCENT: bool = True

# Decimal places shown for percentages inside the legend labels.
# Hover tooltips always display 1 decimal place for precision.
DONUT_PERCENT_DECIMALS: int = 0

# Legend typography and spacing tuned to fit 3 columns in the ~24% side card.
DONUT_LEGEND_FONT_SIZE: float = 10.5
DONUT_LEGEND_SYMBOL_SIZE: int = 60
DONUT_LEGEND_LABEL_LIMIT: int = 98
DONUT_LEGEND_COLUMN_PADDING: int = 8
DONUT_LEGEND_ROW_PADDING: int = 5

# Maximum number of slices shown before aggregating remaining categories
# into "Others".
DONUT_MAX_SLICES: int = 8

# Ring geometry (outer diameter = DONUT_HEIGHT, hole = inner/outer ratio).
DONUT_INNER_RADIUS: int = 64
DONUT_OUTER_RADIUS: int = 98
DONUT_PAD_ANGLE: float = 0.022
DONUT_CORNER_RADIUS: int = 3

# Rendered donut ring diameter (in pixels) so the donut card stays compact
# and never grows taller than the Monthly Cash Flow card.
DONUT_HEIGHT: int = 215
