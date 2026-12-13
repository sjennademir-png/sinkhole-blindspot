import os
import pandas as pd

TEXTS = {
    "EN": {
        "caption": (
            "Beyond the Headlines: Discovering the Unobserved — Konya Closed Basin Pilot "
            "(AFAD 2026 reported totals: Konya 702, Karaman 29, Aksaray 8; prototype sample/test table)"
        ),
        "scientific_note": (
            "**Scientific Note:** Similarity reflects feature similarity to the reference region, "
            "not sinkhole probability. Purple 'Blind Spot' regions indicate elevated susceptibility "
            "indicators paired with incomplete data coverage—prioritized for further investigation rather "
            "than assumed high hazard."
        ),
        "sidebar_header": "Analysis Controls",
        "ref_label": "Select Reference Region",
        "layer_label": "Map Layer",
        "active_dataset": "Active Dataset",
        "comparison_header": "Regional Comparison",
        "expander_title": "Data Sources & Variable Dictionary",
        "registry_title": "**Source Registry**",
        "dict_title": "**Variable Dictionary**",
        "layers": {
            "status": "Blind Spot Status",
            "similarity": "Condition Similarity (%)",
            "susceptibility": "Susceptibility Score",
            "coverage": "Data Coverage (%)",
        },
        "table_cols": {
            "region": "Region",
            "status": "Status",
            "susceptibility_score": "Susceptibility",
            "similarity_score": "Similarity (%)",
            "data_coverage": "Coverage (%)",
        },
    },
    "TR": {
        "caption": (
            "Manşetlerin Ötesinde: Gözlemlenmeyeni Keşfetmek — Konya Kapalı Havzası Pilotu "
            "(AFAD 2026 bildirilen toplamlar: Konya 702, Karaman 29, Aksaray 8; prototip örnek/test tablosu)"
        ),
        "scientific_note": (
            "**Bilimsel Not:** Benzerlik skoru, obruk oluşum olasılığını değil referans bölgeye olan "
            "çevresel özellik benzerliğini yansıtır. Mor renkli 'Kör Nokta' bölgeleri, yüksek duyarlılık "
            "göstergeleriyle birlikte eksik veri kapsamına sahip alanlardır; kesin yüksek tehlike varsayımı "
            "yerine öncelikli saha ve veri incelemesi için işaretlenmiştir."
        ),
        "sidebar_header": "Analiz Kontrolleri",
        "ref_label": "Referans Bölge Seçin",
        "layer_label": "Harita Katmanı",
        "active_dataset": "Aktif Veri Seti",
        "comparison_header": "Bölgesel Karşılaştırma",
        "expander_title": "Veri Kaynakları ve Değişken Sözlüğü",
        "registry_title": "**Kaynak Kayıt Tablosu**",
        "dict_title": "**Değişken Sözlüğü**",
        "layers": {
            "status": "Kör Nokta Durumu",
            "similarity": "Koşul Benzerliği (%)",
            "susceptibility": "Duyarlılık Skoru",
            "coverage": "Veri Kapsamı (%)",
        },
        "table_cols": {
            "region": "Bölge",
            "status": "Durum",
            "susceptibility_score": "Duyarlılık",
            "similarity_score": "Benzerlik (%)",
            "data_coverage": "Veri Kapsamı (%)",
        },
    },
}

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
