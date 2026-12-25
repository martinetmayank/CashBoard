import pandas as pd
import streamlit as st

from config.colors import MUTED_TEXT_COLOR, PASTEL_GREEN, PASTEL_RED
from config.config import (
    CASHFLOW_DONUT_COL_RATIOS,
    DEFAULT_CHART_HEIGHT,
    DIST_TOGGLE_COL_RATIOS,
    DONUT_FILTER_COL_RATIOS,
    DONUT_HEIGHT,
    DONUT_LEGEND_COLUMNS,
    DONUT_MAX_SLICES,
    FOOTER_SPACER_HEIGHT,
    N_YEARS,
    PAGE_TITLE,
    RUN_CHASE_CURVE_TENSION,
    SCATTER_CHART_HEIGHT,
    SUMMARY_BOTTOM_PADDING,
    YOY_COL_RATIOS,
)
from plots import (
    build_donut_center_overlay_html,
    build_donut_header_html,
    build_donut_legend_html,
    create_bidirectional_bar_chart,
    create_category_donut_chart,
    create_expense_scatter_chart,
    create_run_chase_chart,
    create_yoy_bar_chart,
)
from utils.helper import (
    create_monthly_df,
    get_category_breakdown_df,
    get_run_chase_df,
    get_yoy_df,
)
from utils.loader import load_dashboard_data
from utils.metrics import create_spending_summary

st.set_page_config(
    page_title=PAGE_TITLE,
    layout="wide",
)


def main():
    df = load_dashboard_data()
    if df is None:
        return

    available_years = sorted(int(y) for y in df["year"].dropna().unique())
    active_years = available_years[-N_YEARS:] if N_YEARS > 0 else available_years
    df = df[df["year"].isin(active_years)].copy()
    if df.empty:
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
        bottom_padding=SUMMARY_BOTTOM_PADDING,
    )

    bidirectional_chart = create_bidirectional_bar_chart(
        month_df,
        ["income", "expense"],
        [PASTEL_GREEN, PASTEL_RED],
        height=DEFAULT_CHART_HEIGHT,
        title="Monthly Cash Flow (Income vs Expense)",
    )

    income_yoy_chart = create_yoy_bar_chart(
        income_yoy_df,
        value_name="income",
        height=DEFAULT_CHART_HEIGHT,
        title="Income Year-over-Year",
    )

    expense_yoy_chart = create_yoy_bar_chart(
        expense_yoy_df,
        value_name="expense",
        height=DEFAULT_CHART_HEIGHT,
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
        height=DEFAULT_CHART_HEIGHT,
        curve_tension=RUN_CHASE_CURVE_TENSION,
    )

    income_run_chase_df = get_run_chase_df(
        df=df,
        value_col="income",
        max_date=max_data_date,
    )
    income_run_chase_chart = create_run_chase_chart(
        df=income_run_chase_df,
        value_col="income",
        height=DEFAULT_CHART_HEIGHT,
        curve_tension=RUN_CHASE_CURVE_TENSION,
    )

    if "cashflow_chart_rev" not in st.session_state:
        st.session_state["cashflow_chart_rev"] = 0

    valid_months = set(month_df["month_label"].tolist())
    all_years = active_years

    if "donut_years_filter" in st.session_state:
        st.session_state["donut_years_filter"] = [
            y for y in st.session_state["donut_years_filter"] if y in all_years
        ]

    def _reset_cashflow_selection() -> None:
        st.session_state["cashflow_chart_rev"] += 1
        st.session_state["donut_years_filter"] = all_years

    col_flow, col_donut = st.columns(
        CASHFLOW_DONUT_COL_RATIOS, vertical_alignment="top", border=True
    )
    with col_flow:
        cashflow_event = st.altair_chart(
            bidirectional_chart,
            key=f"cashflow_chart_{st.session_state['cashflow_chart_rev']}",
            on_select="rerun",
            selection_mode="bar_select",
            width="stretch",
        )

    selected_month: str | None = None
    selected_type = "expense"
    if cashflow_event is not None and hasattr(cashflow_event, "selection"):
        selected_points = cashflow_event.selection.get("bar_select") or []
        if selected_points:
            cand_month = selected_points[-1].get("month_label")
            cand_type = selected_points[-1].get("type")
            if (
                isinstance(cand_month, str)
                and cand_month in valid_months
                and cand_type in ("income", "expense")
            ):
                selected_month = cand_month
                selected_type = cand_type

    is_income_donut = selected_type == "income"

    years_tooltip = ", ".join(str(y) for y in all_years)
    reset_help = f"Reset to all-time expenses ({years_tooltip})"

    with col_donut:
        filter_col, reset_col = st.columns(
            DONUT_FILTER_COL_RATIOS, vertical_alignment="center"
        )
        with filter_col:
            selected_years = st.multiselect(
                "Years",
                options=all_years,
                default=all_years,
                placeholder="Select years...",
                label_visibility="collapsed",
                disabled=selected_month is not None,
                key="donut_years_filter",
            )

        is_filtered = (selected_month is not None) or (
            len(selected_years) < len(all_years)
        )
        with reset_col:
            st.button(
                "Reset",
                icon=":material/restart_alt:",
                help=reset_help,
                key="reset_donut_btn",
                disabled=not is_filtered,
                on_click=_reset_cashflow_selection,
                width="stretch",
            )

        breakdown_df = get_category_breakdown_df(
            df=df,
            is_income=is_income_donut,
            month_label=selected_month,
            years=None if selected_month is not None else selected_years,
            max_slices=DONUT_MAX_SLICES,
        )

        donut_title = "Income Breakup" if is_income_donut else "Expense Breakup"
        if selected_month is not None:
            donut_subtitle = selected_month
        elif not selected_years:
            donut_subtitle = "No Year Selected"
        elif len(selected_years) == len(all_years):
            donut_subtitle = "All Years (Expenses)"
        else:
            years_text = ", ".join(str(y) for y in sorted(selected_years))
            donut_subtitle = f"{years_text} (Expenses)"

        donut_center = "Income" if is_income_donut else "Expenses"
        st.html(
            build_donut_header_html(
                title=donut_title,
                subtitle=donut_subtitle,
            )
        )
        with st.container(key="cb_donut_ring_box", gap=None):
            st.altair_chart(
                create_category_donut_chart(
                    breakdown_df=breakdown_df,
                    height=DONUT_HEIGHT,
                ),
                width="stretch",
            )
            st.html(
                build_donut_center_overlay_html(
                    breakdown_df=breakdown_df,
                    center_label=donut_center,
                    height=DONUT_HEIGHT,
                )
            )
        st.html(
            build_donut_legend_html(
                breakdown_df=breakdown_df,
                legend_columns=DONUT_LEGEND_COLUMNS,
            )
        )

    col1, col2 = st.columns(YOY_COL_RATIOS)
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
        _, toggle_col = st.columns(DIST_TOGGLE_COL_RATIOS, vertical_alignment="center")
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
            height=SCATTER_CHART_HEIGHT,
            mode="box" if dist_view == "Box Plot" else "scatter",
        )
        st.altair_chart(
            expense_dist_chart,
            width="stretch",
        )

    st.markdown(
        f'<div style="height: {FOOTER_SPACER_HEIGHT}px;"></div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div style="
            position: fixed;
            bottom: 0;
            left: 0;
            width: 100%;
            text-align: center;
            padding: 8px 0;
            color: {MUTED_TEXT_COLOR};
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
