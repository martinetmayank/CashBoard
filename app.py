import pandas as pd
import streamlit as st

from config.colors import PASTEL_BLUE, PASTEL_GREEN, PASTEL_RED
from plots import create_bidirectional_bar_chart, create_yoy_bar_chart
from utils.helper import create_monthly_df, get_yoy_df
from utils.loader import load_dashboard_data
from utils.metrics import create_spending_summary

st.set_page_config(
    page_title="Cashew Dashboard",
    layout="wide",
)


def main():
    df = load_dashboard_data()
    if df is None:
        return

    max_data_date: pd.Timestamp = df["date"].max()  # type: ignore

    month_df = create_monthly_df(df=df)
    income_yoy_df = get_yoy_df(
        df=month_df,
        value_col="income",
    )

    create_spending_summary(
        df=month_df,
        max_data_date=max_data_date,
        border=True,
        bottom_padding=30,
    )

    bidirectional_chart = create_bidirectional_bar_chart(
        month_df,
        ["income", "expense"],
        [PASTEL_GREEN, PASTEL_RED],
        height=500,
        title="Monthly Cash Flow (Income vs Expense)",
    )

    income_yoy_chart = create_yoy_bar_chart(
        income_yoy_df,
        value_name="income",
        colors=[PASTEL_GREEN, PASTEL_BLUE],
        height=500,
        title="Income Year-over-Year",
    )

    col1, col2 = st.columns([1, 1])
    with col1, st.container(border=True):
        st.altair_chart(
            bidirectional_chart,
            width="stretch",
        )
    with col2, st.container(border=True):
        st.altair_chart(
            income_yoy_chart,
            width="stretch",
        )

    # charts = [
    #     bidirectional_chart,
    #     income_yoy_chart,
    # ]

    # for chart in charts:
    #     st.altair_chart(
    #         chart,
    #         use_container_width=True,
    #     )
    #
    st.markdown(
        f"""
        <div style="
            position: fixed;
            bottom: 0;
            left: 0;
            width: 100%;
            text-align: center;
            padding: 8px 0;
            color: #888;
            font-size: 0.75rem;
            background-color: var(--background-color);
            z-index: 999;
        ">
            Data till {max_data_date:%d %b %Y}
        </div>
        """,
        unsafe_allow_html=True,
    )

    # st.divider()
    # st.caption(f"Data till {max_data_date:%d %b %Y}")


if __name__ == "__main__":
    main()
