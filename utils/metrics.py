import pandas as pd
import streamlit as st

from .helper import format_currency, get_spends


def create_spending_summary(
    df: pd.DataFrame,
    max_data_date: pd.Timestamp,
    border: bool = True,
    bottom_padding: int = 30,
    title: str | None = "Expense Summary",
) -> None:
    last_year_date = pd.Timestamp(
        max_data_date.year - 1,
        12,
        31,
    )

    (
        last_year_average_spends_per_day,
        last_year_agg_spends,
        _,
    ) = get_spends(
        df=df,
        max_date=last_year_date,  # type: ignore
        decimal_places=0,
    )

    (
        this_year_average_spends_per_day,
        this_year_agg_spends,
        this_year_estimated_spends,
    ) = get_spends(
        df=df,
        max_date=max_data_date,
        decimal_places=0,
    )

    # Expenses are negative in the dataframe.
    # Display them as positive values.
    last_year_average_spends_per_day = abs(last_year_average_spends_per_day)
    last_year_agg_spends = abs(last_year_agg_spends)

    this_year_average_spends_per_day = abs(this_year_average_spends_per_day)
    this_year_agg_spends = abs(this_year_agg_spends)
    this_year_estimated_spends = abs(this_year_estimated_spends)

    if last_year_average_spends_per_day > 0:
        average_spends_change = (
            (this_year_average_spends_per_day - last_year_average_spends_per_day)
            / last_year_average_spends_per_day
            * 100
        )
        average_arrow = "↑" if average_spends_change >= 0 else "↓"
        average_color = "#ef4444" if average_spends_change >= 0 else "#21c55d"
        average_background = (
            "rgba(239, 68, 68, 0.15)"
            if average_spends_change >= 0
            else "rgba(33, 197, 93, 0.15)"
        )
        delta_text = f"{average_arrow} {abs(average_spends_change):.1f}%"
    else:
        delta_text = None
        average_color = None
        average_background = None

    last_year = max_data_date.year - 1
    days_elapsed = (max_data_date - pd.Timestamp(max_data_date.year, 1, 1)).days + 1
    day_word = "day" if days_elapsed == 1 else "days"
    early_year_note_html = ""
    if days_elapsed < 30:
        early_year_note_html = f"""
            <div style="
                text-align: center;
                color: #888;
                font-size: 0.72rem;
                margin-top: 4px;
            ">
                Early-year estimate — based on {days_elapsed} {day_word} of data, may be volatile
            </div>
        """

    delta_html = ""
    if delta_text is not None:
        delta_html = f"""
            <div style="
                color: {average_color};
                background: {average_background};
                padding: 3px 8px;
                border-radius: 12px;
                font-size: 0.75rem;
                font-weight: 500;
                white-space: nowrap;
            ">
                {delta_text}
            </div>
        """

    title_html = ""
    if title:
        title_html = f"""
            <div style="
                text-align: center;
                font-size: 1rem;
                font-weight: 600;
                margin-bottom: 14px;
            ">
                {title}
            </div>
        """

    summary_html = f"""
        {title_html}
        <div style="
            display: flex;
            align-items: center;
            justify-content: space-around;
            width: 100%;
            padding: 8px 0;
            box-sizing: border-box;
        ">
            <!-- Metric 1 -->
            <div style="flex: 1; text-align: center; padding: 0 16px;">
                <div style="
                    font-size: 0.85rem;
                    color: #888;
                    font-weight: 500;
                    margin-bottom: 6px;
                ">
                    Actual Spend (YTD)
                </div>
                <div style="
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    gap: 10px;
                ">
                    <div style="
                        font-size: 2rem;
                        font-weight: 600;
                        line-height: 1.2;
                        white-space: nowrap;
                    ">
                        {format_currency(this_year_agg_spends, decimals=0)}
                    </div>
                </div>
                <div style="
                    color: #888;
                    font-size: 0.8rem;
                    margin-top: 6px;
                ">
                    Through {max_data_date:%d %b %Y} ({days_elapsed} {day_word})
                </div>
            </div>

            <!-- Divider 1 -->
            <div style="width: 1px; height: 52px; background: rgba(128, 128, 128, 0.25);"></div>

            <!-- Metric 2 -->
            <div style="flex: 1; text-align: center; padding: 0 16px;">
                <div style="
                    font-size: 0.85rem;
                    color: #888;
                    font-weight: 500;
                    margin-bottom: 6px;
                ">
                    Daily Burn Rate
                </div>
                <div style="
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    gap: 10px;
                ">
                    <div style="
                        font-size: 2rem;
                        font-weight: 600;
                        line-height: 1.2;
                        white-space: nowrap;
                    ">
                        {format_currency(this_year_average_spends_per_day, decimals=0)} / day
                    </div>
                    {delta_html}
                </div>
                <div style="
                    color: #888;
                    font-size: 0.8rem;
                    margin-top: 6px;
                ">
                    {last_year}: {format_currency(last_year_average_spends_per_day, decimals=0)} / day
                </div>
            </div>

            <!-- Divider 2 -->
            <div style="width: 1px; height: 52px; background: rgba(128, 128, 128, 0.25);"></div>

            <!-- Metric 3 -->
            <div style="flex: 1; text-align: center; padding: 0 16px;">
                <div style="
                    font-size: 0.85rem;
                    color: #888;
                    font-weight: 500;
                    margin-bottom: 6px;
                ">
                    Projected Full Year
                </div>
                <div style="
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    gap: 10px;
                ">
                    <div style="
                        font-size: 2rem;
                        font-weight: 600;
                        line-height: 1.2;
                        white-space: nowrap;
                    ">
                        {format_currency(this_year_estimated_spends, decimals=0)}
                    </div>
                </div>
                <div style="
                    color: #888;
                    font-size: 0.8rem;
                    margin-top: 6px;
                ">
                    {last_year} total: {format_currency(last_year_agg_spends, decimals=0)}
                </div>
            </div>
        </div>
        {early_year_note_html}
    """

    with st.container(border=border):
        st.html(summary_html)

    if bottom_padding > 0:
        st.markdown(
            f'<div style="height: {bottom_padding}px;"></div>',
            unsafe_allow_html=True,
        )
