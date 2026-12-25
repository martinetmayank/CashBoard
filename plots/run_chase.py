import altair as alt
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
MONTH_ORDER = list(MONTH_NAMES.values())


def create_run_chase_chart(
    df: pd.DataFrame,
    value_name: str,
    colors: list[str],
    height: int = 450,
    title: str | alt.TitleParams | None = None,
) -> alt.LayerChart | alt.FacetChart:
    """Creates a cricket-style run chase / worm graph comparing cumulative progress
    across months (Jan-Dec) for 2025 vs 2026.
    """
    chart_df = df.copy()

    chart_df["year"] = chart_df["year"].astype(str)
    chart_df["month"] = chart_df["month"].astype(int)
    if "month_label" not in chart_df.columns:
        chart_df["month_label"] = chart_df["month"].map(MONTH_NAMES)

    unique_years = [str(y) for y in sorted(chart_df["year"].unique())]
    color_map = {"2025": PASTEL_GREEN, "2026": PASTEL_BLUE}
    range_colors = [
        color_map.get(y, colors[i % len(colors)]) for i, y in enumerate(unique_years)
    ]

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
                format="~s",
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

    # 1. Main run chase lines (worm curve)
    lines = base.mark_line(
        interpolate="monotone",
        strokeWidth=3,
    )

    # 2. Points along the worm line for each month
    points = base.mark_circle(
        size=70,
    ).encode(
        tooltip=[
            alt.Tooltip("month_label:N", title="Month"),
            alt.Tooltip("year:N", title="Year"),
            alt.Tooltip(
                "cum_amount:Q",
                title=f"Cumulative {value_name.title()}",
                format=",.2f",
            ),
            alt.Tooltip(
                "monthly_amount:Q",
                title=f"Monthly {value_name.title()}",
                format=",.2f",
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
                    lambda v: f"{v:,.2f}" if pd.notna(v) else "—"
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

    layers: list[alt.Chart] = [lines, hover_band, selector, cursor_rule, points]

    # 3. If 2025 exists, add a target rule (like 1st innings target score)
    if "2025" in unique_years:
        df_2025 = chart_df[chart_df["year"] == "2025"]
        if not df_2025.empty:
            target_val = df_2025.sort_values("month")["cum_amount"].iloc[-1]
            target_df = pd.DataFrame(
                [
                    {
                        "target": target_val,
                        "label": f"2025 Target ({value_name.title()}): ₹{target_val:,.2f}",
                    }
                ]
            )
            target_rule = (
                alt.Chart(target_df)
                .mark_rule(
                    strokeDash=[4, 4],
                    strokeWidth=1.5,
                    color=PASTEL_GREEN,
                    opacity=0.6,
                )
                .encode(
                    y=alt.Y("target:Q"),
                    tooltip=[alt.Tooltip("label:N", title="Target")],
                )
            )
            layers.append(target_rule)

    hover_points = base.mark_circle(size=120).encode(
        opacity=alt.condition(nearest, alt.value(1), alt.value(0)),
        tooltip=[
            alt.Tooltip("month_label:N", title="Month"),
            alt.Tooltip("year:N", title="Year"),
            alt.Tooltip(
                "cum_amount:Q",
                title=f"Cumulative {value_name.title()}",
                format=",.2f",
            ),
            alt.Tooltip(
                "monthly_amount:Q",
                title=f"Monthly {value_name.title()}",
                format=",.2f",
            ),
        ],
    )

    layers.append(hover_points)

    chart = alt.layer(*layers)

    if title is None:
        title = f"{value_name.title()} Run Chase (2025 vs 2026)"

    properties_kwargs: dict = {"height": height}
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
