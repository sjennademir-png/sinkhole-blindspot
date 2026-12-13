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


def _classify_status(susceptibility: float, coverage: float) -> str:
    if susceptibility >= 0.70 and coverage < 80.0:
        return "Blind Spot: Priority Investigation"
    if susceptibility >= 0.70 and coverage >= 80.0:
        return "High Susceptibility / Monitored"
    if coverage < 80.0:
        return "Uncertain: Sparse Data"
    return "Low-Moderate Susceptibility"


def _build_action(status: str, missing_vars: list[str], lang: str = "TR") -> str:
    missing_str = ", ".join(missing_vars) if missing_vars else ("yok" if lang == "TR" else "none")
    if lang == "TR":
        if "Blind Spot" in status:
            return f"Öncelikli saha ve veri tamamlama (Eksik: {missing_str})"
        if "High Susceptibility" in status:
            return "Mevcut izleme ve deformasyon takibini sürdür"
        if "Uncertain" in status:
            return f"Eksik veri kapsamını gider ({missing_str})"
        return "Rutin havza izleme"

    if "Blind Spot" in status:
        return f"Prioritize field & data gap fill (Missing: {missing_str})"
    if "High Susceptibility" in status:
        return "Maintain active monitoring & deformation tracking"
    if "Uncertain" in status:
        return f"Expand data coverage (Missing: {missing_str})"
    return "Routine basin monitoring"


def run_basin_analysis(
    df: pd.DataFrame,
    ref_region: str,
    lang: str = "TR",
) -> pd.DataFrame:
    if df.empty:
        return df.copy()

    out = df.copy()

    if "susceptibility_score" not in out.columns:
        out["susceptibility_score"] = 0.50
    out["susceptibility_score"] = pd.to_numeric(
        out["susceptibility_score"], errors="coerce"
    ).fillna(0.50).clip(0.0, 1.0)

    available_cov_cols = [c for c in COVERAGE_COLS if c in out.columns]
    if available_cov_cols:
        non_missing_counts = out[available_cov_cols].notna().sum(axis=1)
        out["data_coverage"] = ((non_missing_counts / len(available_cov_cols)) * 100.0).round(0).astype(int)
    else:
        out["data_coverage"] = 100

    missing_lists: list[list[str]] = []
    for _, row in out.iterrows():
        missing_cols = [c for c in available_cov_cols if pd.isna(row[c])]
        missing_lists.append(missing_cols)

    out["missing_variables"] = [
        ", ".join(m) if m else ("—" if lang == "TR" else "None")
        for m in missing_lists
    ]
    out["missing_count"] = [len(m) for m in missing_lists]

    available_feat_cols = [c for c in FEATURE_COLS if c in out.columns]
    if available_feat_cols:
        feat_df = out[available_feat_cols].apply(pd.to_numeric, errors="coerce")
        col_means = feat_df.mean()
        filled_feat = feat_df.fillna(col_means).fillna(0.0)

        scaler = StandardScaler()
        scaled_feat = scaler.fit_transform(filled_feat)

        ref_mask = out["region"] == ref_region
        ref_idx = int(np.flatnonzero(ref_mask)[0]) if ref_mask.any() else 0
        sim_matrix = cosine_similarity(scaled_feat, scaled_feat[ref_idx : ref_idx + 1])
        # [-1, 1] araligindaki kosinus benzerligini [0, 100] skalasina cevirir
        out["similarity_score"] = (((sim_matrix[:, 0] + 1.0) / 2.0) * 100.0).round(1)
    else:
        out["similarity_score"] = 50.0

    out["status"] = [
        _classify_status(float(s), float(c))
        for s, c in zip(out["susceptibility_score"], out["data_coverage"])
    ]
    out["recommended_action"] = [
        _build_action(st, m_list, lang=lang)
        for st, m_list in zip(out["status"], missing_lists)
    ]

    return out
