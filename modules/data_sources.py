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
        "expander_title": "Data Sources, Methodology & References",
        "registry_title": "**Source Registry**",
        "dict_title": "**Variable Dictionary**",
        "findings_title": "**Key Hydrogeological & Subsidence Context**",
        "refs_title": "**References**",
        "kpi_regions": "Analyzed Regions",
        "kpi_blind_spots": "Blind Spot Regions",
        "kpi_avg_coverage": "Avg. Data Coverage",
        "kpi_ref_region": "Reference Region",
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
            "missing_variables": "Missing Vars",
            "recommended_action": "Priority Action",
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
        "expander_title": "Veri Kaynakları, Bilimsel Arka Plan ve Kaynakça",
        "registry_title": "**Kaynak Kayıt Tablosu**",
        "dict_title": "**Değişken Sözlüğü**",
        "findings_title": "**Havza, Yeraltı Suyu ve Zemin Deformasyonu Özeti**",
        "refs_title": "**Kaynakça**",
        "kpi_regions": "İncelenen Bölge",
        "kpi_blind_spots": "Kör Nokta Bölgesi",
        "kpi_avg_coverage": "Ort. Veri Kapsamı",
        "kpi_ref_region": "Referans Bölge",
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
            "missing_variables": "Eksik Değişkenler",
            "recommended_action": "Öncelikli Aksiyon",
        },
    },
}

SCIENTIFIC_FINDINGS = {
    "TR": [
        "AFAD 2026 Obruk Duyarlılık Haritası güncellemelerinde havzada 739 (Konya 702, Karaman 29, Aksaray 8) ve devamında 741 obruk tespit edildiği; Konya'daki obrukların 380'inin kuyu tipi olduğu bildirilmektedir.",
        "Yoğun yeraltı suyu çekilmesi bazı kesimlerde son 30 yılda 50 metreye varan seviye düşüşlerine, akış yönü değişimlerine ve tuzlu su ilerlemesiyle tuzlanma riskine yol açmaktadır.",
        "PS-InSAR / SBAS ve GNSS çalışmaları, litolojik yapı (Kuvaterner çökelleri, karbonatlı/kırıntılı birimler) ve tarımsal sulama baskısına bağlı yüzey çökmelerini ve kuyu tipi obruk tetiklenmesini göstermektedir.",
    ],
    "EN": [
        "AFAD 2026 Sinkhole Susceptibility Map updates reported 739 sinkholes (Konya 702, Karaman 29, Aksaray 8) and subsequently 741 across the basin, with 380 well-type sinkholes noted in Konya.",
        "Intensive groundwater extraction has caused level drops reaching up to 50 m over 30 years in some areas, flow-direction shifts, and salinization risk from saline water intrusion.",
        "PS-InSAR / SBAS and GNSS observations link surface subsidence and well-type sinkhole triggers to lithology (Quaternary deposits, carbonate/clastic units) and agricultural water demand.",
    ],
}

REFERENCES = [
    "Anadolu Ajansı (AA) — 11 Ağustos 2026: AFAD'ın çalışmasında Konya Kapalı Havzası'nda 739 obruk tespit edildi.",
    "TRT Haber — 25 Eylül 2026: Obruk Duyarlılık Haritası'nda çalışmalar tamamlandı.",
    "Anadolu Ajansı (AA) — 27 Kasım 2026: Konya Kapalı Havzasında su çekilmesi tuzlanma riskini artırıyor.",
    "MTA Genel Müdürlüğü: Obruk Araştırmaları — Jeoloji Araştırmaları (mta.gov.tr).",
    "Geomatik Dergisi (2025, 10(3), 304–315): Konya İli Zemin Çökmelerinin PS-InSAR Yöntemi ile Değerlendirilmesi ve Litolojik Özelliklerle İlişkisi.",
    "Environmental Monitoring and Assessment (2021, 193(4):174): Monitoring of land subsidence due to excessive groundwater extraction using small baseline subset technique in Konya, Turkey.",
]

DEFAULT_SOURCE_REGISTRY = pd.DataFrame({
    "source": [
        "AFAD (2026 reported basin totals)",
        "Prototype Basin Sample Table",
        "MTA & Hydrogeological Literature",
        "DSİ Well / Groundwater Records",
    ],
    "type": [
        "Official Summary Context",
        "Sample / Test Dataset",
        "Scientific Reference",
        "Institutional Request Required",
    ],
    "verification_status": [
        "Referenced in header caption & findings",
        "Active prototype table",
        "Conceptual indicator & subsidence basis",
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
