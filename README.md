# 📍 Cowork Finder

Find libraries and coworking spaces near you — filtered by wifi quality, outlets, hours, noise level, and cost.

## Features

- 🗺️ **Interactive map** (Folium/Streamlit) of libraries + coworking spaces
- 🔍 Filter by: wifi speed, outlet availability, noise level, hours, free vs paid
- 📍 Location-aware — uses your city or coordinates
- ⭐ Crowd-sourced data + Google Places API for live hours
- 📱 Mobile-friendly Streamlit UI

## Setup

```bash
git clone https://github.com/nki9i/cowork-finder
cd cowork-finder
pip install -r requirements.txt
export GOOGLE_PLACES_API_KEY=your_key_here  # optional, for live data
streamlit run app.py
```

## Data Sources

- **Google Places API** — coffee shops, libraries, coworking spaces
- **OpenStreetMap (Overpass API)** — free, no key required
- **Custom JSON** — add your own spots in `data/custom_spots.json`

## Add Your Own Spots

```json
[
  {
    "name": "Butler Library",
    "address": "116th St & Broadway, New York, NY",
    "lat": 40.8064,
    "lon": -73.9625,
    "wifi": "fast",
    "outlets": true,
    "noise": "quiet",
    "hours": "8am-midnight",
    "cost": "free",
    "notes": "Columbia ID required after hours"
  }
]
```

## Tech Stack

Python · Streamlit · Folium · requests · Google Places API · OpenStreetMap
