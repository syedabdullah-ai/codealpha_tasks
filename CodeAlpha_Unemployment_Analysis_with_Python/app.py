import streamlit as st
import pandas as pd
from pathlib import Path

from analysis import clean_data, regional_summary, monthly_summary, matched_comparison, RATE, PARTICIPATION, AREA

st.set_page_config(page_title="Unemployment Analysis Dashboard", page_icon="📊", layout="wide")
st.markdown("""
<style>
[data-testid="stMetric"] {border:1px solid #276d61; border-radius:14px; padding:.9rem; min-width:0}
[data-testid="stMetricLabel"] {white-space:normal; overflow-wrap:anywhere}
.analysis-header {padding:1.7rem 1.9rem; border:1px solid #2b795f; border-radius:20px;
    color:white;background:linear-gradient(135deg,#103d3b,#1d6556);margin-bottom:1.3rem}
.analysis-kicker {font-size:.78rem;letter-spacing:.12em;text-transform:uppercase;opacity:.87}
.analysis-title {font-size:clamp(1.55rem,4vw,2.8rem);font-weight:800;margin:.2rem 0}
.analysis-subtitle {max-width:62ch;font-size:1rem;opacity:.96}
</style>
<div class="analysis-header"><div class="analysis-kicker">Exploratory data analysis / India</div>
<div class="analysis-title">Unemployment observatory</div>
<div class="analysis-subtitle">Explore monthly regional observations, data quality, and changes across the 2020 period. This is a descriptive educational analysis, not a national unemployment estimate.</div></div>
""", unsafe_allow_html=True)

default_file = Path(__file__).with_name("Unemployment_Rate_upto_11_2020.csv")
with st.sidebar:
    st.header("Data workspace")
    uploaded = st.file_uploader("Upload unemployment CSV", type=["csv"])
    source = uploaded.name if uploaded is not None else default_file.name
    st.caption("Use the original bundled dataset or a CSV with the same columns.")
try:
    raw = pd.read_csv(uploaded if uploaded is not None else default_file)
    data, quality = clean_data(raw)
except (OSError, ValueError, pd.errors.ParserError) as exc:
    st.error(f"Could not analyse this dataset: {exc}")
    st.stop()

if data.empty:
    st.warning("No valid region, month and unemployment-rate observations remain.")
    st.stop()

with st.sidebar:
    st.caption(f"Active dataset: {source}")
    areas = sorted(data[AREA].dropna().unique().tolist())
    selected_areas = st.multiselect("Areas", areas, help="Leave empty for all areas.")
    area_data = data[data[AREA].isin(selected_areas)] if selected_areas else data
    regions = sorted(area_data["Region"].dropna().unique().tolist())
    selected_regions = st.multiselect("Regions", regions, help="Leave empty for all regions.")
    filtered = area_data[area_data["Region"].isin(selected_regions)] if selected_regions else area_data
    if not filtered.empty:
        months = sorted(filtered["Month"].unique())
        if len(months) > 1:
            date_start, date_end = st.select_slider("Month range", options=months,
                value=(months[0], months[-1]), format_func=lambda x: pd.Timestamp(x).strftime("%b %Y"))
            filtered = filtered[filtered["Month"].between(date_start, date_end)]

if filtered.empty:
    st.warning("No observations match these filters.")
    st.stop()

region = regional_summary(filtered)
monthly = monthly_summary(filtered)
metrics = st.columns(4)
metrics[0].metric("Mean observed rate", f"{filtered[RATE].mean():.2f}%")
metrics[1].metric("Highest observed rate", f"{filtered[RATE].max():.2f}%")
metrics[2].metric("Region-month records", f"{len(filtered):,}")
metrics[3].metric("Regions represented", f"{filtered['Region'].nunique():,}")
st.caption("All means are unweighted over the selected records. Employment counts are intentionally not summed across months: the same workers may be counted repeatedly.")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Overview", "Data quality", "Regional comparison", "Monthly trends", "Matched month comparison"])

