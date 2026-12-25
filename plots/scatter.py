import math
from typing import Literal

import altair as alt
import numpy as np
import pandas as pd

from config.colors import PASTEL_BLUE, PASTEL_GREEN

MONTH_NAMES = {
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
MONTH_LABEL_EXPR = (
    "['','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']"
    "[datum.value]"
)
RUPEE_TICK_EXPR = (
    "datum.value >= 1000000 ? '₹' + (datum.value / 1000000) + 'M' "
    ": datum.value >= 1000 ? '₹' + (datum.value / 1000) + 'k' "
    ": '₹' + datum.value"
)
OPTIONAL_META_COLS: list[tuple[str, str]] = [
    ("title", "Title"),
    ("category_name", "Category"),
    ("subcategory_name", "Subcategory"),
    ("account", "Account"),
]


def _compute_year_layout(n_years: int) -> tuple[list[float], float]:
    """Returns (per-year x offsets relative to month center, half lane width)."""
    if n_years <= 1:
        return [0.0], 0.28
    if n_years == 2:
        return [-0.205, 0.205], 0.155
    span = 0.68
    step = span / n_years
    start = -span / 2 + step / 2
    offsets = [start + i * step for i in range(n_years)]
    half_width = min(0.15, step * 0.42)
    return offsets, half_width


def _compute_beeswarm_offsets(
    log_amounts: np.ndarray,
    half_width: float,
    log_span: float,
    height: int,
    dot_size: float = 21.0,
) -> np.ndarray:
    """Computes deterministic beeswarm-style horizontal offsets within
    [-half_width, half_width].

    Sparse points sit cleanly centered on the lane spine; medium clusters fan
    out without overlap; hyper-dense clusters fill the least-crowded slots
    inside the lane rather than piling onto the outer edges.
    """
    n = len(log_amounts)
    if n == 0:
        return np.array([], dtype=float)
    if n == 1:
        return np.array([0.0], dtype=float)

    # Approximate pixel-to-data conversion for a wide Streamlit layout (~1150px plot).
    plot_height = max(height - 95, 220)
    dot_radius_px = math.sqrt(dot_size / math.pi)
    spacing_px = dot_radius_px * 2.25

    y_rad = max((spacing_px / plot_height) * max(log_span, 1.0), 0.04)
    # 12.16 x-units across ~1100px => ~90 px per month unit.
    x_rad = max(spacing_px / 90.0, 0.018)

    order = np.argsort(log_amounts, kind="mergesort")
    placed_x = np.empty(n, dtype=float)
    placed_y = np.empty(n, dtype=float)

    step = x_rad * 0.35
    max_steps = math.floor((half_width * 0.96) / step)
    candidates = [0.0]
    for s in range(1, max_steps + 1):
        candidates.append(s * step)
        candidates.append(-s * step)
    fallback_grid = np.linspace(-half_width * 0.94, half_width * 0.94, 29)

    for idx_pos, orig_idx in enumerate(order):
        y = float(log_amounts[orig_idx])
        if idx_pos == 0:
            best_x = 0.0
        else:
            prev_y = placed_y[:idx_pos]
            prev_x = placed_x[:idx_pos]
            mask = np.abs(prev_y - y) < y_rad
            if not np.any(mask):
                best_x = 0.0
            else:
                ny = (prev_y[mask] - y) / y_rad
                nx_base = prev_x[mask]
                ny_sq = ny * ny

                found = False
                best_x = 0.0
                for cand in candidates:
                    dx = (nx_base - cand) / x_rad
                    if not np.any(dx * dx + ny_sq < 1.0):
                        best_x = cand
                        found = True
                        break

                if not found:
                    dx_grid = (nx_base[:, None] - fallback_grid[None, :]) / x_rad
                    dist_sq = dx_grid * dx_grid + ny_sq[:, None]
                    crowding = np.maximum(0.0, 1.0 - dist_sq).sum(axis=0)
                    # Slight bias keeps balanced silhouette when tied.
                    center_bias = 0.04 * (fallback_grid / max(half_width, 1e-6)) ** 2
                    best_x = float(
                        fallback_grid[int(np.argmin(crowding + center_bias))]
                    )

        placed_x[idx_pos] = best_x
        placed_y[idx_pos] = y

    offsets = np.empty(n, dtype=float)
    offsets[order] = placed_x
    return offsets


def _build_log_scale_params(amounts: pd.Series) -> tuple[list[float], list[float]]:
    """Computes padded log-scale domain and clean power-of-10 tick values."""
    if amounts.empty:
        return [1.0, 10000.0], [1.0, 10.0, 100.0, 1000.0, 10000.0]

    min_val = float(amounts.min())
    max_val = float(amounts.max())

    domain_low = max(0.1, min_val * 0.72)
    domain_high = max(domain_low * 10.0, max_val * 1.48)

    min_exp = math.floor(math.log10(domain_low))
    max_exp = math.ceil(math.log10(domain_high))
    ticks = [
        float(10**exp)
        for exp in range(min_exp, max_exp + 1)
        if domain_low <= 10.0**exp <= domain_high
    ]
    if not ticks:
        ticks = [float(10**min_exp), float(10**max_exp)]
    return [domain_low, domain_high], ticks


def _build_month_bands() -> alt.Chart:
    """Subtle alternating vertical bands separating month lanes cleanly."""
    band_df = pd.DataFrame([{"x1": m - 0.5, "x2": m + 0.5} for m in range(2, 13, 2)])
    return (
        alt.Chart(band_df)
        .mark_rect(color="#888888", opacity=0.038)
        .encode(
            x=alt.X("x1:Q"),
            x2=alt.X2("x2:Q"),
        )
    )


def _compute_stats_and_outliers(
    chart_df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Computes per (month, year) summary statistics with log-space Tukey
    1.5xIQR whiskers and returns (summary_df, outliers_df).
    """
    summary_cols = [
        "month",
        "month_label",
        "year",
        "x_center",
        "q1",
        "median",
        "q3",
        "lower_whisker",
        "upper_whisker",
        "count",
        "total",
        "max_amt",
        "median_fmt",
        "iqr_fmt",
        "whisker_fmt",
        "total_fmt",
        "max_fmt",
    ]
    if chart_df.empty:
        return pd.DataFrame(columns=summary_cols), chart_df.iloc[0:0].copy()

    outlier_indices: list[object] = []
    rows: list[dict[str, object]] = []

    grouped = chart_df.groupby(["month", "month_label", "year", "x_center"], sort=False)
    for _, grp in grouped:
        vals = grp["amount"].to_numpy(dtype=float)
        log_vals = np.log10(vals)
        q1, median, q3 = (float(v) for v in np.quantile(vals, [0.25, 0.5, 0.75]))
        log_q1, log_q3 = (float(v) for v in np.quantile(log_vals, [0.25, 0.75]))
        log_iqr = log_q3 - log_q1

        lower_fence = 10.0 ** (log_q1 - 1.5 * log_iqr)
        upper_fence = 10.0 ** (log_q3 + 1.5 * log_iqr)

        in_fence_mask = (vals >= lower_fence) & (vals <= upper_fence)
        in_fence = vals[in_fence_mask] if np.any(in_fence_mask) else vals
        lower_whisker = float(in_fence.min())
        upper_whisker = float(in_fence.max())

        outlier_indices.extend(grp.index[~in_fence_mask].tolist())

        total = float(vals.sum())
        max_amt = float(vals.max())

        rows.append(
            {
                "month": int(grp["month"].iloc[0]),
                "month_label": str(grp["month_label"].iloc[0]),
                "year": str(grp["year"].iloc[0]),
                "x_center": float(grp["x_center"].iloc[0]),
                "q1": q1,
                "median": median,
                "q3": q3,
                "lower_whisker": lower_whisker,
                "upper_whisker": upper_whisker,
                "count": len(vals),
                "total": total,
                "max_amt": max_amt,
                "median_fmt": f"₹{median:,.2f}",
                "iqr_fmt": f"₹{q1:,.0f} – ₹{q3:,.0f}",
                "whisker_fmt": f"₹{lower_whisker:,.0f} – ₹{upper_whisker:,.0f}",
                "total_fmt": f"₹{total:,.0f}",
                "max_fmt": f"₹{max_amt:,.0f}",
            }
        )

    outliers_df = (
        chart_df.loc[outlier_indices].copy()
        if outlier_indices
        else chart_df.iloc[0:0].copy()
    )
    return pd.DataFrame(rows, columns=summary_cols), outliers_df


def create_expense_scatter_chart(
    df: pd.DataFrame,
    colors: list[str] | None = None,
    height: int = 500,
    title: str | alt.TitleParams | None = None,
    mode: Literal["scatter", "box"] = "scatter",
) -> alt.LayerChart | alt.FacetChart:
    """Creates a log-scaled beeswarm scatter plot (with IQR & median overlays)
    or matching log-space Tukey box plot of individual expense transactions
    across the 12 months, grouped and colored by year.
    """
    palette = colors if colors else [PASTEL_GREEN, PASTEL_BLUE]

    chart_df = df.copy()
    if "income" in chart_df.columns:
        chart_df = chart_df[~chart_df["income"].astype(bool)].copy()

    chart_df["date"] = pd.to_datetime(chart_df["date"])
    chart_df = chart_df.dropna(subset=["date"])
    chart_df["amount"] = (
        pd.to_numeric(chart_df["amount"], errors="coerce").fillna(0.0).abs()
    )
    # Log scale requires strictly positive values.
    chart_df = chart_df[chart_df["amount"] > 0].copy()

    chart_df["month"] = chart_df["date"].dt.month.astype(int)
    chart_df["year"] = chart_df["date"].dt.year.astype(str)
    chart_df["month_label"] = chart_df["month"].map(MONTH_NAMES)
    chart_df["amount_fmt"] = chart_df["amount"].map(lambda v: f"₹{v:,.2f}")

    unique_years = sorted(chart_df["year"].unique())
    if unique_years:
        latest_year = max(int(y) for y in unique_years)
        color_map = {
            str(latest_year - 1): PASTEL_GREEN,
            str(latest_year): PASTEL_BLUE,
        }
    else:
        color_map = {}

    range_colors = [
        color_map.get(y, palette[i % len(palette)]) for i, y in enumerate(unique_years)
    ]

    year_offsets, half_lane_width = _compute_year_layout(len(unique_years))
    year_offset_map = dict(zip(unique_years, year_offsets, strict=False))
    chart_df["x_center"] = chart_df["month"].astype(float) + chart_df["year"].map(
        year_offset_map
    ).fillna(0.0)

    y_domain, y_ticks = _build_log_scale_params(chart_df["amount"])
    log_span = math.log10(y_domain[1]) - math.log10(y_domain[0])
    summary_df, outliers_df = _compute_stats_and_outliers(chart_df)

    x_axis = alt.Axis(
        values=list(range(1, 13)),
        labelExpr=MONTH_LABEL_EXPR,
        labelAngle=0,
        labelPadding=10,
        tickSize=0,
        domain=False,
        grid=False,
    )
    x_scale = alt.Scale(domain=[0.42, 12.58], nice=False, zero=False)
    x_center_enc = alt.X("x_center:Q", title=None, scale=x_scale, axis=x_axis)

    y_scale = alt.Scale(type="log", base=10, domain=y_domain, nice=False)
    y_axis = alt.Axis(
        values=y_ticks,
        labelExpr=RUPEE_TICK_EXPR,
        labelPadding=8,
        tickSize=0,
        domain=False,
        grid=True,
        gridDash=[2, 3],
        gridColor="rgba(128, 128, 128, 0.18)",
    )
    y_enc = alt.Y("amount:Q", title=None, scale=y_scale, axis=y_axis)

    color_scale = alt.Scale(domain=unique_years, range=range_colors)
    symbol_type = "square" if mode == "box" else "circle"
    # With resolve_scale(color="independent"), only the primary layer renders
    # a legend (preventing legend=None on earlier layers from suppressing it)
    # and owns the legend-bound selection parameter directly.
    color_with_legend = alt.Color(
        "year:N",
        title=None,
        scale=color_scale,
        legend=alt.Legend(
            orient="bottom",
            direction="horizontal",
            symbolType=symbol_type,
            symbolSize=90,
            labelFontSize=12,
            offset=12,
        ),
    )
    color_no_legend = alt.Color(
        "year:N",
        title=None,
        scale=color_scale,
        legend=None,
    )

    year_selection = alt.selection_point(
        name="year_filter",
        fields=["year"],
        bind="legend",
    )

    tx_tooltips: list[alt.Tooltip] = [
        alt.Tooltip("date:T", title="Date", format="%d %b %Y"),
    ]
    for col, label in OPTIONAL_META_COLS:
        if col in chart_df.columns:
            tx_tooltips.append(alt.Tooltip(f"{col}:N", title=label))
    tx_tooltips.extend(
        [
            alt.Tooltip("year:N", title="Year"),
            alt.Tooltip("amount_fmt:N", title="Amount"),
        ]
    )

    summary_tooltips = [
        alt.Tooltip("month_label:N", title="Month"),
        alt.Tooltip("year:N", title="Year"),
        alt.Tooltip("count:Q", title="Transactions", format=","),
        alt.Tooltip("median_fmt:N", title="Median"),
        alt.Tooltip("iqr_fmt:N", title="Typical Range (IQR)"),
        alt.Tooltip("whisker_fmt:N", title="Whisker Range"),
        alt.Tooltip("max_fmt:N", title="Largest Expense"),
        alt.Tooltip("total_fmt:N", title="Total Spend"),
    ]

    month_bands = _build_month_bands()

    if mode == "box":
        box_width = 18 if len(unique_years) <= 2 else 12
        cap_width = 10 if len(unique_years) <= 2 else 7

        whiskers = (
            alt.Chart(summary_df)
            .mark_rule(strokeWidth=1.5)
            .encode(
                x=x_center_enc,
                y=alt.Y("lower_whisker:Q", title=None, scale=y_scale, axis=y_axis),
                y2=alt.Y2("upper_whisker:Q"),
                color=color_no_legend,
                opacity=alt.condition(year_selection, alt.value(0.8), alt.value(0.08)),
                tooltip=summary_tooltips,
            )
        )

        caps_low = (
            alt.Chart(summary_df)
            .mark_tick(size=cap_width, thickness=1.5)
            .encode(
                x=x_center_enc,
                y=alt.Y("lower_whisker:Q", title=None, scale=y_scale, axis=y_axis),
                color=color_no_legend,
                opacity=alt.condition(year_selection, alt.value(0.8), alt.value(0.08)),
                tooltip=summary_tooltips,
            )
        )

        caps_high = (
            alt.Chart(summary_df)
            .mark_tick(size=cap_width, thickness=1.5)
            .encode(
                x=x_center_enc,
                y=alt.Y("upper_whisker:Q", title=None, scale=y_scale, axis=y_axis),
                color=color_no_legend,
                opacity=alt.condition(year_selection, alt.value(0.8), alt.value(0.08)),
                tooltip=summary_tooltips,
            )
        )

        boxes = (
            alt.Chart(summary_df)
            .mark_bar(size=box_width, cornerRadius=3)
            .encode(
                x=x_center_enc,
                y=alt.Y("q1:Q", title=None, scale=y_scale, axis=y_axis),
                y2=alt.Y2("q3:Q"),
                color=color_with_legend,
                opacity=alt.condition(year_selection, alt.value(0.88), alt.value(0.08)),
                tooltip=summary_tooltips,
            )
            .add_params(year_selection)
        )

        medians = (
            alt.Chart(summary_df)
            .mark_tick(size=box_width, thickness=2.0, color="rgba(17, 24, 39, 0.8)")
            .encode(
                x=x_center_enc,
                y=alt.Y("median:Q", title=None, scale=y_scale, axis=y_axis),
                opacity=alt.condition(year_selection, alt.value(1.0), alt.value(0.08)),
                tooltip=summary_tooltips,
            )
        )

        outliers = (
            alt.Chart(outliers_df)
            .mark_circle(size=22, strokeWidth=0)
            .encode(
                x=x_center_enc,
                y=y_enc,
                color=color_no_legend,
                opacity=alt.condition(year_selection, alt.value(0.65), alt.value(0.05)),
                tooltip=tx_tooltips,
            )
        )

        chart: alt.LayerChart | alt.FacetChart = alt.layer(
            month_bands, whiskers, caps_low, caps_high, boxes, medians, outliers
        ).resolve_scale(color="independent")
        default_title = "Expense Distribution by Month (Log Scale)"
        default_subtitle = (
            "Box = middle 50% (IQR) · Line = median · Whiskers = 1.5×IQR (log) · "
            "Click legend to isolate year"
        )
    else:
        if not chart_df.empty:
            jitter = np.zeros(len(chart_df), dtype=float)
            log_all = np.log10(chart_df["amount"].to_numpy(dtype=float))
            for group_idx in chart_df.groupby(
                ["month", "year"], sort=False
            ).indices.values():
                jitter[group_idx] = _compute_beeswarm_offsets(
                    log_amounts=log_all[group_idx],
                    half_width=half_lane_width,
                    log_span=log_span,
                    height=height,
                    dot_size=21.0,
                )
            chart_df["x_pos"] = chart_df["x_center"] + jitter
        else:
            chart_df["x_pos"] = pd.Series(dtype=float)

        iqr_bars = (
            alt.Chart(summary_df)
            .mark_rule(strokeWidth=5, strokeCap="round")
            .encode(
                x=x_center_enc,
                y=alt.Y("q1:Q", title=None, scale=y_scale, axis=y_axis),
                y2=alt.Y2("q3:Q"),
                color=color_no_legend,
                opacity=alt.condition(year_selection, alt.value(0.22), alt.value(0.03)),
                tooltip=summary_tooltips,
            )
        )

        dots = (
            alt.Chart(chart_df)
            .mark_circle(size=21, strokeWidth=0)
            .encode(
                x=alt.X("x_pos:Q", title=None, scale=x_scale, axis=x_axis),
                y=y_enc,
                color=color_with_legend,
                opacity=alt.condition(year_selection, alt.value(0.62), alt.value(0.06)),
                tooltip=tx_tooltips,
            )
            .add_params(year_selection)
        )

        median_halo = (
            alt.Chart(summary_df)
            .mark_tick(size=24, thickness=4.5, color="#111827")
            .encode(
                x=x_center_enc,
                y=alt.Y("median:Q", title=None, scale=y_scale, axis=y_axis),
                opacity=alt.condition(year_selection, alt.value(0.45), alt.value(0.03)),
                tooltip=summary_tooltips,
            )
        )

        median_ticks = (
            alt.Chart(summary_df)
            .mark_tick(size=22, thickness=2.2)
            .encode(
                x=x_center_enc,
                y=alt.Y("median:Q", title=None, scale=y_scale, axis=y_axis),
                color=color_no_legend,
                opacity=alt.condition(year_selection, alt.value(1.0), alt.value(0.1)),
                tooltip=summary_tooltips,
            )
        )

        chart = alt.layer(
            month_bands, iqr_bars, dots, median_halo, median_ticks
        ).resolve_scale(color="independent")
        default_title = "Expense Transactions by Month (Log Scale)"
        default_subtitle = (
            "Each dot = 1 expense · Bar = middle 50% (IQR) · Tick = median · "
            "Click legend to isolate year"
        )

    resolved_title = default_title if title is None else title

    properties_kwargs: dict = {"height": height}
    if resolved_title:
        properties_kwargs["title"] = (
            alt.TitleParams(
                text=resolved_title,
                subtitle=default_subtitle,
                anchor="middle",
                fontSize=16,
                fontWeight=600,
                subtitleFontSize=11.5,
                subtitleFontWeight="normal",
                subtitleColor="#888888",
                subtitlePadding=6,
                offset=20,
            )
            if isinstance(resolved_title, str)
            else resolved_title
        )

    return chart.properties(**properties_kwargs).configure_view(strokeWidth=0)
