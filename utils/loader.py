from typing import Any

import pandas as pd
import streamlit as st


@st.cache_data
def load_data(file_source: Any) -> pd.DataFrame:
    if hasattr(file_source, "seek"):
        file_source.seek(0)

    df = pd.read_csv(file_source)
    df.columns = df.columns.str.lower().str.replace(" ", "_")
    cols_to_keep = [
        "account",
        "amount",
        "title",
        "date",
        "income",
        "category_name",
        "subcategory_name",
    ]
    cols_present = [c for c in cols_to_keep if c in df.columns]
    df = df[cols_present].copy()

    if "income" in df.columns:
        if df["income"].dtype == object:
            df["income"] = (
                df["income"]
                .astype(str)
                .str.strip()
                .str.lower()
                .isin(["true", "1", "t", "yes"])
            )
        else:
            df["income"] = df["income"].astype(bool)

    if "amount" in df.columns:
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0.0)

    df["date"] = pd.to_datetime(df["date"]).dt.normalize()  # type: ignore
    df = df.dropna(subset=["date"])
    df["month"] = df["date"].dt.month  # type: ignore
    df["year"] = df["date"].dt.year  # type: ignore
    return df  # type: ignore


def load_dashboard_data() -> pd.DataFrame | None:
    """Renders a collapsible upload container for Cashew CSV exports.
    Only loads data when explicitly uploaded by the user.
    """
    has_uploaded = (
        "csv_uploader" in st.session_state
        and st.session_state["csv_uploader"] is not None
    )

    with st.expander("📂 Upload Data (CSV)", expanded=not has_uploaded):
        uploaded_file = st.file_uploader(
            "Upload your Cashew CSV export",
            type=["csv"],
            key="csv_uploader",
            help="Select a CSV file exported from Cashew to view the dashboard.",
        )

    if uploaded_file is None:
        st.info(
            "👋 Welcome! Please upload a Cashew CSV export file above to view your metrics and charts."
        )
        return None

    try:
        df = load_data(uploaded_file)
        if df.empty:
            st.warning("The uploaded file does not contain any transaction records.")
            return None
        st.caption(
            f"📁 Displaying uploaded file: **{uploaded_file.name}** ({len(df):,} records)"
        )
        return df
    except Exception as e:  # noqa: BLE001
        st.error(f"Error reading uploaded file: {e}")
        return None
