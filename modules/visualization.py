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


def translate_status(status: str, lang: str = "EN") -> str:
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


def render_basin_map(
    df: pd.DataFrame,
    layer_key: str,
    ref_region: str,
    lang: str = "EN",
    height: int = 480,
) -> None:
    if df.empty:
        m = folium.Map(location=[38.1, 33.3], zoom_start=8, tiles="OpenStreetMap")
        st_folium(m, use_container_width=True, height=height)
        return

    center_lat = float(df["lat"].mean())
    center_lon = float(df["lon"].mean())
    m = folium.Map(location=[center_lat, center_lon], zoom_start=8, tiles="OpenStreetMap")

    for _, row in df.iterrows():
        missing = [c for c in COVERAGE_COLS if c in df.columns and pd.isna(row[c])]
        none_text = "Yok" if lang == "TR" else "None"
        missing_text = ", ".join(missing) if missing else none_text
        sinkhole_val = row.get("sinkhole_records", float("nan"))
        na_text = "Veri Yok" if lang == "TR" else "N/A"
        sinkhole_text = na_text if pd.isna(sinkhole_val) else str(int(sinkhole_val))
        display_status = translate_status(row["status"], lang)

        if lang == "TR":
            popup_html = f"""
            <b>{row['region']}</b><br>
            Durum: <b>{display_status}</b><br>
            Duyarlılık Skoru: {float(row['susceptibility_score']):.2f}<br>
            {ref_region} ile Benzerlik: %{row['similarity_score']}<br>
            Veri Kapsamı: %{int(row['data_coverage'])}<br>
            Obruk Kaydı: {sinkhole_text}<br>
            Eksik Değişkenler: {missing_text}
            """
        else:
            popup_html = f"""
            <b>{row['region']}</b><br>
            Status: <b>{display_status}</b><br>
            Susceptibility Score: {float(row['susceptibility_score']):.2f}<br>
            Similarity to {ref_region}: {row['similarity_score']}%<br>
            Data Coverage: {int(row['data_coverage'])}%<br>
            Sinkhole Records: {sinkhole_text}<br>
            Missing Variables: {missing_text}
            """

        folium.CircleMarker(
            location=[float(row["lat"]), float(row["lon"])],
            radius=13,
            color=pick_marker_color(row, layer_key),
            fill=True,
            fill_opacity=0.75,
            popup=folium.Popup(popup_html, max_width=280),
            tooltip=f"{row['region']} — {display_status}",
        ).add_to(m)

    st_folium(m, use_container_width=True, height=height)
