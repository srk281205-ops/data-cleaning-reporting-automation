from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd


@dataclass
class CleaningConfig:
    remove_duplicates: bool = True
    missing_strategy: str = "Smart fill"
    trim_text: bool = True
    standardize_text: bool = False
    convert_dates: bool = True


def profile_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Return per-column completeness and type metrics."""
    rows = []
    total = len(df)
    for column in df.columns:
        series = df[column]
        rows.append({
            "column": str(column),
            "dtype": str(series.dtype),
            "missing_count": int(series.isna().sum()),
            "missing_percent": round(float(series.isna().mean() * 100), 2) if total else 0.0,
            "unique_count": int(series.nunique(dropna=True)),
        })
    return pd.DataFrame(rows, columns=[
        "column", "dtype", "missing_count", "missing_percent", "unique_count"
    ])


def _smart_fill(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()
    for column in result.columns:
        series = result[column]
        if not series.isna().any():
            continue
        if pd.api.types.is_numeric_dtype(series):
            median = series.median()
            if pd.notna(median):
                result[column] = series.fillna(median)
        elif pd.api.types.is_datetime64_any_dtype(series):
            result[column] = series.fillna(series.mode().iloc[0]) if not series.mode().empty else series
        else:
            mode = series.mode(dropna=True)
            result[column] = series.fillna(mode.iloc[0] if not mode.empty else "Unknown")
    return result


def clean_dataframe(df: pd.DataFrame, config: CleaningConfig | None = None) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Clean a dataframe and return the result plus a transparent audit log."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas DataFrame")
    if df.columns.duplicated().any():
        raise ValueError("Input contains duplicate column names. Rename columns before cleaning.")

    config = config or CleaningConfig()
    result = df.copy()
    rows_before = len(result)
    missing_before = int(result.isna().sum().sum())
    duplicate_count = int(result.duplicated().sum()) if config.remove_duplicates else 0

    if config.remove_duplicates:
        result = result.drop_duplicates().copy()

    text_columns = result.select_dtypes(include=["object", "string"]).columns
    if config.trim_text:
        for column in text_columns:
            result[column] = result[column].map(
                lambda value: value.strip() if isinstance(value, str) else value
            )
    if config.standardize_text:
        for column in text_columns:
            result[column] = result[column].map(
                lambda value: value.title() if isinstance(value, str) else value
            )

    if config.convert_dates:
        for column in result.columns:
            if result[column].dtype == "object" and not result[column].dropna().empty:
                converted = pd.to_datetime(result[column], errors="coerce")
                valid_ratio = converted.notna().sum() / max(result[column].notna().sum(), 1)
                if valid_ratio >= 0.85:
                    result[column] = converted

    strategy = config.missing_strategy
    if strategy == "Smart fill":
        result = _smart_fill(result)
    elif strategy == "Drop rows with missing values":
        result = result.dropna().copy()
    elif strategy != "Keep missing values":
        raise ValueError(f"Unknown missing-value strategy: {strategy}")

    missing_after = int(result.isna().sum().sum())
    log = {
        "rows_before": int(rows_before),
        "rows_after": int(len(result)),
        "duplicates_removed": int(duplicate_count),
        "missing_cells_before": int(missing_before),
        "missing_cells_after": int(missing_after),
        "missing_strategy": strategy,
        "text_trimmed": bool(config.trim_text),
        "text_case_standardized": bool(config.standardize_text),
        "date_detection_enabled": bool(config.convert_dates),
    }
    return result.reset_index(drop=True), log
