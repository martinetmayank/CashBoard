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
