from __future__ import annotations

import io
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.cleaning import clean_dataframe, CleaningConfig, profile_dataframe
from src.reporting import build_excel_report, build_pdf_report

st.set_page_config(
    page_title="Data Cleaning & Reporting Automation",
    page_icon="🧹",
    layout="wide",
)

st.title("🧹 Data Cleaning & Reporting Automation")
st.caption("Upload a CSV or Excel file, clean it automatically, explore quality metrics, and export a report.")

with st.sidebar:
    st.header("Cleaning settings")
    duplicate_action = st.selectbox("Duplicate rows", ["Remove", "Keep"], index=0)
    missing_strategy = st.selectbox(
        "Missing-value strategy",
        ["Smart fill", "Drop rows with missing values", "Keep missing values"],
        index=0,
    )
    trim_text = st.checkbox("Trim extra spaces in text", value=True)
    standardize_text = st.checkbox("Standardize text case", value=False)
    date_conversion = st.checkbox("Detect and convert date columns", value=True)

uploaded = st.file_uploader("Upload a CSV or Excel workbook", type=["csv", "xlsx", "xls"])

def load_data(upload) -> pd.DataFrame:
    suffix = Path(upload.name).suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(upload)
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(upload)
    raise ValueError("Unsupported file type. Please upload CSV or Excel.")

if uploaded is None:
    st.info("No file uploaded yet. You can start with the built-in sample dataset.")
    sample_path = Path("data/sample_sales.csv")
    if st.button("Load sample dataset"):
        st.session_state["source_df"] = pd.read_csv(sample_path)
        st.session_state["source_name"] = sample_path.name
else:
    try:
        st.session_state["source_df"] = load_data(uploaded)
        st.session_state["source_name"] = uploaded.name
    except Exception as exc:
        st.error(f"Could not read the uploaded file: {exc}")

if "source_df" in st.session_state:
    source_df = st.session_state["source_df"].copy()
    config = CleaningConfig(
        remove_duplicates=(duplicate_action == "Remove"),
        missing_strategy=missing_strategy,
        trim_text=trim_text,
        standardize_text=standardize_text,
        convert_dates=date_conversion,
    )
    cleaned_df, cleaning_log = clean_dataframe(source_df, config)
    before_profile = profile_dataframe(source_df)
    after_profile = profile_dataframe(cleaned_df)

    st.subheader(f"Dataset: {st.session_state.get('source_name', 'Uploaded file')}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Original rows", f"{len(source_df):,}")
    c2.metric("Cleaned rows", f"{len(cleaned_df):,}", delta=f"{len(cleaned_df)-len(source_df):,}")
    c3.metric("Columns", f"{len(cleaned_df.columns):,}")
    c4.metric("Duplicates removed", f"{cleaning_log['duplicates_removed']:,}")

    tab1, tab2, tab3, tab4 = st.tabs(["Data preview", "Data quality", "Cleaning log", "Export reports"])
    with tab1:
        st.markdown("**Original data**")
        st.dataframe(source_df.head(100), use_container_width=True)
        st.markdown("**Cleaned data**")
        st.dataframe(cleaned_df.head(100), use_container_width=True)

    with tab2:
        left, right = st.columns(2)
        with left:
            st.markdown("**Missing values before cleaning**")
            missing_before = before_profile[["column", "missing_count"]].sort_values("missing_count", ascending=False)
            st.dataframe(missing_before, use_container_width=True, hide_index=True)
        with right:
            st.markdown("**Missing values after cleaning**")
            missing_after = after_profile[["column", "missing_count"]].sort_values("missing_count", ascending=False)
            st.dataframe(missing_after, use_container_width=True, hide_index=True)

        chart_data = after_profile.sort_values("missing_count", ascending=False)
        if not chart_data.empty:
            fig = px.bar(chart_data, x="column", y="missing_count", title="Missing values by column after cleaning")
            st.plotly_chart(fig, use_container_width=True)

        numeric_cols = cleaned_df.select_dtypes(include="number").columns.tolist()
        if numeric_cols:
            selected_numeric = st.selectbox("Choose a numeric column for distribution", numeric_cols)
            fig_hist = px.histogram(cleaned_df, x=selected_numeric, title=f"Distribution of {selected_numeric}")
            st.plotly_chart(fig_hist, use_container_width=True)

    with tab3:
        st.json(cleaning_log)
        st.dataframe(
            pd.DataFrame([
                {"Metric": "Rows before", "Value": len(source_df)},
                {"Metric": "Rows after", "Value": len(cleaned_df)},
                {"Metric": "Duplicates removed", "Value": cleaning_log["duplicates_removed"]},
                {"Metric": "Missing cells before", "Value": cleaning_log["missing_cells_before"]},
                {"Metric": "Missing cells after", "Value": cleaning_log["missing_cells_after"]},
            ]),
            use_container_width=True,
            hide_index=True,
        )

    with tab4:
        st.write("Download the cleaned dataset and an audit-ready summary report.")
        csv_bytes = cleaned_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button("Download cleaned CSV", csv_bytes, "cleaned_data.csv", "text/csv")
        excel_bytes = build_excel_report(source_df, cleaned_df, cleaning_log, before_profile, after_profile)
        st.download_button(
            "Download Excel report",
            excel_bytes,
            "data_cleaning_report.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        pdf_bytes = build_pdf_report(
            st.session_state.get("source_name", "Uploaded dataset"),
            cleaning_log,
            before_profile,
            after_profile,
        )
        st.download_button("Download PDF summary", pdf_bytes, "data_cleaning_summary.pdf", "application/pdf")
else:
    st.markdown("### What this app does")
    st.markdown(
        "- Detects missing values and duplicate records\n"
        "- Fills numeric and categorical gaps using configurable rules\n"
        "- Trims inconsistent whitespace and optionally normalizes text case\n"
        "- Detects date-like columns\n"
        "- Produces downloadable CSV, Excel, and PDF reports"
    )
