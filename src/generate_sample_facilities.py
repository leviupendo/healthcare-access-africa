"""
generate_sample_facilities.py

IMPORTANT: This generates SYNTHETIC / RANDOM sample facility points for demo
and testing purposes only. It does NOT represent real health facility
locations. Random points are scattered within each country's boundary
bounding box (clipped to the actual boundary polygon) purely so the analysis
pipeline in buffer_analysis.py can be run end-to-end without a real dataset.

BEFORE using this project for a real client deliverable, replace the contents
of data/sample_facilities/ with real facility data, e.g.:

  - Kenya Master Health Facility List (KMHFL):
      https://kmhfl.health.go.ke/  (open API + downloadable CSV)
  - KEMRI-Wellcome / WHO Sub-Saharan Africa Master Health Facility List
      (98,745 geocoded facilities, 50 countries):
      https://data.humdata.org/dataset/health-facilities-in-sub-saharan-africa
  - healthsites.io (OpenStreetMap-based, global, downloadable by country):
      https://healthsites.io/
  - Individual country Ministry of Health facility registries (Rwanda HMIS,
    Tanzania HFR, Uganda MoH facility list, etc. — availability varies).

Run:
    python src/generate_sample_facilities.py
"""

import json
import random
from pathlib import Path

import geopandas as gpd
from shapely.geometry import Point

random.seed(42)

BOUNDARIES_DIR = Path(__file__).parent.parent / "data" / "boundaries"
OUT_DIR = Path(__file__).parent.parent / "data" / "sample_facilities"
OUT_DIR.mkdir(parents=True, exist_ok=True)

COUNTRIES = {
    "KEN": ("Kenya", 60),
    "UGA": ("Uganda", 45),
    "TZA": ("Tanzania", 55),
    "ETH": ("Ethiopia", 55),
    "RWA": ("Rwanda", 25),
    "ZAF": ("South Africa", 60),
    "EGY": ("Egypt", 40),
    "MAR": ("Morocco", 40),
    "TUN": ("Tunisia", 25),
}

FACILITY_TIERS = ["dispensary", "health_center", "district_hospital", "referral_hospital"]
TIER_WEIGHTS = [0.45, 0.35, 0.15, 0.05]


def random_points_in_polygon(polygon, n):
    minx, miny, maxx, maxy = polygon.bounds
    points = []
    attempts = 0
    while len(points) < n and attempts < n * 50:
        attempts += 1
        pt = Point(random.uniform(minx, maxx), random.uniform(miny, maxy))
        if polygon.contains(pt):
            points.append(pt)
    return points


def main():
    for iso3, (name, n_facilities) in COUNTRIES.items():
        geojson_path = BOUNDARIES_DIR / f"{iso3}.geojson"
        gdf = gpd.read_file(geojson_path)
        polygon = gdf.unary_union  # merge in case of multipolygon parts

        points = random_points_in_polygon(polygon, n_facilities)

        rows = []
        for i, pt in enumerate(points):
            tier = random.choices(FACILITY_TIERS, weights=TIER_WEIGHTS, k=1)[0]
            rows.append({
                "facility_id": f"{iso3}-{i+1:04d}",
                "name": f"[SAMPLE] {name} Facility {i+1}",
                "tier": tier,
                "latitude": round(pt.y, 5),
                "longitude": round(pt.x, 5),
            })

        out_path = OUT_DIR / f"{iso3}_sample_facilities.csv"
        gpd.pd.DataFrame(rows).to_csv(out_path, index=False)
        print(f"{iso3}: wrote {len(rows)} SYNTHETIC sample facilities -> {out_path}")


if __name__ == "__main__":
    main()
