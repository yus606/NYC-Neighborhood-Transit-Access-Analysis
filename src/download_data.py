from pathlib import Path
import requests

RAW = Path("data/raw")
RAW.mkdir(parents=True, exist_ok=True)

DATASETS = {
    "mta_bus_stops.geojson": "https://data.ny.gov/api/v3/views/2ucp-7wg5/query.geojson?accessType=DOWNLOAD",
    "nyc_2020_nta.geojson": "https://data.cityofnewyork.us/api/v3/views/9nt8-h7nd/query.geojson?accessType=DOWNLOAD",
}

for filename, url in DATASETS.items():
    print(f"Downloading {filename} ...")
    response = requests.get(url, timeout=180)
    response.raise_for_status()
    path = RAW / filename
    path.write_bytes(response.content)
    print(f"Saved {path} ({len(response.content) / 1_000_000:.1f} MB)")
