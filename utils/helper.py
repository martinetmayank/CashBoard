import calendar

import pandas as pd

from config.config import NUMBER_FORMAT


def _group_indian_int(int_str: str) -> str:
    """Formats a non-negative integer string using Indian digit grouping
    (e.g., '1234567' -> '12,34,567').
    """
    if len(int_str) <= 3:
        return int_str
    last_three = int_str[-3:]
    rest = int_str[:-3]
    groups: list[str] = []
    while len(rest) > 2:
        groups.append(rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.append(rest)
    groups.reverse()
    return f"{','.join(groups)},{last_three}"


def format_currency(
    value: float,
    decimals: int = 2,
    symbol: str = "₹",
    number_format: str | None = None,
) -> str:
    """Formats a number using either Indian or International grouping."""
    fmt = (number_format or NUMBER_FORMAT).lower()
    sign = "-" if value < 0 else ""
    abs_val = abs(float(value))

    if fmt == "indian":
        fixed = f"{abs_val:.{decimals}f}"
        if decimals > 0:
            int_part, frac_part = fixed.split(".")
            return f"{sign}{symbol}{_group_indian_int(int_part)}.{frac_part}"
        return f"{sign}{symbol}{_group_indian_int(fixed)}"

    return f"{sign}{symbol}{abs_val:,.{decimals}f}"


def format_compact_currency(
    value: float,
    symbol: str = "₹",
    number_format: str | None = None,
) -> str:
    """Formats a currency value compactly (k/L/Cr for Indian, k/M/B for Intl)."""
    fmt = (number_format or NUMBER_FORMAT).lower()
    sign = "-" if value < 0 else ""
    abs_val = abs(float(value))

    if fmt == "indian":
        if abs_val >= 1e7:
            return f"{sign}{symbol}{abs_val / 1e7:.2f}Cr".replace(".00Cr", "Cr")
        if abs_val >= 1e5:
            return f"{sign}{symbol}{abs_val / 1e5:.1f}L".replace(".0L", "L")
        if abs_val >= 1e3:
            return f"{sign}{symbol}{abs_val / 1e3:.1f}k".replace(".0k", "k")
        return f"{sign}{symbol}{abs_val:,.0f}"

    if abs_val >= 1e9:
        return f"{sign}{symbol}{abs_val / 1e9:.2f}B".replace(".00B", "B")
    if abs_val >= 1e6:
        return f"{sign}{symbol}{abs_val / 1e6:.2f}M".replace(".00M", "M")
    if abs_val >= 1e3:
        return f"{sign}{symbol}{abs_val / 1e3:.1f}k".replace(".0k", "k")
    return f"{sign}{symbol}{abs_val:,.0f}"


def get_axis_label_expr(
    prefix: str = "",
    number_format: str | None = None,
) -> str:
    """Returns a Vega `labelExpr` matching the configured number format."""
    fmt = (number_format or NUMBER_FORMAT).lower()
    pfx = f"'{prefix}' + " if prefix else ""
    sign_expr = "(datum.value < 0 ? '-' : '')"

    if fmt == "indian":
        body = (
            "abs(datum.value) >= 10000000 ? "
            "format(abs(datum.value) / 10000000, '.2~f') + 'Cr' "
            ": abs(datum.value) >= 100000 ? "
            "format(abs(datum.value) / 100000, '.2~f') + 'L' "
            ": abs(datum.value) >= 1000 ? "
            "format(abs(datum.value) / 1000, '.2~f') + 'k' "
            ": format(abs(datum.value), '.0f')"
        )
    else:
        body = (
            "abs(datum.value) >= 1000000000 ? "
            "format(abs(datum.value) / 1000000000, '.2~f') + 'B' "
            ": abs(datum.value) >= 1000000 ? "
            "format(abs(datum.value) / 1000000, '.2~f') + 'M' "
            ": abs(datum.value) >= 1000 ? "
            "format(abs(datum.value) / 1000, '.2~f') + 'k' "
            ": format(abs(datum.value), '.0f')"
        )

    return f"{sign_expr} + {pfx}({body})"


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


def get_run_chase_df(
    df: pd.DataFrame,
    value_col: str = "expense",
    max_date: pd.Timestamp | None = None,
) -> pd.DataFrame:
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"]).dt.normalize()
    if "year" not in df.columns:
        df["year"] = df["date"].dt.year
    if "month" not in df.columns:
        df["month"] = df["date"].dt.month

    if max_date is None:
        max_date = df["date"].max()

    is_income = value_col.lower() in ["income", "earning", "earnings"]
    filtered_df = df[df["income"] == is_income].copy()
    filtered_df["amount"] = (
        pd.to_numeric(filtered_df["amount"], errors="coerce").fillna(0.0).abs()
    )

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

    if filtered_df.empty:
        return pd.DataFrame(
            columns=[
                "year",
                "month",
                "month_label",
                "monthly_amount",
                "cum_amount",
            ]
        )

    records: list[pd.DataFrame] = []
    unique_years = sorted(filtered_df["year"].unique())

    for year in unique_years:
        ydf = filtered_df[filtered_df["year"] == year]
        end_month = max_date.month if year == max_date.year else 12

        monthly_series = ydf.groupby("month")["amount"].sum()
        month_idx = pd.Index(range(1, end_month + 1), name="month")
        monthly_df = monthly_series.reindex(month_idx, fill_value=0.0).reset_index()
        monthly_df.columns = ["month", "monthly_amount"]
        monthly_df["month_label"] = monthly_df["month"].map(month_names)
        monthly_df["cum_amount"] = monthly_df["monthly_amount"].cumsum()
        monthly_df["year"] = str(year)
        records.append(monthly_df)

    if not records:
        return pd.DataFrame(
            columns=[
                "year",
                "month",
                "month_label",
                "monthly_amount",
                "cum_amount",
            ]
        )

    return pd.concat(records, ignore_index=True)


def get_category_breakdown_df(
    df: pd.DataFrame,
    is_income: bool = False,
    month_label: str | None = None,
    years: list[int] | None = None,
    max_slices: int = 8,
) -> pd.DataFrame:
    """Aggregates positive amounts by category for all time, selected `years`,
    or a single month (`"%b %Y"`), sorted descending with `"Others"` placed
    last and an explicit 1-based `rank` so donut slices start at 12 o'clock
    and proceed clockwise.
    """
    out_cols = ["category", "amount", "share", "share_fmt", "amount_fmt", "rank"]
    if df.empty:
        return pd.DataFrame(columns=out_cols)

    work_df = df.copy()
    if "income" in work_df.columns:
        work_df = work_df[work_df["income"].astype(bool) == is_income].copy()

    dates = pd.to_datetime(work_df["date"])
    if month_label is not None:
        work_df = work_df[dates.dt.strftime("%b %Y") == month_label].copy()
    elif years is not None:
        if len(years) == 0:
            return pd.DataFrame(columns=out_cols)
        work_df = work_df[dates.dt.year.isin(years)].copy()

    work_df["amount"] = (
        pd.to_numeric(work_df["amount"], errors="coerce").fillna(0.0).abs()
    )
    work_df = work_df[work_df["amount"] > 0].copy()

    if work_df.empty:
        return pd.DataFrame(columns=out_cols)

    if "category_name" in work_df.columns:
        cats = work_df["category_name"].fillna("").astype(str).str.strip()
        work_df["category"] = cats.where(cats != "", "Uncategorized")
    else:
        work_df["category"] = "All"

    grouped = (
        work_df.groupby("category", as_index=False)
        .agg({"amount": "sum"})
        .sort_values("amount", ascending=False)
        .reset_index(drop=True)
    )

    if len(grouped) > max_slices:
        top_n = max(max_slices - 1, 1)
        head_df = grouped.iloc[:top_n].copy()
        tail_sum = float(grouped.iloc[top_n:]["amount"].sum())

        other_mask = head_df["category"].str.lower() == "others"
        if other_mask.any():
            head_df.loc[other_mask, "amount"] += tail_sum
            grouped = head_df
        else:
            other_row = pd.DataFrame([{"category": "Others", "amount": tail_sum}])
            grouped = pd.concat([head_df, other_row], ignore_index=True)

    # Always keep largest named categories clockwise from 12 o'clock,
    # finishing the ring with "Others" right before 12 o'clock.
    is_other = grouped["category"].str.lower() == "others"
    main_part = grouped[~is_other].sort_values("amount", ascending=False)
    other_part = grouped[is_other]
    grouped = pd.concat([main_part, other_part], ignore_index=True)

    total = float(grouped["amount"].sum())
    grouped["share"] = grouped["amount"] / total if total > 0 else 0.0
    grouped["share_fmt"] = grouped["share"].map(lambda v: f"{v * 100:.1f}%")
    grouped["amount_fmt"] = grouped["amount"].map(format_currency)
    grouped["rank"] = range(1, len(grouped) + 1)
    return grouped[out_cols]
