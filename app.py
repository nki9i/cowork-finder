"""
Cowork Finder — Streamlit App
Find libraries and coworking spaces near you.
"""
import json
import os
import requests
import streamlit as st
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="Cowork Finder", page_icon="📍", layout="wide")
st.title("📍 Cowork Finder")
st.caption("Find the perfect spot to work — filtered by wifi, outlets, noise, and more.")

# ── Sidebar filters ──────────────────────────────────────────────────────────
with st.sidebar:
    st.header("🔍 Filters")
    city = st.text_input("City / Neighborhood", "New York, NY")
    cost_filter = st.multiselect("Cost", ["free", "paid"], default=["free", "paid"])
    wifi_filter = st.multiselect("Wifi", ["fast", "moderate", "slow"], default=["fast", "moderate"])
    noise_filter = st.multiselect("Noise", ["quiet", "moderate", "loud"], default=["quiet", "moderate"])
    outlets_only = st.checkbox("Outlets required", value=False)
    show_osm = st.checkbox("Include OpenStreetMap results", value=True)


# ── Load custom spots ────────────────────────────────────────────────────────
def load_custom() -> list[dict]:
    path = os.path.join(os.path.dirname(__file__), "data", "custom_spots.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return []


# ── Fetch OpenStreetMap spots ────────────────────────────────────────────────
@st.cache_data(ttl=3600)
def fetch_osm(city: str) -> list[dict]:
    # Geocode city
    geo = requests.get(
        "https://nominatim.openstreetmap.org/search",
        params={"q": city, "format": "json", "limit": 1},
        headers={"User-Agent": "cowork-finder/1.0"},
        timeout=10,
    ).json()
    if not geo:
        return []

    lat, lon = float(geo[0]["lat"]), float(geo[0]["lon"])
    # Overpass query: libraries + coworking
    overpass_query = f"""
    [out:json][timeout:25];
    (
      node["amenity"="library"](around:5000,{lat},{lon});
      node["amenity"="coworking_space"](around:5000,{lat},{lon});
      node["office"="coworking"](around:5000,{lat},{lon});
    );
    out body;
    """
    try:
        r = requests.post(
            "https://overpass-api.de/api/interpreter",
            data={"data": overpass_query},
            timeout=20,
        )
        elements = r.json().get("elements", [])
    except Exception:
        return []

    spots = []
    for el in elements:
        tags = el.get("tags", {})
        spots.append({
            "name": tags.get("name", "Unnamed"),
            "address": tags.get("addr:street", ""),
            "lat": el.get("lat", lat),
            "lon": el.get("lon", lon),
            "wifi": "unknown",
            "outlets": None,
            "noise": "unknown",
            "hours": tags.get("opening_hours", "Unknown"),
            "cost": "free" if el.get("tags", {}).get("amenity") == "library" else "unknown",
            "notes": tags.get("description", ""),
        })
    return spots


# ── Apply filters ────────────────────────────────────────────────────────────
def apply_filters(spots: list[dict]) -> list[dict]:
    out = []
    for s in spots:
        if s["cost"] not in cost_filter and s["cost"] != "unknown":
            continue
        if s["wifi"] not in wifi_filter and s["wifi"] != "unknown":
            continue
        if s["noise"] not in noise_filter and s["noise"] != "unknown":
            continue
        if outlets_only and s.get("outlets") is False:
            continue
        out.append(s)
    return out


# ── Build map ────────────────────────────────────────────────────────────────
def build_map(spots: list[dict]) -> folium.Map:
    if spots:
        center = [spots[0]["lat"], spots[0]["lon"]]
    else:
        center = [40.7128, -74.0060]  # NYC default

    m = folium.Map(location=center, zoom_start=13, tiles="CartoDB positron")

    ICON_COLOR = {"free": "green", "paid": "blue", "unknown": "gray"}

    for s in spots:
        popup_html = f"""
        <b>{s['name']}</b><br>
        📶 Wifi: {s['wifi']}<br>
        🔌 Outlets: {'Yes' if s.get('outlets') else 'Unknown'}<br>
        🔊 Noise: {s['noise']}<br>
        🕐 Hours: {s['hours']}<br>
        💰 Cost: {s['cost']}<br>
        📝 {s.get('notes', '')}
        """
        folium.Marker(
            location=[s["lat"], s["lon"]],
            popup=folium.Popup(popup_html, max_width=250),
            tooltip=s["name"],
            icon=folium.Icon(color=ICON_COLOR.get(s["cost"], "gray"), icon="laptop", prefix="fa"),
        ).add_to(m)

    return m


# ── Main ─────────────────────────────────────────────────────────────────────
all_spots = load_custom()
if show_osm:
    with st.spinner("Fetching nearby spaces..."):
        all_spots += fetch_osm(city)

filtered = apply_filters(all_spots)

col1, col2 = st.columns([3, 1])
with col1:
    m = build_map(filtered)
    st_folium(m, width=None, height=500)

with col2:
    st.metric("Spots found", len(filtered))
    st.dataframe(
        [{"Name": s["name"], "Cost": s["cost"], "Wifi": s["wifi"]} for s in filtered],
        hide_index=True,
        use_container_width=True,
    )
