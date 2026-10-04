import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="Unemployment Analysis Dashboard",
    page_icon="📊",
    layout="wide"
)

# ---------------------------------------------------------
# Custom styling
# ---------------------------------------------------------
st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        color: #6b7280;
        margin-bottom: 1.5rem;
    }
    .insight-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 14px;
        margin: 12px 0;
    }
    .insight-box {
        padding: 16px 18px;
        border-radius: 8px;
        background: #f5f7f6;
        border: 1px solid #dce5e0;
        border-left: 4px solid #27836f;
        min-width: 0;
    }
    .insight-box h4 {
        margin: 0 0 8px;
        color: #174d42;
    }
    .insight-box p {
        margin: 0;
        line-height: 1.55;
        color: #334155;
    }
    @media (max-width: 700px) {
        .insight-grid {
            grid-template-columns: 1fr;
        }
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# Helper functions
# ---------------------------------------------------------
REQUIRED_COLUMNS = [
    "Region",
    "Date",
    "Frequency",
    "Estimated Unemployment Rate (%)",
    "Estimated Employed",
    "Estimated Labour Participation Rate (%)",
    "Region.1",
    "longitude",
    "latitude"
]


def clean_data(df):
    """Apply the same cleaning/preprocessing used in the notebook."""
    df = df.copy()

    # Remove extra spaces from column names
    df.columns = df.columns.str.strip()

    # Convert Date to datetime
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")

        # Separate month and year
        df["Month"] = df["Date"].dt.month_name()
        df["Year"] = df["Date"].dt.year

    return df


def load_data():
    default_file = Path(__file__).resolve().parent / "Unemployment_Rate_upto_11_2020.csv"
    if default_file.exists():
        return pd.read_csv(default_file)

    return None


# ---------------------------------------------------------
# Header
# ---------------------------------------------------------
st.markdown(
    '<div class="main-title">📊 Unemployment Rate Analysis Dashboard</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">Interactive Streamlit UI based on the original EDA notebook</div>',
    unsafe_allow_html=True
)

# ---------------------------------------------------------
# Load dataset
# ---------------------------------------------------------
raw_data = load_data()

if raw_data is None:
    st.error(
        "Dataset not found. Place `Unemployment_Rate_upto_11_2020.csv` "
        "in the same folder as `app.py`."
    )
    st.stop()

# Keep a copy before preprocessing
original_data = raw_data.copy()

# Clean/preprocess
data = clean_data(raw_data)

# Check required columns
missing_columns = [col for col in REQUIRED_COLUMNS if col not in data.columns]

if missing_columns:
    st.error("The uploaded CSV does not match the expected dataset structure.")
    st.write("Missing columns:")
    st.write(missing_columns)
    st.stop()

# ---------------------------------------------------------
# Sidebar
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("### Unemployment / India")
    st.caption("Dashboard dataset snapshot")
    st.divider()
    st.metric("Observations", f"{len(data):,}")
    st.metric("Regions", data["Region"].nunique())
    st.caption(
        f"Coverage: {data['Date'].min():%b %Y} to {data['Date'].max():%b %Y}"
    )
    st.caption("Source: Unemployment_Rate_upto_11_2020.csv")

# ---------------------------------------------------------
# Top metrics
# ---------------------------------------------------------
avg_unemployment = data["Estimated Unemployment Rate (%)"].mean()
max_unemployment = data["Estimated Unemployment Rate (%)"].max()
total_employed = data["Estimated Employed"].sum()
regions_count = data["Region"].nunique()

m1, m2, m3, m4 = st.columns(4)

m1.metric("Average Unemployment", f"{avg_unemployment:.2f}%")
m2.metric("Highest Unemployment", f"{max_unemployment:.2f}%")
m3.metric("Total Estimated Employed", f"{total_employed:,.0f}")
m4.metric("Regions", f"{regions_count}")

st.divider()

# ---------------------------------------------------------
# Tabs
# ---------------------------------------------------------
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📋 Overview",
    "🧹 Cleaning",
    "🌍 Regional Analysis",
    "📈 Trend",
    "🦠 COVID-19 Impact",
    "💡 Insights"
])

