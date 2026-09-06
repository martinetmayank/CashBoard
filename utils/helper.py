import calendar

import pandas as pd


def create_monthly_df(
    df: pd.DataFrame,
    index_cols: list[str] | None = None,
) -> pd.DataFrame:
    if index_cols is None:
        index_cols = ["year", "month", "income"]

    month_df = df.groupby(index_cols).agg({"amount": "sum"}).reset_index()
    month_df["date"] = (
        month_df["year"].astype(str) + "-" + month_df["month"].astype(str).str.zfill(2)
    )
    monthly_expense_df = month_df[month_df["income"] == False].drop(columns=index_cols)
    monthly_income_df = month_df[month_df["income"] == True].drop(columns=index_cols)
    aggregated_df = pd.merge(
        monthly_expense_df,
        monthly_income_df,
        on=["date"],
        how="outer",
        suffixes=("_expense", "_income"),
    )
    aggregated_df = aggregated_df[["date", "amount_income", "amount_expense"]].fillna(0)
    aggregated_df.columns = aggregated_df.columns.str.replace("amount_", "")
    aggregated_df["date"] = pd.to_datetime(aggregated_df["date"])
    aggregated_df = aggregated_df.sort_values("date").reset_index(drop=True)  # type: ignore
    aggregated_df["month_label"] = aggregated_df["date"].dt.strftime("%b %Y")
    return aggregated_df


def get_yoy_df(
    df: pd.DataFrame,
    value_col: str,
    date_col: str = "date",
) -> pd.DataFrame:
    df = df.copy()

    df[date_col] = pd.to_datetime(df[date_col])

    if "year" not in df.columns:
        df["year"] = df[date_col].dt.year

    if "month" not in df.columns:
        df["month"] = df[date_col].dt.month

    pivot_df = df.pivot_table(
        index="month",
        columns="year",
        values=value_col,
        aggfunc="sum",
    )

    return pivot_df


def get_spends(
    df: pd.DataFrame,
    max_date: str | pd.Timestamp,
    decimal_places: int = 0,
) -> tuple[float, float, float]:
    if isinstance(max_date, str):
        max_date = pd.to_datetime(max_date)

    current_year = max_date.year
    this_year_agg_expenses = df.loc[
        (df["date"].dt.year == current_year) & (df["date"] <= max_date),
        "expense",
    ].sum()

    days_elapsed = (max_date - pd.Timestamp(current_year, 1, 1)).days + 1
    total_days_this_year = 366 if calendar.isleap(current_year) else 365

    average_expense_per_day = (
        this_year_agg_expenses / days_elapsed if days_elapsed > 0 else 0.0
    )
    estimated_expense_at_same_rate = average_expense_per_day * total_days_this_year

    return (
        average_expense_per_day,
        this_year_agg_expenses,
        estimated_expense_at_same_rate,
    )
