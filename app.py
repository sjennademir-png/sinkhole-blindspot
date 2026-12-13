import streamlit as st

from modules.analysis import run_basin_analysis
from modules.data_loader import load_basin_data
from modules.data_sources import (
    BASIN_CAPTION,
    SCIENTIFIC_NOTE,
    load_data_dictionary,
    load_source_registry,
)
from modules.visualization import render_basin_map

st.set_page_config(page_title="SINKHOLE INTELLIGENCE", layout="wide")

st.title("SINKHOLE INTELLIGENCE")
st.caption(BASIN_CAPTION)

raw_df, data_source_label = load_basin_data()
regions = raw_df["region"].tolist() if not raw_df.empty else ["Karapinar"]

st.sidebar.header("Analysis Controls")
ref_region = st.sidebar.selectbox("Select Reference Region", regions, index=0)
layer = st.sidebar.radio(
    "Map Layer",
    [
        "Blind Spot Status",
        "Condition Similarity (%)",
        "Susceptibility Score",
        "Data Coverage (%)",
    ],
)
st.sidebar.caption(f"Active Dataset: {data_source_label}")

analyzed_df = run_basin_analysis(raw_df, ref_region)

col1, col2 = st.columns([2, 1])

with col1:
    render_basin_map(analyzed_df, layer=layer, ref_region=ref_region, height=480)

with col2:
    st.subheader("Regional Comparison")
    display_cols = [
        "region",
        "status",
        "susceptibility_score",
        "similarity_score",
        "data_coverage",
    ]
    available_cols = [c for c in display_cols if c in analyzed_df.columns]
    st.dataframe(
        analyzed_df[available_cols].sort_values(by="susceptibility_score", ascending=False),
        use_container_width=True,
        hide_index=True,
    )
    st.info(SCIENTIFIC_NOTE)

with st.expander("Data Sources & Variable Dictionary"):
    st.markdown("**Source Registry**")
    st.dataframe(load_source_registry(), use_container_width=True, hide_index=True)
    st.markdown("**Variable Dictionary**")
    st.dataframe(load_data_dictionary(), use_container_width=True, hide_index=True)

