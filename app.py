import streamlit as st

from modules.analysis import run_basin_analysis
from modules.data_loader import load_basin_data
from modules.data_sources import (
    REFERENCES,
    SCIENTIFIC_FINDINGS,
    TEXTS,
    load_data_dictionary,
    load_source_registry,
)
from modules.visualization import render_basin_map, translate_status

st.set_page_config(
    page_title="SINKHOLE BLINDSPOT",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.6rem;
            padding-bottom: 3.2rem;
        }
        [data-testid="stMetric"] {
            background-color: rgba(22, 27, 34, 0.85);
            border: 1px solid rgba(139, 92, 246, 0.25);
            border-radius: 10px;
            padding: 12px 16px;
        }
        [data-testid="stSidebar"] .stRadio > div {
            gap: 0.35rem;
        }
        .gen-pusula-badge {
            position: fixed;
            right: 18px;
            bottom: 14px;
            z-index: 9999;
            background: rgba(17, 24, 39, 0.88);
            color: #E5E7EB;
            border: 1px solid rgba(148, 163, 184, 0.35);
            border-radius: 999px;
            padding: 6px 12px;
            font-size: 12px;
            font-weight: 500;
            letter-spacing: 0.2px;
            backdrop-filter: blur(4px);
            pointer-events: none;
        }
    </style>
    <div class="gen-pusula-badge">-by Genç Pusula</div>
    """,
    unsafe_allow_html=True,
)

lang_choice = st.sidebar.radio(
    "Language / Dil",
    ["Türkçe", "English"],
    horizontal=True,
)
lang = "TR" if lang_choice == "Türkçe" else "EN"
t = TEXTS[lang]

st.title("SINKHOLE BLINDSPOT")
st.caption(t["caption"])

raw_df, data_source_label = load_basin_data()
regions = raw_df["region"].tolist() if not raw_df.empty else ["Karapinar"]

st.sidebar.divider()
st.sidebar.header(t["sidebar_header"])
ref_region = st.sidebar.selectbox(t["ref_label"], regions, index=0)

layer_keys = list(t["layers"].keys())
selected_layer_key = st.sidebar.radio(
    t["layer_label"],
    layer_keys,
    format_func=lambda k: t["layers"][k],
)

basemap_label = "Harita Altlığı" if lang == "TR" else "Basemap Style"
basemap_options = (
    ["Koyu (CartoDB)", "Açık (OpenStreetMap)"]
    if lang == "TR"
    else ["Dark (CartoDB)", "Light (OpenStreetMap)"]
)
selected_basemap = st.sidebar.selectbox(basemap_label, basemap_options, index=0)
dark_basemap = selected_basemap.startswith(("Koyu", "Dark"))

st.sidebar.divider()
st.sidebar.caption(f"{t['active_dataset']}: `{data_source_label}`")

analyzed_df = run_basin_analysis(raw_df, ref_region, lang=lang)

blind_spot_count = (
    int(analyzed_df["status"].astype(str).str.contains("Blind Spot", na=False).sum())
    if not analyzed_df.empty and "status" in analyzed_df.columns
    else 0
)

if not analyzed_df.empty and "data_coverage" in analyzed_df.columns:
    avg_num = int(round(float(analyzed_df["data_coverage"].mean())))
    avg_coverage = f"%{avg_num}" if lang == "TR" else f"{avg_num}%"
else:
    avg_coverage = "—"

k1, k2, k3, k4 = st.columns(4)
k1.metric(t["kpi_regions"], len(analyzed_df))
k2.metric(t["kpi_blind_spots"], blind_spot_count)
k3.metric(t["kpi_avg_coverage"], avg_coverage)
k4.metric(t["kpi_ref_region"], ref_region)

st.markdown("")

col1, col2 = st.columns([1.65, 1.35], gap="large")

with col1:
    render_basin_map(
        analyzed_df,
        layer_key=selected_layer_key,
        ref_region=ref_region,
        lang=lang,
        dark_basemap=dark_basemap,
        height=500,
    )

with col2:
    st.subheader(t["comparison_header"])
    if not analyzed_df.empty:
        display_df = analyzed_df.sort_values(
            by="susceptibility_score", ascending=False
        ).copy()
        display_df["status"] = display_df["status"].apply(
            lambda s: translate_status(s, lang)
        )

        display_cols = [
            "region",
            "status",
            "susceptibility_score",
            "similarity_score",
            "data_coverage",
            "missing_variables",
            "recommended_action",
        ]
        available_cols = [c for c in display_cols if c in display_df.columns]
        renamed_df = display_df[available_cols].rename(columns=t["table_cols"])

        st.dataframe(
            renamed_df,
            use_container_width=True,
            hide_index=True,
            height=330,
        )
    st.info(t["scientific_note"])

st.markdown("")

with st.expander(t["expander_title"], expanded=False):
    st.markdown(t["findings_title"])
    for item in SCIENTIFIC_FINDINGS.get(lang, SCIENTIFIC_FINDINGS["EN"]):
        st.markdown(f"- {item}")

    st.markdown(t["refs_title"])
    for ref in REFERENCES:
        st.markdown(f"- {ref}")

    st.divider()
    c_src, c_dict = st.columns(2, gap="large")
    with c_src:
        st.markdown(t["registry_title"])
        st.dataframe(load_source_registry(), use_container_width=True, hide_index=True)
    with c_dict:
        st.markdown(t["dict_title"])
        st.dataframe(load_data_dictionary(), use_container_width=True, hide_index=True)
