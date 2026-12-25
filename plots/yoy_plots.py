import altair as alt
import pandas as pd

from config.colors import get_year_colors
from utils.helper import format_currency, get_axis_label_expr


def create_yoy_bar_chart(
    yoy_df: pd.DataFrame,
    value_name: str,
    colors: list[str] | None = None,
    height: int = 400,
    title: str | alt.TitleParams | None = None,
) -> alt.Chart:

    chart_df = (
        yoy_df.reset_index()
        .melt(
            id_vars="month",
            var_name="year",
            value_name=value_name,
        )
        .dropna(subset=[value_name])
    )

    chart_df["month"] = chart_df["month"].astype(int)
    chart_df["year"] = chart_df["year"].astype(str)

    month_names = {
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

    chart_df["month_label"] = chart_df["month"].map(month_names)  # type: ignore
    chart_df["value_fmt"] = chart_df[value_name].map(format_currency)

    unique_years = sorted(chart_df["year"].unique(), key=int)
    range_colors = get_year_colors(unique_years, fallback_palette=colors)
    n_years = len(unique_years)
    bar_size = 18 if n_years <= 2 else (11 if n_years == 3 else 8)

    chart = (
        alt.Chart(chart_df)
        .mark_bar(size=bar_size)
        .encode(
            x=alt.X(
                "month_label:N",
                title=None,
                sort=list(month_names.values()),
            ),
            xOffset=alt.XOffset(
                "year:N",
                title=None,
                sort=unique_years,
            ),
            y=alt.Y(
                f"{value_name}:Q",
                title=None,
                scale=alt.Scale(zero=True),
                axis=alt.Axis(labelExpr=get_axis_label_expr()),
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
            tooltip=[
                alt.Tooltip(
                    "month_label:N",
                    title="Month",
                ),
                alt.Tooltip(
                    "year:N",
                    title="Year",
                ),
                alt.Tooltip(
                    "value_fmt:N",
                    title=value_name.title(),
                ),
            ],
        )
    )

    if title is None:
        title = f"{value_name.title()} Year-over-Year"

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