# ---------------------------------------------------------
# TAB 1 - Overview
# ---------------------------------------------------------
with tab1:
    st.subheader("Dataset Overview")

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("#### First 5 Rows")
        st.dataframe(data.head(), use_container_width=True)

    with c2:
        st.markdown("#### Last 5 Rows")
        st.dataframe(data.tail(), use_container_width=True)

    st.markdown("#### Dataset Information")

    info_df = pd.DataFrame({
        "Property": [
            "Rows",
            "Columns",
            "Date Range",
            "Regions",
            "Missing Values",
            "Duplicate Rows"
        ],
        "Value": [
            len(data),
            len(data.columns),
            f"{data['Date'].min().date()} → {data['Date'].max().date()}",
            data["Region"].nunique(),
            int(data.isna().sum().sum()),
            int(data.duplicated().sum())
        ]
    })

    st.dataframe(info_df, use_container_width=True, hide_index=True)

    st.markdown("#### Column Data Types")
    dtype_df = pd.DataFrame({
        "Column": data.columns,
        "Data Type": data.dtypes.astype(str).values
    })
    st.dataframe(dtype_df, use_container_width=True, hide_index=True)

# ---------------------------------------------------------
# TAB 2 - Cleaning
# ---------------------------------------------------------
with tab2:
    st.subheader("Data Cleaning & Preprocessing")

    missing_values = data.isna().sum()
    duplicate_count = data.duplicated().sum()

    c1, c2 = st.columns(2)

    with c1:
        st.metric("Total Missing Values", int(missing_values.sum()))

    with c2:
        st.metric("Duplicate Rows", int(duplicate_count))

    st.markdown("#### Missing Values by Column")
    missing_df = missing_values.reset_index()
    missing_df.columns = ["Column", "Missing Values"]
    st.dataframe(missing_df, use_container_width=True, hide_index=True)

    st.markdown("#### Process Applied")
    st.success("Column names were stripped of extra spaces.")
    st.success("Date was converted to datetime format.")
    st.success("Month and Year were extracted from Date.")

    st.markdown("#### Processed Dataset")
    st.dataframe(data.head(10), use_container_width=True)

