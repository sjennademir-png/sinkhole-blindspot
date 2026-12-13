import os
import pandas as pd

BASIN_CAPTION = (
    "Beyond the Headlines: Discovering the Unobserved — Konya Closed Basin Pilot "
    "(AFAD 2026 reported totals: Konya 702, Karaman 29, Aksaray 8; prototype sample/test table)"
)

SCIENTIFIC_NOTE = (
    "**Scientific Note:** Similarity reflects feature similarity to the reference region, "
    "not sinkhole probability. Purple 'Blind Spot' regions indicate elevated susceptibility "
    "indicators paired with incomplete data coverage—prioritized for further investigation rather "
    "than assumed high hazard."
)

DEFAULT_SOURCE_REGISTRY = pd.DataFrame({
    "source": [
        "AFAD (2026 reported basin totals)",
        "Prototype Basin Sample Table",
        "Literature & Hydrogeological Context",
        "DSİ Well / Groundwater Records",
    ],
    "type": [
        "Official Summary Context",
        "Sample / Test Dataset",
        "Scientific Reference",
        "Institutional Request Required",
    ],
    "verification_status": [
        "Referenced in header caption",
        "Active prototype table",
        "Conceptual indicator basis",
        "Not directly embedded in prototype",
    ],
})

DEFAULT_DATA_DICTIONARY = pd.DataFrame({
    "column": [
        "rainfall_anomaly",
        "groundwater_change",
        "agriculture_intensity",
        "karst_index",
        "sinkhole_records",
        "susceptibility_score",
    ],
    "role": [
        "Feature & Coverage",
        "Feature & Coverage",
        "Feature & Coverage",
        "Feature & Coverage",
        "Coverage Only",
        "Status / Priority Score",
    ],
    "notes": [
        "Precipitation deviation indicator",
        "Groundwater level change (missing in sparse regions)",
        "Agricultural water/land intensity indicator",
        "Karst susceptibility indicator",
        "Reported sinkhole count (missing in sparse regions)",
        "Composite susceptibility indicator used for status rules",
    ],
})


def load_source_registry() -> pd.DataFrame:
    if os.path.exists("data/source_registry.csv"):
        df_src = pd.read_csv("data/source_registry.csv")
        if not df_src.empty:
            return df_src
    return DEFAULT_SOURCE_REGISTRY.copy()


def load_data_dictionary() -> pd.DataFrame:
    if os.path.exists("data/data_dictionary.csv"):
        df_dict = pd.read_csv("data/data_dictionary.csv")
        if not df_dict.empty:
            return df_dict
    return DEFAULT_DATA_DICTIONARY.copy()
