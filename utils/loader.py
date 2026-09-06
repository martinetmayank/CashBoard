import pandas as pd
import streamlit as st


@st.cache_data
def load_data(file_path: str) -> pd.DataFrame:
    df = pd.read_csv(file_path)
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
    df = df[cols_to_keep].copy()
    df["date"] = pd.to_datetime(df["date"]).dt.normalize()  # type: ignore
    df["month"] = df["date"].dt.month  # type: ignore
    df["year"] = df["date"].dt.year  # type: ignore
    return df  # type: ignore
