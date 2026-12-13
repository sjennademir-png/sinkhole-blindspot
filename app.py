import streamlit as st

from modules.analysis import run_basin_analysis
from modules.data_loader import load_basin_data
from modules.data_sources import (
    TEXTS,
    load_data_dictionary,
    load_source_registry,
)
from modules.visualization import render_basin_map, translate_status

st.set_page_config(page_title="SINKHOLE INTELLIGENCE", layout="wide")

lang_choice = st.sidebar.radio("Language / Dil", ["Türkçe", "English"], horizontal=True)
lang = "TR" if lang_choice == "Türkçe" else "EN"
t = TEXTS[lang]

st.title("SINKHOLE INTELLIGENCE")
st.caption(t["caption"])

raw_df, data_source_label = load_basin_data()
regions = raw_df["region"].tolist() if not raw_df.empty else ["Karapinar"]

st.sidebar.header(t["sidebar_header"])
ref_region = st.sidebar.selectbox(t["ref_label"], regions, index=0)

layer_keys = list(t["layers"].keys())
selected_layer_key = st.sidebar.radio(
    t["layer_label"],
    layer_keys,
    format_func=lambda k: t["layers"][k],
)
st.sidebar.caption(f"{t['active_dataset']}: {data_source_label}")

analyzed_df = run_basin_analysis(raw_df, ref_region)

col1, col2 = st.columns([2, 1])

with col1:
    render_basin_map(
        analyzed_df,
        layer_key=selected_layer_key,
        ref_region=ref_region,
        lang=lang,
        height=480,
    )

with col2:
    st.subheader(t["comparison_header"])
    display_df = analyzed_df.sort_values(by="susceptibility_score", ascending=False).copy()
    display_df["status"] = display_df["status"].apply(lambda s: translate_status(s, lang))

    display_cols = [
        "region",
        "status",
        "susceptibility_score",
        "similarity_score",
        "data_coverage",
    ]
    available_cols = [c for c in display_cols if c in display_df.columns]
    renamed_df = display_df[available_cols].rename(columns=t["table_cols"])

    st.dataframe(
        renamed_df,
        use_container_width=True,
        hide_index=True,
    )
    st.info(t["scientific_note"])

with st.expander(t["expander_title"]):
    st.markdown(t["registry_title"])
    st.dataframe(load_source_registry(), use_container_width=True, hide_index=True)
    st.markdown(t["dict_title"])
    st.dataframe(load_data_dictionary(), use_container_width=True, hide_index=True)
