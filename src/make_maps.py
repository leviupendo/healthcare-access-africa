"""
make_maps.py

Generates a per-country PNG map showing:
  - the country boundary
  - sample facility locations
  - the N-km buffer coverage area (shaded)

Also generates one combined bar chart comparing % land-area coverage
across all nine countries.

Usage:
    python src/make_maps.py --radius-km 5
"""

import argparse
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt

from buffer_analysis import coverage_for_country, COUNTRIES

BASE = Path(__file__).parent.parent
OUT_DIR = BASE / "outputs" / "maps"
OUT_DIR.mkdir(parents=True, exist_ok=True)

COUNTRY_NAMES = {
    "KEN": "Kenya", "UGA": "Uganda", "TZA": "Tanzania", "ETH": "Ethiopia",
    "RWA": "Rwanda", "ZAF": "South Africa", "EGY": "Egypt", "MAR": "Morocco",
    "TUN": "Tunisia",
}


def plot_country(iso3, radius_km):
    result, boundary, facilities, buffer_union = coverage_for_country(iso3, radius_km)

    fig, ax = plt.subplots(figsize=(6, 6))
    boundary.plot(ax=ax, color="#f2f2f2", edgecolor="#333333", linewidth=0.8)

    buffer_gdf = gpd.GeoSeries([buffer_union], crs=boundary.crs)
    buffer_gdf.plot(ax=ax, color="#1b6ca8", alpha=0.35)

    facilities.plot(ax=ax, color="#c0392b", markersize=8, marker="o")

    ax.set_title(
        f"{COUNTRY_NAMES[iso3]} — {radius_km:.0f} km facility buffer\n"
        f"(SAMPLE data — {result['n_facilities']} synthetic points, "
        f"{result['pct_area_within_radius']}% of land area covered)",
        fontsize=10,
    )
    ax.set_axis_off()
    out_path = OUT_DIR / f"{iso3}_buffer_map.png"
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()
    print(f"{iso3}: saved map -> {out_path}")
    return result


def plot_comparison_bar(results, radius_km):
    results_sorted = sorted(results, key=lambda r: r["pct_area_within_radius"])
    names = [COUNTRY_NAMES[r["iso3"]] for r in results_sorted]
    values = [r["pct_area_within_radius"] for r in results_sorted]

    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.barh(names, values, color="#1b6ca8")
    for bar, val in zip(bars, values):
        ax.text(val + 0.1, bar.get_y() + bar.get_height() / 2, f"{val}%", va="center", fontsize=9)

    ax.set_xlabel(f"% of land area within {radius_km:.0f} km of a facility (SAMPLE data)")
    ax.set_title("Facility Buffer Coverage — Area Basis\n(synthetic sample data, for pipeline demonstration)", fontsize=11)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    out_path = BASE / "outputs" / f"comparison_area_coverage_{int(radius_km)}km.png"
    plt.savefig(out_path, dpi=180)
    plt.close()
    print(f"Saved comparison chart -> {out_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--radius-km", type=float, default=5.0)
    args = parser.parse_args()

    results = []
    for iso3 in COUNTRIES:
        results.append(plot_country(iso3, args.radius_km))

    plot_comparison_bar(results, args.radius_km)


if __name__ == "__main__":
    main()
