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

# Number of most recent years of data to display across the dashboard
# (including the donut chart's year multi-select options and defaults).
# WARNING: Increasing N_YEARS above 3 may clutter legends, make bars/lanes
# cramped, or break spacing in YoY and Scatter/Box plots.
N_YEARS: int = 3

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

# Muted secondary text color readable on both dark and light themes.
DONUT_CENTER_SUBTITLE_COLOR: str = "#888888"
