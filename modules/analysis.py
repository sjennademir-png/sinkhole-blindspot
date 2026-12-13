import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler

FEATURE_COLS = [
    "rainfall_anomaly",
    "groundwater_change",
    "agriculture_intensity",
    "karst_index",
]

COVERAGE_COLS = [
    "rainfall_anomaly",
    "groundwater_change",
    "agriculture_intensity",
    "karst_index",
    "sinkhole_records",
]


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


def run_basin_analysis(df: pd.DataFrame, ref_region: str) -> pd.DataFrame:
    analyzed = df.copy().reset_index(drop=True)
    if analyzed.empty:
        return analyzed

    analyzed["data_coverage"] = (
        ((1.0 - analyzed[COVERAGE_COLS].isna().mean(axis=1)) * 100).round(0).astype(int)
    )

    filled = analyzed[FEATURE_COLS].fillna(analyzed[FEATURE_COLS].median())
    scaled = StandardScaler().fit_transform(filled)

    matching_indices = analyzed.index[analyzed["region"] == ref_region].tolist()
    ref_idx = int(matching_indices[0]) if matching_indices else 0

    sims = cosine_similarity(scaled, scaled[ref_idx : ref_idx + 1]).flatten()
    analyzed["similarity_score"] = np.clip(np.round(sims * 100, 1), 0, 100)
    analyzed["status"] = analyzed.apply(classify_status, axis=1)
    return analyzed
