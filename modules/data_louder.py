import os
import numpy as np
import pandas as pd

REQUIRED_COLUMNS = [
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

NUMERIC_COLUMNS = [
    "lat",
    "lon",
    "rainfall_anomaly",
    "groundwater_change",
    "agriculture_intensity",
    "karst_index",
    "sinkhole_records",
    "susceptibility_score",
]


def default_konya_dataframe() -> pd.DataFrame:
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


def _clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()
    for col in NUMERIC_COLUMNS:
        if col in cleaned.columns:
            cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")
    cleaned["region"] = cleaned["region"].astype(str).str.strip()
    cleaned = cleaned.dropna(subset=["region", "lat", "lon", "susceptibility_score"]).reset_index(drop=True)
    return cleaned


def load_basin_data() -> tuple[pd.DataFrame, str]:
    if os.path.exists("data/konya_sample.csv"):
        df_csv = pd.read_csv("data/konya_sample.csv")
        if all(col in df_csv.columns for col in REQUIRED_COLUMNS):
            return _clean_dataframe(df_csv), "data/konya_sample.csv"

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
        if all(col in renamed.columns for col in REQUIRED_COLUMNS):
            return _clean_dataframe(renamed), "data/konya_ornek.csv"

    return _clean_dataframe(default_konya_dataframe()), "built-in prototype fallback"


