from collections.abc import Sequence

PASTEL_RED = "#FFB3B3"
PASTEL_GREEN = "#B3FFB3"
PASTEL_BLUE = "#AFCBFF"
PASTEL_ORANGE = "#FFCC99"
PASTEL_GREY = "#CBD5E1"
PASTEL_LAVENDER = "#D6C5FF"
PASTEL_YELLOW = "#FFF3B0"
PASTEL_TEAL = "#A8E6CF"

# Frozen anchors: 2025 stays pastel blue and the latest year stays pastel
# amber/orange. Intermediate years pull from the palette starting with green.
MID_YEAR_PALETTE: list[str] = [
    PASTEL_GREEN,
    PASTEL_LAVENDER,
    PASTEL_GREY,
    PASTEL_YELLOW,
    PASTEL_TEAL,
]

# Vibrant, alternating cool/warm categorical colors ordered so the largest
# slices get the highest-contrast colors first. "Others" is reserved separately.
DONUT_PALETTE: list[str] = [
    "#60A5FA",  # Sky Blue
    "#FB923C",  # Warm Orange
    "#4ADE80",  # Emerald Green
    "#F472B6",  # Rose Pink
    "#FACC15",  # Golden Amber
    "#A78BFA",  # Violet
    "#2DD4BF",  # Teal
    "#F87171",  # Coral Red
]

# Muted slate grey reserved strictly for the "Others" bucket.
DONUT_OTHERS_COLOR = "#94A3B8"

# Shared neutral / UI colors (readable on both dark and light themes).
MUTED_TEXT_COLOR = "#888888"
SUBTITLE_COLOR = MUTED_TEXT_COLOR
DONUT_CENTER_SUBTITLE_COLOR = MUTED_TEXT_COLOR

# KPI summary card colors.
KPI_DELTA_UP_COLOR = "#ef4444"
KPI_DELTA_DOWN_COLOR = "#21c55d"
KPI_DELTA_UP_BG = "rgba(239, 68, 68, 0.15)"
KPI_DELTA_DOWN_BG = "rgba(33, 197, 93, 0.15)"
KPI_DIVIDER_COLOR = "rgba(128, 128, 128, 0.25)"

# Run chase chart colors.
RUN_CHASE_GRID_COLOR = "rgba(128, 128, 128, 0.15)"
RUN_CHASE_CURSOR_COLOR = "rgba(128, 128, 128, 0.35)"

# Scatter / box plot colors.
SCATTER_GRID_COLOR = "rgba(128, 128, 128, 0.18)"
SCATTER_MONTH_BAND_COLOR = MUTED_TEXT_COLOR
SCATTER_BOX_MEDIAN_COLOR = "rgba(17, 24, 39, 0.8)"
SCATTER_MEDIAN_HALO_COLOR = "#111827"


def get_year_color_map(
    years: Sequence[str | int],
    fallback_palette: Sequence[str] | None = None,
) -> dict[str, str]:
    """Returns a consistent {year_str: hex_color} mapping for the given years."""
    if not years:
        return {}

    sorted_years = sorted({str(y) for y in years}, key=int)
    latest_year = sorted_years[-1]
    palette = list(fallback_palette) if fallback_palette else MID_YEAR_PALETTE

    color_map: dict[str, str] = {}
    mid_idx = 0
    for y_str in sorted_years:
        if y_str == "2025":
            color_map[y_str] = PASTEL_BLUE
        elif y_str == latest_year:
            color_map[y_str] = PASTEL_ORANGE
        else:
            color_map[y_str] = palette[mid_idx % len(palette)]
            mid_idx += 1
    return color_map


def get_year_colors(
    years: Sequence[str | int],
    fallback_palette: Sequence[str] | None = None,
) -> list[str]:
    """Returns hex colors aligned with the order of `years`."""
    color_map = get_year_color_map(years, fallback_palette=fallback_palette)
    return [color_map[str(y)] for y in years]
