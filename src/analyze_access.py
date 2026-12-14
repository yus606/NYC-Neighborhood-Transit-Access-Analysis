from pathlib import Path
import geopandas as gpd
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
import matplotlib.pyplot as plt

RAW = Path("data/raw")
OUT = Path("data/processed")
OUT.mkdir(parents=True, exist_ok=True)

def main():
    stops_path = RAW / "mta_bus_stops.geojson"
    nta_path = RAW / "nyc_2020_nta.geojson"
    if not stops_path.exists() or not nta_path.exists():
        raise FileNotFoundError("Run src/download_data.py first.")

    stops = gpd.read_file(stops_path)
    neighborhoods = gpd.read_file(nta_path)
    stops = stops[stops.geometry.notna()].copy()
    neighborhoods = neighborhoods[neighborhoods.geometry.notna()].copy()

    # Project to a local metric CRS before measuring distances and buffers.
    stops = stops.to_crs("EPSG:2263")
    neighborhoods = neighborhoods.to_crs("EPSG:2263")
    neighborhoods["centroid"] = neighborhoods.geometry.centroid
    centroids = neighborhoods.set_geometry("centroid")

    # Number of unique physical stop IDs within 800 metres of each centroid.
    stop_id_col = next((c for c in stops.columns if c.lower() in ["stop_id", "stopid"]), None)
    if stop_id_col:
        stops = stops.drop_duplicates(subset=[stop_id_col])
    else:
        stops = stops.drop_duplicates(subset=["geometry"])

    counts, nearest = [], []
    for point in centroids.geometry:
        distances = stops.geometry.distance(point)
        nearest.append(float(distances.min()) if len(distances) else np.nan)
        counts.append(int((distances <= 800).sum()))
    neighborhoods["stops_within_800m"] = counts
    neighborhoods["nearest_stop_m"] = nearest
    neighborhoods = neighborhoods.dropna(subset=["nearest_stop_m"]).copy()

    features = neighborhoods[["stops_within_800m", "nearest_stop_m"]].astype(float)
    scaler = StandardScaler()
    X = scaler.fit_transform(features)

    # Compare a few cluster sizes; silhouette is only computed when valid.
    scores = {}
    for k in [2, 3, 4, 5]:
        if len(neighborhoods) <= k:
            continue
        candidate = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = candidate.fit_predict(X)
        scores[k] = silhouette_score(X, labels)

    best_k = max(scores, key=scores.get) if scores else 3
    model = KMeans(n_clusters=best_k, random_state=42, n_init=10)
    neighborhoods["cluster"] = model.fit_predict(X)

    neighborhoods.drop(columns=["centroid"]).to_file(
        OUT / "neighborhood_transit_clusters.geojson", driver="GeoJSON"
    )
    summary = neighborhoods.groupby("cluster")[["stops_within_800m", "nearest_stop_m"]].mean()
    summary.to_csv(OUT / "cluster_summary.csv")
    pd.DataFrame({"k": list(scores.keys()), "silhouette_score": list(scores.values())}).to_csv(
        OUT / "cluster_comparison.csv", index=False
    )

    print("Cluster feature averages:")
    print(summary.round(1))
    print(f"Selected k={best_k}; outputs saved in {OUT}")

    ax = neighborhoods.plot(column="cluster", categorical=True, legend=True, figsize=(10, 10))
    ax.set_title("NYC neighborhood transit-access clusters")
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(OUT / "transit_access_clusters.png", dpi=180)
    plt.show()

if __name__ == "__main__":
    main()
