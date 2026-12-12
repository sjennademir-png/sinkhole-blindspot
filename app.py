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

@st.cache_data
def load_data():
    if os.path.exists("data/konya_sample.csv"):
        return pd.read_csv("data/konya_sample.csv")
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
        return df_tr.rename(columns=rename_map)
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


  
