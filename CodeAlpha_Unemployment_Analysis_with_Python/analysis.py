"""Auditable, descriptive analysis of regional monthly unemployment observations."""
import pandas as pd

RATE = "Estimated Unemployment Rate (%)"
EMPLOYED = "Estimated Employed"
PARTICIPATION = "Estimated Labour Participation Rate (%)"
AREA = "Region.1"
REQUIRED_COLUMNS = ["Region", "Date", RATE, EMPLOYED, PARTICIPATION, AREA]


def clean_data(raw):
    """Preserve raw input and return cleaned data plus quality counts."""
    data = raw.copy()
    data.columns = data.columns.astype(str).str.strip()
    if not data.columns.is_unique:
        raise ValueError("Column names must be unique.")
    missing = [column for column in REQUIRED_COLUMNS if column not in data]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    raw_rows = len(data)
    missing_cells = data.isna().sum()
    duplicates = int(data.duplicated().sum())
    data = data.drop_duplicates().copy()
    data["Date"] = pd.to_datetime(data["Date"], dayfirst=True, errors="coerce", format="mixed")
    for col in ["Region", AREA]:
        data[col] = data[col].astype("string").str.strip().replace("", pd.NA)
    for col in [RATE, EMPLOYED, PARTICIPATION]:
        data[col] = pd.to_numeric(data[col], errors="coerce")
    data[RATE] = data[RATE].where(data[RATE].between(0, 100))
    data[PARTICIPATION] = data[PARTICIPATION].where(data[PARTICIPATION].between(0, 100))
    data[EMPLOYED] = data[EMPLOYED].where(data[EMPLOYED].ge(0) & data[EMPLOYED].lt(float("inf")))
    usable = data["Region"].notna() & data["Date"].notna() & data[RATE].notna()
    excluded = int((~usable).sum())
    data = data.loc[usable].copy()
    data["Month"] = data["Date"].dt.to_period("M").dt.to_timestamp()
    # Each row should represent one region in one month. Reject ambiguous repeated
    # keys rather than weighting a region twice or accidentally discarding subareas.
    repeated = data.duplicated(["Region", "Month"], keep=False)
    if repeated.any():
        raise ValueError("Multiple records exist for the same region and month after exact duplicate removal. Resolve these ambiguous rows before analysis.")
    return data, {"raw_rows": raw_rows, "duplicates": duplicates, "excluded": excluded,
                  "missing_cells": int(missing_cells.sum()), "missing_by_column": missing_cells}


def regional_summary(data):
    return (data.groupby("Region", as_index=False)
            .agg(**{"Mean rate (%)": (RATE, "mean"), "Observed months": (RATE, "size")})
            .sort_values("Mean rate (%)", ascending=False))


def monthly_summary(data):
    return (data.groupby("Month", as_index=False)
            .agg(**{"Mean rate (%)": (RATE, "mean"), "Regions represented": ("Region", "nunique")})
            .sort_values("Month"))


def matched_comparison(data, first_month, second_month):
    """Compare the same regions in two months using unweighted rate means."""
    a, b = pd.Timestamp(first_month).to_period("M").to_timestamp(), pd.Timestamp(second_month).to_period("M").to_timestamp()
    if a == b:
        raise ValueError("Choose two different months.")
    first = data.loc[data["Month"] == a, ["Region", RATE]].rename(columns={RATE: "First rate (%)"})
    second = data.loc[data["Month"] == b, ["Region", RATE]].rename(columns={RATE: "Second rate (%)"})
    paired = first.merge(second, on="Region", how="inner", validate="one_to_one")
    paired["Change (pp)"] = paired["Second rate (%)"] - paired["First rate (%)"]
    paired = paired.sort_values("Change (pp)", ascending=False)
    if paired.empty:
        return None, paired
    return {"matched_regions": len(paired), "first": paired["First rate (%)"].mean(),
            "second": paired["Second rate (%)"].mean(), "change": paired["Change (pp)"].mean()}, paired
