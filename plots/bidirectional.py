import altair as alt
import pandas as pd

from config.colors import SUBTITLE_COLOR
from config.config import DEFAULT_CHART_HEIGHT
from utils.helper import format_currency, get_axis_label_expr


def create_bidirectional_bar_chart(
    df: pd.DataFrame,
    value_cols: list[str],
    colors: list[str],
    height: int = DEFAULT_CHART_HEIGHT,
    title: str | alt.TitleParams | None = "Monthly Cash Flow",
) -> alt.Chart:
    """Creates a clickable bidirectional monthly cash flow bar chart.

    Emits a `bar_select` point selection containing `month_label` and `type`
    so companion charts (e.g., category donut breakdown) can react on click.
    """
    month_order = df["month_label"].tolist()
    id_vars = [c for c in ("date", "month_label") if c in df.columns]
    chart_df = df.melt(
        id_vars=id_vars,
        value_vars=value_cols,
        var_name="type",
        value_name="amount",
    )
    chart_df["amount_fmt"] = chart_df["amount"].map(format_currency)

    bar_select = alt.selection_point(
        name="bar_select",
        fields=["month_label", "type"],
        on="click",
        toggle=False,
    )

    chart = (
        alt.Chart(chart_df)
        .mark_bar(width=alt.RelativeBandSize(band=0.72), cursor="pointer")
        .encode(
            x=alt.X(
                "month_label:N",
                title=None,
                sort=month_order,
                axis=alt.Axis(labelAngle=-90),
            ),
            y=alt.Y(
                "amount:Q",
                title=None,
                scale=alt.Scale(zero=True),
                axis=alt.Axis(labelExpr=get_axis_label_expr()),
            ),
            color=alt.Color(
                "type:N",
                title=None,
                scale=alt.Scale(
                    domain=value_cols,
                    range=colors,
                ),
                legend=alt.Legend(
                    title=None,
                    orient="bottom",
                    direction="horizontal",
                ),
            ),
            opacity=alt.condition(bar_select, alt.value(1.0), alt.value(0.32)),
            tooltip=[
                alt.Tooltip(
                    "date:T",
                    title="Month",
                    format="%b %Y",
                ),
                alt.Tooltip(
                    "type:N",
                    title="Type",
                ),
                alt.Tooltip(
                    "amount_fmt:N",
                    title="Amount",
                ),
            ],
        )
        .add_params(bar_select)
    )

    properties_kwargs: dict = {"height": height}
    if title:
        properties_kwargs["title"] = (
            alt.TitleParams(
                text=title,
                subtitle="Click any bar to view category breakup",
                anchor="middle",
                fontSize=16,
                fontWeight=600,
                subtitleFontSize=11,
                subtitleFontWeight="normal",
                subtitleColor=SUBTITLE_COLOR,
                subtitlePadding=5,
                offset=18,
            )
            if isinstance(title, str)
            else title
        )

    return chart.properties(**properties_kwargs)
