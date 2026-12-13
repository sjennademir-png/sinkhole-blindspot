import os
import numpy as np
import pandas as pd
import streamlit as st
import folium
from streamlit_folium import st_folium
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(page_title="SINKHOLE INTELLIGENCE", layout="wide")

st.title("SINKHOLE INTELLIGENCE")
st.caption(
    "Beyond the Headlines: Discovering the Unobserved — Konya Closed Basin Pilot "
    "(AFAD 2026 reported totals: Konya 702, Karaman 29, Aksaray 8; prototype sample/test table)"
)

FALLBACK_COLUMNS = [
    "region",
    "lat",
    "lon",
    "rainfall_anomaly",
    "groundwater_change",
    "agriculture_intensity",
    "karst_index",
    "sinkhole_records",
    "susceptibility_score",
]


def _default_df() -> pd.DataFrame:
    return pd.DataFrame({
        "region": ["Karapinar", "Eregli", "Cumra", "Emirgazi", "Karatay", "Cihanbeyli", "Kulu", "Altinekin"],
        "lat": [37.7167, 37.5133, 37.5731, 37.9022, 37.8746, 38.6531, 39.0919, 38.3069],
        "lon": [33.5500, 34.0467, 32.7744, 33.8372, 32.5022, 32.9244, 33.0794, 32.8686],
        "rainfall_anomaly": [-18.5, -14.2, -15.0, -17.8, -13.5, -16.1, -12.0, -15.4],
        "groundwater_change": [-2.4, -1.9, -2.1, np.nan, -1.6, np.nan, -1.1, -1.8],
        "agriculture_intensity": [0.82, 0.78, 0.88, 0.75, 0.70, 0.80, 0.72, 0.84],
        "karst_index": [0.91, 0.74, 0.68, 0.85, 0.62, 0.79, 0.55, 0.71],
        "sinkhole_records": [45, 12, 8, np.nan, 5, np.nan, 1, 3],
        "susceptibility_score": [0.92, 0.78, 0.75, 0.81, 0.66, 0.77, 0.52, 0.71],
    })


@st.cache_data
def load_data() -> pd.DataFrame:
    if os.path.exists("data/konya_sample.csv"):
        df_csv = pd.read_csv("data/konya_sample.csv")
        if all(col in df_csv.columns for col in FALLBACK_COLUMNS):
            return df_csv
    if os.path.exists("data/konya_ornek.csv"):
        df_tr = pd.read_csv("data/konya_ornek.csv")
        rename_map = {
            "bolge": "region",
            "enlem": "lat",
            "boylam": "lon",
            "yagis_farki": "rainfall_anomaly",
            "yeralti_su_degisimi": "groundwater_change",
            "tarim_yogunlugu": "agriculture_intensity",
            "karst_orani": "karst_index",
            "obruk_kaydi": "sinkhole_records",
            "duyarlilik_skoru": "susceptibility_score",
        }
        renamed = df_tr.rename(columns=rename_map)
        if all(col in renamed.columns for col in FALLBACK_COLUMNS):
            return renamed
    return _default_df()


df = load_data().copy()

numeric_cols = [
    "lat",
    "lon",
    "rainfall_anomaly",
    "groundwater_change",
    "agriculture_intensity",
    "karst_index",
    "sinkhole_records",
    "susceptibility_score",
]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=["region", "lat", "lon", "susceptibility_score"]).reset_index(drop=True)

feature_cols = ["rainfall_anomaly", "groundwater_change", "agriculture_intensity", "karst_index"]
coverage_cols = [
    "rainfall_anomaly",
    "groundwater_change",
    "agriculture_intensity",
    "karst_index",
    "sinkhole_records",
]

df["data_coverage"] = ((1.0 - df[coverage_cols].isna().mean(axis=1)) * 100).round(0).astype(int)

st.sidebar.header("Analysis Controls")
ref_region = st.sidebar.selectbox("Select Reference Region", df["region"].tolist(), index=0)
layer = st.sidebar.radio(
    "Map Layer",
    ["Blind Spot Status", "Condition Similarity (%)", "Susceptibility Score", "Data Coverage (%)"],
)

filled = df[feature_cols].fillna(df[feature_cols].median())
scaled = StandardScaler().fit_transform(filled)
ref_idx = int(df.index[df["region"] == ref_region][0])
sims = cosine_similarity(scaled, scaled[ref_idx : ref_idx + 1]).flatten()
df["similarity_score"] = np.clip(np.round(sims * 100, 1), 0, 100)


def classify_status(row: pd.Series) -> str:
    high_susceptibility = row["susceptibility_score"] >= 0.70
    sufficient_data = row["data_coverage"] >= 80
    if high_susceptibility and not sufficient_data:
        return "Blind Spot: Priority Investigation"
    if high_susceptibility and sufficient_data:
        return "High Susceptibility / Monitored"
    if not sufficient_data:
        return "Uncertain: Sparse Data"
    return "Low-Moderate Susceptibility"


df["status"] = df.apply(classify_status, axis=1)


def pick_color(row: pd.Series) -> str:
    if layer == "Blind Spot Status":
        if "Blind Spot" in row["status"]:
            return "purple"
        if "High Susceptibility" in row["status"]:
            return "red"
        return "blue"
    if layer == "Condition Similarity (%)":
        return "orange" if row["similarity_score"] >= 75 else "green"
    if layer == "Susceptibility Score":
        return "red" if row["susceptibility_score"] >= 0.75 else "green"
    return "darkred" if row["data_coverage"] < 80 else "green"


col1, col2 = st.columns([2, 1])

with col1:
    center_lat = float(df["lat"].mean()) if not df.empty else 38.1
    center_lon = float(df["lon"].mean()) if not df.empty else 33.3
    m = folium.Map(location=[center_lat, center_lon], zoom_start=8, tiles="OpenStreetMap")

    for _, row in df.iterrows():
        missing = [c for c in coverage_cols if pd.isna(row[c])]
        missing_text = ", ".join(missing) if missing else "None"
        sinkhole_text = "N/A" if pd.isna(row["sinkhole_records"]) else str(int(row["sinkhole_records"]))
        popup_html = f"""
        <b>{row['region']}</b><br>
        Status: <b>{row['status']}</b><br>
        Susceptibility Score: {row['susceptibility_score']:.2f}<br>
        Similarity to {ref_region}: {row['similarity_score']}%<br>
        Data Coverage: {int(row['data_coverage'])}%<br>
        Sinkhole Records: {sinkhole_text}<br>
        Missing Variables: {missing_text}
        """
        folium.CircleMarker(
            location=[float(row["lat"]), float(row["lon"])],
            radius=13,
            color=pick_color(row),
            fill=True,
            fill_opacity=0.75,
            popup=folium.Popup(popup_html, max_width=280),
            tooltip=f"{row['region']} — {row['status']}",
        ).add_to(m)

    st_folium(m, use_container_width=True, height=480)

with col2:
    st.subheader("Regional Comparison")
    st.dataframe(
        df[["region", "status", "susceptibility_score", "similarity_score", "data_coverage"]]
        .sort_values(by="susceptibility_score", ascending=False),
        use_container_width=True,
        hide_index=True,
    )
    st.info(
        "**Scientific Note:** Similarity reflects feature similarity to the reference region, "
        "not sinkhole probability. Purple 'Blind Spot' regions indicate elevated susceptibility "
        "indicators paired with incomplete data coverage—prioritized for further investigation rather "
        "than assumed high hazard."
    )
