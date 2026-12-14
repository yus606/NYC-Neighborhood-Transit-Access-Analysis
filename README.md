# NYC Neighborhood Transit Access Analysis

Geospatial clustering and accessibility analysis evaluating public transit coverage across New York City neighborhoods using K-Means clustering (`k=5`) on bus stop proximity and walking-distance density.

---

## Cluster Visualization

![NYC Transit Access Clusters](data/processed/transit_access_clusters.png)

---

## Key Findings (`k=5` Clusters)

Neighborhoods were segmented into five distinct transit-access tiers based on the number of bus stops within an **800-meter (~10-minute) walk** and the **distance to the nearest stop**:

| Cluster | Access Tier | Avg. Stops Within 800m | Avg. Distance to Nearest Stop | Interpretation |
| :---: | :--- | :---: | :---: | :--- |
| **4** | **Ultra-High Transit Core** | 45.0 | 117.5 m | Dense commercial/urban hubs with immediate multi-route access |
| **1** | **High Walkable Access** | 12.2 | 244.3 m | Well-served residential & mixed-use corridors |
| **3** | **Moderate Access** | 4.8 | 399.4 m | Standard neighborhood coverage (~5-minute walk to nearest stop) |
| **0** | **Low Access / Transit-Sparse** | 0.1 | 1,405.9 m | Peripheral areas requiring ~15–20 minute walks to reach service |
| **2** | **Transit Desert / Isolated** | 0.0 | 6,991.8 m | Outlying or non-residential zones far from regular MTA bus routes |

---

## Project Structure

```text
Neighborhood-Transit-Access-Analysis/
├── data/
│   ├── raw/                                     # Raw MTA bus stops & NYC boundaries (ignored in git)
│   └── processed/
│       ├── cluster_comparison.csv               # Model selection & k-value evaluation metrics
│       ├── cluster_summary.csv                  # Per-cluster mean accessibility statistics
│       ├── neighborhood_transit_clusters.geojson # Spatial output with assigned cluster IDs
│       └── transit_access_clusters.png          # Visualization of NYC neighborhood access tiers
├── src/
│   ├── download_data.py                         # Downloads NYC neighborhood boundaries & MTA bus stops
│   └── analyze_access.py                        # Spatial distance calculations, K-Means (k=5) & plots
└── README.md