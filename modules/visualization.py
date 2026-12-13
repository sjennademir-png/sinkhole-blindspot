import folium
import pandas as pd
from streamlit_folium import st_folium

from modules.analysis import COVERAGE_COLS

STATUS_TR_MAP = {
    "Blind Spot: Priority Investigation": "Kör Nokta: Öncelikli İnceleme",
    "High Susceptibility / Monitored": "Yüksek Duyarlılık / İzleniyor",
    "Uncertain: Sparse Data": "Belirsiz: Seyrek Veri",
    "Low-Moderate Susceptibility": "Düşük-Orta Duyarlılık",
}

LEGEND_ITEMS = {
    "TR": {
        "status": [
            ("purple", "Kör Nokta (Yüksek Duyarlılık + Eksik Veri)"),
            ("red", "Yüksek Duyarlılık / İzleniyor"),
            ("blue", "Seyrek Veri / Düşük-Orta Duyarlılık"),
        ],
        "similarity": [
            ("orange", "Referansa Yüksek Benzerlik (≥ %75)"),
            ("green", "Orta / Düşük Benzerlik (< %75)"),
        ],
        "susceptibility": [
            ("red", "Yüksek Duyarlılık (≥ 0.75)"),
            ("green", "Düşük-Orta Duyarlılık (< 0.75)"),
        ],
        "coverage": [
            ("green", "Yüksek Veri Kapsamı (≥ %80)"),
            ("darkred", "Eksik / Düşük Veri Kapsamı (< %80)"),
        ],
    },
    "EN": {
        "status": [
            ("purple", "Blind Spot (High Susceptibility + Sparse Data)"),
            ("red", "High Susceptibility / Monitored"),
            ("blue", "Sparse Data / Low-Moderate Susceptibility"),
        ],
        "similarity": [
            ("orange", "High Similarity to Reference (≥ 75%)"),
            ("green", "Moderate / Low Similarity (< 75%)"),
        ],
        "susceptibility": [
            ("red", "High Susceptibility (≥ 0.75)"),
            ("green", "Low-Moderate Susceptibility (< 0.75)"),
        ],
        "coverage": [
            ("green", "High Data Coverage (≥ 80%)"),
            ("darkred", "Incomplete / Low Data Coverage (< 80%)"),
        ],
    },
}


def translate_status(status: str, lang: str = "TR") -> str:
    if lang == "TR":
        return STATUS_TR_MAP.get(str(status), str(status))
    return str(status)


def pick_marker_color(row: pd.Series, layer_key: str) -> str:
    if layer_key == "status":
        if "Blind Spot" in str(row["status"]):
            return "purple"
        if "High Susceptibility" in str(row["status"]):
            return "red"
        return "blue"
    if layer_key == "similarity":
        return "orange" if float(row["similarity_score"]) >= 75 else "green"
    if layer_key == "susceptibility":
        return "red" if float(row["susceptibility_score"]) >= 0.75 else "green"
    return "darkred" if int(row["data_coverage"]) < 80 else "green"


def _add_legend(m: folium.Map, layer_key: str, lang: str) -> None:
    title = "Harita Lejantı" if lang == "TR" else "Map Legend"
    items = LEGEND_ITEMS.get(lang, LEGEND_ITEMS["EN"]).get(layer_key, [])
    rows_html = "".join(
        f'<div style="display:flex;align-items:center;gap:8px;margin:4px 0;">'
        f'<span style="display:inline-block;width:11px;height:11px;border-radius:50%;'
        f'background:{color};border:1px solid #ffffff;"></span>'
        f'<span style="font-size:12px;color:#F3F4F6;">{label}</span></div>'
        for color, label in items
    )
    legend_html = f"""
    <div style="
        position: fixed;
        bottom: 18px;
        left: 18px;
        z-index: 9999;
        background: rgba(17, 24, 39, 0.90);
        border: 1px solid rgba(148, 163, 184, 0.35);
        border-radius: 8px;
        padding: 10px 12px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.45);
        backdrop-filter: blur(4px);
    ">
        <div style="font-size:12px;font-weight:700;color:#E5E7EB;margin-bottom:6px;">{title}</div>
        {rows_html}
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))


def render_basin_map(
    df: pd.DataFrame,
    layer_key: str,
    ref_region: str,
    lang: str = "TR",
    dark_basemap: bool = True,
    height: int = 500,
) -> None:
    # CartoDB API anahtari istediginden her iki secenekte de anahtarsiz altlik kullanilir
    tiles = "OpenStreetMap"

    if df.empty:
        m = folium.Map(location=[38.1, 33.3], zoom_start=8, tiles=tiles)
        _add_legend(m, layer_key, lang)
        st_folium(m, use_
