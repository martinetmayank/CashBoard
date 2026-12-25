from typing import Any

import altair as alt
import pandas as pd

from config.colors import get_year_color_map
from utils.helper import format_currency, get_axis_label_expr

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
MONTH_ORDER = list(MONTH_NAMES.values())
TENSION_INTERPOLATIONS = {"cardinal", "cardinal-open", "cardinal-closed", "bundle"}


def _format_years_label(unique_years: list[str]) -> str:
    if not unique_years:
        return ""
    if len(unique_years) == 1:
        return unique_years[0]
    if len(unique_years) == 2:
        return f"{unique_years[0]} vs {unique_years[1]}"
    return f"{unique_years[0]}–{unique_years[-1]}"


def create_run_chase_chart(
    df: pd.DataFrame,
    value_name: str | None = None,
    colors: list[str] | None = None,
    height: int = 450,
    title: str | alt.TitleParams | None = None,
    curve_interpolate: str = "cardinal",
    curve_tension: float = 0.75,
    value_col: str | None = None,
) -> alt.LayerChart | alt.FacetChart:
    """Creates a cricket-style run chase / worm graph comparing cumulative progress
    across months (Jan-Dec) for all available years.

    Args:
        curve_interpolate: Vega line interpolation mode (e.g. "cardinal",
            "linear", "monotone").
        curve_tension: Smoothness control for cardinal/bundle interpolation
            (0.0 = smoothest curve, 1.0 = straight segments).
    """
    metric_name = value_col if value_col is not None else (value_name or "expense")

    chart_df = df.copy()

    chart_df["year"] = chart_df["year"].astype(str)
    chart_df["month"] = chart_df["month"].astype(int)
    if "month_label" not in chart_df.columns:
        chart_df["month_label"] = chart_df["month"].map(MONTH_NAMES)
    chart_df["cum_fmt"] = chart_df["cum_amount"].map(format_currency)
    chart_df["monthly_fmt"] = chart_df["monthly_amount"].map(format_currency)

    unique_years = sorted(chart_df["year"].unique(), key=int)
    color_map = get_year_color_map(unique_years, fallback_palette=colors)
    range_colors = [color_map[y] for y in unique_years]

    base = alt.Chart(chart_df).encode(
        x=alt.X(
            "month_label:N",
            title=None,
            sort=MONTH_ORDER,
            scale=alt.Scale(domain=MONTH_ORDER),
            axis=alt.Axis(
                labelAngle=0,
                grid=True,
                gridDash=[2, 2],
                gridColor="rgba(128, 128, 128, 0.15)",
            ),
        ),
        y=alt.Y(
            "cum_amount:Q",
            title=None,
            scale=alt.Scale(zero=True),
            axis=alt.Axis(
                labelExpr=get_axis_label_expr(),
                grid=True,
                gridDash=[2, 2],
                gridColor="rgba(128, 128, 128, 0.15)",
            ),
        ),
        color=alt.Color(
            "year:N",
            title=None,
            scale=alt.Scale(
                domain=unique_years,
                range=range_colors,
            ),
            legend=alt.Legend(
                orient="bottom",
                direction="horizontal",
            ),
        ),
    )

    # 1. Main run chase lines (controlled smoothness via interpolate + tension)
    line_kwargs: dict[str, Any] = {
        "interpolate": curve_interpolate,
        "strokeWidth": 3,
    }
    if curve_interpolate in TENSION_INTERPOLATIONS:
        line_kwargs["tension"] = float(min(max(curve_tension, 0.0), 1.0))
    lines = base.mark_line(**line_kwargs)

    # 2. Points along the worm line for each month
    points = base.mark_circle(
        size=70,
    ).encode(
        tooltip=[
            alt.Tooltip("month_label:N", title="Month"),
            alt.Tooltip("year:N", title="Year"),
            alt.Tooltip(
                "cum_fmt:N",
                title=f"Cumulative {metric_name.title()}",
            ),
            alt.Tooltip(
                "monthly_fmt:N",
                title=f"Monthly {metric_name.title()}",
            ),
        ]
    )

    # Build wide-format DataFrame (1 row per month) for cross-year cumulative hover tooltips
    tooltip_cols: list[alt.Tooltip] = [
        alt.Tooltip("month_label:N", title="Month"),
    ]
    if chart_df.empty:
        tooltip_df = pd.DataFrame(columns=["month", "month_label"])
    else:
        pivot_df = chart_df.pivot_table(
            index=["month", "month_label"],
            columns="year",
            values="cum_amount",
            aggfunc="last",
        ).reset_index()
        tooltip_df = pivot_df[["month", "month_label"]].copy()
        for year in unique_years:
            col_name = f"cum_{year}"
            if year in pivot_df.columns:
                tooltip_df[col_name] = pivot_df[year].map(
                    lambda v: format_currency(v) if pd.notna(v) else "—"
                )
            else:
                tooltip_df[col_name] = "—"
            tooltip_cols.append(
                alt.Tooltip(f"{col_name}:N", title=f"{year} Cumulative")
            )

    # Interactive hover vertical cursor
    nearest = alt.selection_point(
        nearest=True,
        on="pointerover",
        fields=["month_label"],
        empty=False,
    )

    hover_band = (
        alt.Chart(tooltip_df)
        .mark_rect(opacity=0)
        .encode(
            x=alt.X(
                "month_label:N",
                sort=MONTH_ORDER,
                scale=alt.Scale(domain=MONTH_ORDER),
            ),
            tooltip=tooltip_cols,
        )
    )

    selector = (
        alt.Chart(tooltip_df)
        .mark_point(opacity=0)
        .encode(
            x=alt.X("month_label:N", sort=MONTH_ORDER),
            tooltip=tooltip_cols,
        )
        .add_params(nearest)
    )

    cursor_rule = (
        alt.Chart(tooltip_df)
        .mark_rule(
            color="rgba(128, 128, 128, 0.35)",
            strokeDash=[3, 3],
        )
        .encode(
            x=alt.X("month_label:N", sort=MONTH_ORDER),
            tooltip=tooltip_cols,
        )
        .transform_filter(nearest)
    )

    layers: list[alt.Chart] = []

    # 3. Target reference rules for all prior years (each in its own year color)
    if len(unique_years) >= 2:
        for year in unique_years[:-1]:
            df_year = chart_df[chart_df["year"] == year]
            if df_year.empty:
                continue
            target_val = float(df_year.sort_values("month")["cum_amount"].iloc[-1])
            target_df = pd.DataFrame(
                [
                    {
                        "target": target_val,
                        "label": (
                            f"{year} Target ({metric_name.title()}): "
                            f"{format_currency(target_val)}"
                        ),
                    }
                ]
            )
            target_rule = (
                alt.Chart(target_df)
                .mark_rule(
                    strokeDash=[4, 4],
                    strokeWidth=1.5,
                    color=color_map[year],
                    opacity=0.6,
                )
                .encode(
                    y=alt.Y("target:Q"),
                    tooltip=[alt.Tooltip("label:N", title="Target")],
                )
            )
            layers.append(target_rule)

    layers.extend([lines, hover_band, selector, cursor_rule, points])

    hover_points = base.mark_circle(size=120).encode(
        opacity=alt.condition(nearest, alt.value(1), alt.value(0)),
        tooltip=[
            alt.Tooltip("month_label:N", title="Month"),
            alt.Tooltip("year:N", title="Year"),
            alt.Tooltip(
                "cum_fmt:N",
                title=f"Cumulative {metric_name.title()}",
            ),
            alt.Tooltip(
                "monthly_fmt:N",
                title=f"Monthly {metric_name.title()}",
            ),
        ],
    )

    layers.append(hover_points)

    chart = alt.layer(*layers)

    if title is None:
        years_label = _format_years_label(unique_years)
        title = (
            f"{metric_name.title()} Run Chase ({years_label})"
            if years_label
            else f"{metric_name.title()} Run Chase"
        )

    properties_kwargs: dict[str, Any] = {"height": height}
    if title:
        properties_kwargs["title"] = (
            alt.TitleParams(
                text=title,
                anchor="middle",
                fontSize=16,
                fontWeight=600,
                offset=24,
            )
            if isinstance(title, str)
            else title
        )

    return chart.properties(**properties_kwargs)
