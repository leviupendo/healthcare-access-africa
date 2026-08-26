"""
real_data_analysis_kenya.py

Runs the same buffer/coverage methodology as buffer_analysis.py, but on the
REAL, individually-verified Kenyan facility data in
data/real_facilities/KEN_real_facilities.csv (8 facilities, each with a
source_url pointing at its KMHFR record — see that file).

This is a small, real sample — not a comprehensive national dataset. It
demonstrates that the pipeline works correctly on genuine facility
coordinates, and the resulting map/number is real, not synthetic. Scale it
up with src/scrape_kmhfr.py (run on a machine with normal internet access)
or by swapping in a bulk source (see README's Data sources section).

Usage:
    python src/real_data_analysis_kenya.py --radius-km 5
"""

import argparse
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).parent.parent
BOUNDARIES_DIR = BASE / "data" / "boundaries"
OUT_DIR = BASE / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

AFRICA_EQUAL_AREA_CRS = "ESRI:102022"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--radius-km", type=float, default=5.0)
    args = parser.parse_args()

    facilities_df = pd.read_csv(BASE / "data" / "real_facilities" / "KEN_real_facilities.csv")
    print(f"Loaded {len(facilities_df)} REAL, verified Kenyan facilities (see source_url column for each).")

    facilities = gpd.GeoDataFrame(
        facilities_df,
        geometry=gpd.points_from_xy(facilities_df.longitude, facilities_df.latitude),
        crs="EPSG:4326",
    ).to_crs(AFRICA_EQUAL_AREA_CRS)

    boundary = gpd.read_file(BOUNDARIES_DIR / "KEN.geojson").set_crs("EPSG:4326", allow_override=True).to_crs(AFRICA_EQUAL_AREA_CRS)
    country_poly = boundary.geometry.union_all()

    buffers = facilities.geometry.buffer(args.radius_km * 1000)
    buffer_union = buffers.union_all()
    covered = buffer_union.intersection(country_poly)

    country_area_km2 = country_poly.area / 1_000_000
    covered_area_km2 = covered.area / 1_000_000
    pct_area_covered = 100 * covered_area_km2 / country_area_km2

    print(f"\nReal-data result: {pct_area_covered:.2f}% of Kenya's land area is within "
          f"{args.radius_km:.0f} km of one of these {len(facilities)} verified facilities.")
    print("NOTE: with only 8 real facilities against a whole country, this number is expected to be")
    print("small and is NOT a national accessibility estimate — it exists to prove the pipeline works")
    print("correctly end-to-end on genuine coordinates. Scale up the facility list for a real estimate.")

    fig, ax = plt.subplots(figsize=(7, 7))
    boundary.plot(ax=ax, color="#f2f2f2", edgecolor="#333333", linewidth=0.8)
    gpd.GeoSeries([buffer_union], crs=boundary.crs).plot(ax=ax, color="#1b6ca8", alpha=0.4)
    facilities.plot(ax=ax, color="#c0392b", markersize=40, marker="o", edgecolor="black", linewidth=0.5)

    for _, row in facilities.to_crs("EPSG:4326").iterrows():
        ax.annotate(row["name"].split("(")[0].strip(), xy=(row.geometry.x, row.geometry.y),
                    xytext=(3, 3), textcoords="offset points", fontsize=6)

    ax.set_title(
        f"Kenya — {len(facilities)} REAL verified health facilities\n"
        f"(KMHFR, individually sourced) — {args.radius_km:.0f} km buffer, "
        f"{pct_area_covered:.2f}% of land area covered",
        fontsize=10,
    )
    ax.set_axis_off()
    out_path = OUT_DIR / "maps" / "KEN_real_data_buffer_map.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(out_path, dpi=180)
    plt.close()
    print(f"\nSaved map -> {out_path}")

    summary = pd.DataFrame([{
        "iso3": "KEN", "n_facilities": len(facilities), "radius_km": args.radius_km,
        "country_area_km2": round(country_area_km2, 1),
        "area_covered_km2": round(covered_area_km2, 1),
        "pct_area_within_radius": round(pct_area_covered, 2),
        "data_type": "REAL — individually verified, see data/real_facilities/KEN_real_facilities.csv",
    }])
    summary_path = OUT_DIR / "KEN_real_data_summary.csv"
    summary.to_csv(summary_path, index=False)
    print(f"Saved summary -> {summary_path}")


if __name__ == "__main__":
    main()