with tab1:
    st.subheader("Selected observations")
    st.caption(f"{filtered['Month'].min():%b %Y} – {filtered['Month'].max():%b %Y}")
    st.dataframe(filtered, hide_index=True, width="stretch")
    st.download_button("Download filtered CSV", filtered.to_csv(index=False).encode("utf-8"),
                       file_name="unemployment_selected.csv", mime="text/csv")
    st.subheader("Data dictionary")
    st.markdown("- **Region** and **Area:** geographic labels from the supplied CSV.\n"
                "- **Estimated Unemployment Rate (%):** observed regional rate.\n"
                "- **Estimated Employed:** per-record estimate, not unique people across months.\n"
                "- **Labour participation rate (%):** observed regional participation rate.\n"
                "- **Month:** reporting month extracted from the date.")

with tab2:
    st.subheader("Data quality and cleaning")
    a,b,c,d=st.columns(4)
    a.metric("Raw rows",quality["raw_rows"])
    b.metric("Exact duplicates removed",quality["duplicates"])
    c.metric("Invalid observations excluded",quality["excluded"])
    d.metric("Missing cells in raw CSV",quality["missing_cells"])
    st.dataframe(quality["missing_by_column"].rename("Missing cells").rename_axis("Column").reset_index(),
                 hide_index=True,width="stretch")
    st.caption("Dates and numeric fields were validated; records lacking a usable date, region or rate were excluded. Duplicate region-month keys are rejected instead of silently double counted.")
    with st.expander("Original CSV preview (before cleaning)"):
        st.dataframe(raw.head(10),hide_index=True,width="stretch")

with tab3:
    st.subheader("Mean observed rate by region")
    st.caption("A region's mean uses its recorded months, which may differ between regions. The table includes month counts.")
    st.bar_chart(region.set_index("Region")["Mean rate (%)"],horizontal=True)
    st.dataframe(region,hide_index=True,width="stretch",column_config={"Mean rate (%)":st.column_config.NumberColumn(format="%.2f%%")})
    if len(region)>1:
        st.info(f"Highest observed regional mean: {region.iloc[0]['Region']} ({region.iloc[0]['Mean rate (%)']:.2f}%). "
                f"Lowest: {region.iloc[-1]['Region']} ({region.iloc[-1]['Mean rate (%)']:.2f}%).")

with tab4:
    st.subheader("Monthly observed mean")
    st.line_chart(monthly.set_index("Month")["Mean rate (%)"])
    st.dataframe(monthly,hide_index=True,width="stretch",
                 column_config={"Mean rate (%)":st.column_config.NumberColumn(format="%.2f%%")})
    st.caption("Region coverage may vary by month. A change in the monthly mean can reflect different coverage as well as changing rates. Use the matched comparison for the same regions.")
    if filtered[AREA].notna().any():
        by_area=filtered.dropna(subset=[AREA]).groupby(["Month",AREA])[RATE].mean().unstack()
        st.subheader("Monthly unweighted mean by area")
        st.line_chart(by_area)

with tab5:
    st.subheader("Compare two months using the same regions")
    options=[pd.Timestamp(x) for x in sorted(filtered["Month"].unique())]
    if len(options)<2:
        st.info("Select at least two reporting months in the sidebar.")
    else:
        first_default=next((i for i,x in enumerate(options) if x==pd.Timestamp("2020-03-01")),0)
        second_default=next((i for i,x in enumerate(options) if x==pd.Timestamp("2020-04-01")),len(options)-1)
        c1,c2=st.columns(2)
        first=c1.selectbox("First month",options,index=first_default,format_func=lambda x:x.strftime("%b %Y"))
        second=c2.selectbox("Second month",options,index=second_default,format_func=lambda x:x.strftime("%b %Y"))
        if first==second:
            st.warning("Choose two different months.")
        else:
            result,pairs=matched_comparison(filtered,first,second)
            if result is None:
                st.info("No matching regions are represented in both months.")
            else:
                x1,x2,x3,x4=st.columns(4)
                x1.metric("Matched regions",result["matched_regions"])
                x2.metric(first.strftime("%b %Y"),f"{result['first']:.2f}%")
                x3.metric(second.strftime("%b %Y"),f"{result['second']:.2f}%")
                x4.metric("Change",f"{result['change']:+.2f} pp")
                st.bar_chart(pairs.set_index("Region")["Change (pp)"],horizontal=True)
                st.dataframe(pairs,hide_index=True,width="stretch")
                st.caption("Both rates are unweighted means for the same regions. The difference is in percentage points (pp), not relative percent. The observational comparison cannot establish what caused the change.")
st.divider()
st.caption("Educational project • Built with Streamlit and Pandas • Original notebook retained")