# ---------------------------------------------------------
# TAB 3 - Regional Analysis
# ---------------------------------------------------------
with tab3:
    st.subheader("Average Unemployment Rate by Region")

    region_summary = (
        data.groupby("Region")["Estimated Unemployment Rate (%)"]
        .mean()
        .reset_index()
        .sort_values(
            by="Estimated Unemployment Rate (%)",
            ascending=False
        )
    )

    st.dataframe(
        region_summary,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("#### Regional Comparison")

    fig, ax = plt.subplots(figsize=(12, 7))

    sns.barplot(
        data=region_summary,
        x="Estimated Unemployment Rate (%)",
        y="Region",
        ax=ax
    )

    ax.set_xlabel("Average Unemployment Rate (%)")
    ax.set_ylabel("Region")
    ax.set_title("Average Unemployment Rate by Region")

    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    # Optional filter
    st.markdown("#### Explore a Region")

    selected_region = st.selectbox(
        "Select Region",
        ["All Regions"] + sorted(data["Region"].unique().tolist())
    )

    if selected_region != "All Regions":
        region_data = data[data["Region"] == selected_region]

        c1, c2 = st.columns(2)

        with c1:
            st.metric(
                "Average Unemployment",
                f"{region_data['Estimated Unemployment Rate (%)'].mean():.2f}%"
            )

        with c2:
            st.metric(
                "Average Labour Participation",
                f"{region_data['Estimated Labour Participation Rate (%)'].mean():.2f}%"
            )

        st.dataframe(region_data, use_container_width=True)

# ---------------------------------------------------------
# TAB 4 - Overall Trend
# ---------------------------------------------------------
with tab4:
    st.subheader("Unemployment Rate Over Time")

    fig, ax = plt.subplots(figsize=(12, 6))

    sns.lineplot(
        data=data,
        x="Date",
        y="Estimated Unemployment Rate (%)",
        hue="Region.1",
        ax=ax
    )

    ax.set_title("Unemployment Rate Over Time by Region Area")
    ax.set_xlabel("Date")
    ax.set_ylabel("Unemployment Rate (%)")
    ax.legend(title="Region Area", bbox_to_anchor=(1.02, 1), loc="upper left")

    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    st.markdown("#### Filter Trend by Region Area")

    area_options = ["All"] + sorted(data["Region.1"].dropna().unique().tolist())
    selected_area = st.selectbox("Region Area", area_options)

    if selected_area != "All":
        filtered_data = data[data["Region.1"] == selected_area]
    else:
        filtered_data = data

    fig2, ax2 = plt.subplots(figsize=(12, 5))

    sns.lineplot(
        data=filtered_data,
        x="Date",
        y="Estimated Unemployment Rate (%)",
        hue="Region",
        ax=ax2
    )

    ax2.set_title(
        f"Unemployment Trend - {selected_area}"
        if selected_area != "All"
        else "Unemployment Trend - All Areas"
    )
    ax2.set_xlabel("Date")
    ax2.set_ylabel("Unemployment Rate (%)")

    st.pyplot(fig2, use_container_width=True)
    plt.close(fig2)

# ---------------------------------------------------------
# TAB 5 - COVID-19 Impact
# ---------------------------------------------------------
with tab5:
    st.subheader("COVID-19 Impact Analysis")

    monthly_summary = (
        data.groupby("Month")["Estimated Unemployment Rate (%)"]
        .mean()
        .reindex([
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ])
        .dropna()
        .reset_index()
    )

    st.markdown("#### Monthly Average Unemployment Rate")

    st.dataframe(
        monthly_summary,
        use_container_width=True,
        hide_index=True
    )

    fig, ax = plt.subplots(figsize=(12, 6))

    sns.barplot(
        data=monthly_summary,
        x="Month",
        y="Estimated Unemployment Rate (%)",
        ax=ax
    )

    ax.set_title("Monthly Average Unemployment Rate (Covid-19 Period)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Average Unemployment Rate (%)")
    ax.tick_params(axis="x", rotation=45)

    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

# ---------------------------------------------------------
# TAB 6 - Insights
# ---------------------------------------------------------
with tab6:
    st.subheader("Key Insights & Conclusions")

    highest_region_row = region_summary.iloc[0]
    lowest_region_row = region_summary.iloc[-1]
    regional_spread = (
        highest_region_row["Estimated Unemployment Rate (%)"]
        - lowest_region_row["Estimated Unemployment Rate (%)"]
    )

    insight_metric_1, insight_metric_2, insight_metric_3 = st.columns(3)
    insight_metric_1.metric(
        "Highest regional average",
        f"{highest_region_row['Estimated Unemployment Rate (%)']:.2f}%",
        str(highest_region_row["Region"])
    )
    insight_metric_2.metric(
        "Lowest regional average",
        f"{lowest_region_row['Estimated Unemployment Rate (%)']:.2f}%",
        str(lowest_region_row["Region"])
    )
    insight_metric_3.metric("Difference between regions", f"{regional_spread:.2f} pp")

    st.markdown(
        f"""
        <div class="insight-grid">
            <div class="insight-box">
                <h4>COVID-19 period</h4>
                <p>Unemployment rose around the 2020 lockdown period, showing the scale of the disruption across the recorded months.</p>
            </div>
            <div class="insight-box">
                <h4>Regional variation</h4>
                <p><b>{highest_region_row['Region']}</b> has the highest average rate, while <b>{lowest_region_row['Region']}</b> has the lowest in this dataset.</p>
            </div>
            <div class="insight-box">
                <h4>Policy direction</h4>
                <p>Targeted emergency support and access to remote-work infrastructure can help sectors with lower resilience during major economic disruptions.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("#### Highest Average Unemployment Regions")
    st.dataframe(
        region_summary.head(10),
        use_container_width=True,
        hide_index=True
    )

# ---------------------------------------------------------
# Footer
# ---------------------------------------------------------
st.divider()
st.caption("Unemployment Rate Analysis Dashboard • Built with Streamlit, Pandas, Matplotlib & Seaborn")