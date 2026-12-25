import pandas as pd
import streamlit as st

from config.colors import PASTEL_GREEN, PASTEL_RED
from plots import (
    create_bidirectional_bar_chart,
    create_expense_scatter_chart,
    create_run_chase_chart,
    create_yoy_bar_chart,
)
from utils.helper import create_monthly_df, get_run_chase_df, get_yoy_df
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
    expense_yoy_df = get_yoy_df(
        df=month_df,
        value_col="expense",
    ).abs()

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
        height=450,
        title="Monthly Cash Flow (Income vs Expense)",
    )

    income_yoy_chart = create_yoy_bar_chart(
        income_yoy_df,
        value_name="income",
        height=450,
        title="Income Year-over-Year",
    )

    expense_yoy_chart = create_yoy_bar_chart(
        expense_yoy_df,
        value_name="expense",
        height=450,
        title="Expense Year-over-Year",
    )

    expense_run_chase_df = get_run_chase_df(
        df=df,
        value_col="expense",
        max_date=max_data_date,
    )
    expense_run_chase_chart = create_run_chase_chart(
        df=expense_run_chase_df,
        value_col="expense",
        height=450,
        curve_tension=0.75,
    )

    income_run_chase_df = get_run_chase_df(
        df=df,
        value_col="income",
        max_date=max_data_date,
    )
    income_run_chase_chart = create_run_chase_chart(
        df=income_run_chase_df,
        value_col="income",
        height=450,
        curve_tension=0.75,
    )

    with st.container(border=True):
        st.altair_chart(
            bidirectional_chart,
            width="stretch",
        )

    col1, col2 = st.columns([1, 1])
    with col1, st.container(border=True):
        st.altair_chart(
            income_yoy_chart,
            width="stretch",
        )
    with col2, st.container(border=True):
        st.altair_chart(
            expense_yoy_chart,
            width="stretch",
        )

    with st.container(border=True):
        tab_expense, tab_income = st.tabs(["Expense Chase", "Income Chase"])
        with tab_expense:
            st.altair_chart(
                expense_run_chase_chart,
                width="stretch",
            )
        with tab_income:
            st.altair_chart(
                income_run_chase_chart,
                width="stretch",
            )

    with st.container(border=True):
        _, toggle_col = st.columns([5, 1], vertical_alignment="center")
        with toggle_col:
            dist_view = st.segmented_control(
                "Chart view",
                options=["Scatter", "Box Plot"],
                default="Scatter",
                label_visibility="collapsed",
                key="expense_dist_view",
            )
        expense_dist_chart = create_expense_scatter_chart(
            df=df,
            height=500,
            mode="box" if dist_view == "Box Plot" else "scatter",
        )
        st.altair_chart(
            expense_dist_chart,
            width="stretch",
        )

    st.markdown('<div style="height: 30px;"></div>', unsafe_allow_html=True)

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
