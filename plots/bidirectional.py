import altair as alt
import pandas as pd


def create_bidirectional_bar_chart(
    df: pd.DataFrame,
    value_cols: list[str],
    colors: list[str],
    height: int = 400,
    title: str | alt.TitleParams | None = "Monthly Cash Flow",
) -> alt.Chart:

    chart_df = df.copy()

    chart = (
        alt.Chart(chart_df)
        .transform_fold(
            value_cols,  # type: ignore
            as_=["type", "amount"],
        )
        .mark_bar(width=alt.RelativeBandSize(band=0.72))
        .encode(
            x=alt.X(
                "month_label:N",
                title=None,
                sort=chart_df["month_label"].tolist(),
                axis=alt.Axis(labelAngle=-90),
            ),
            y=alt.Y(
                "amount:Q",
                title=None,
                scale=alt.Scale(zero=True),
                axis=alt.Axis(format="~s"),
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
                    "amount:Q",
                    title="Amount",
                    format=",.2f",
                ),
            ],
        )
    )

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
