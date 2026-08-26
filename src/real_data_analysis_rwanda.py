"""
real_data_analysis_rwanda.py

Analyzes the REAL, complete public hospital list for Rwanda
(data/real_facilities/RWA_real_public_hospitals.csv — 44 hospitals,
transcribed directly from Rwanda's Ministry of Health website,
https://www.moh.gov.rw/affiliates-teaching-hospitals/hospitals).

Unlike the Kenya analysis, this dataset has real districts but NOT real
point coordinates (the MoH page lists administrative location, not GPS).
Rather than invent coordinates, this script does an honest district-level
analysis: hospitals per district and per province, which is a legitimate
real-data GIS-adjacent metric (facility density by administrative unit)
that needs no fabricated precision.

If you have or obtain a Rwanda district boundary shapefile/geojson (e.g.
from geoBoundaries or GADM) and can join on district name, this script's
output (real_data/RWA_hospitals_per_district.csv) is ready to left-join
onto it to make a real district choropleth map — that join is not done
here because this sandbox could not download the boundary file (see README).

Usage:
    python src/real_data_analysis_rwanda.py
"""

from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

BASE = Path(__file__).parent.parent
OUT_DIR = BASE / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def main():
    df = pd.read_csv(BASE / "data" / "real_facilities" / "RWA_real_public_hospitals.csv")
    print(f"Loaded {len(df)} REAL public hospitals from Rwanda's Ministry of Health "
          f"(source: https://www.moh.gov.rw/affiliates-teaching-hospitals/hospitals)")

    by_district = df.groupby(["province", "district"]).size().reset_index(name="n_hospitals")
    by_district = by_district.sort_values(["province", "n_hospitals"], ascending=[True, False])
    by_district.to_csv(OUT_DIR / "RWA_hospitals_per_district.csv", index=False)
    print(f"\nSaved -> {OUT_DIR / 'RWA_hospitals_per_district.csv'}")

    by_province = df.groupby("province").size().sort_values(ascending=False)
    print("\nHospitals per province (real count):")
    print(by_province.to_string())

    # Rwanda's 2022 census population by province (real, published figures — see README)
    province_population = {
        "Kigali City": 1745555,
        "Eastern Province": 3563145,
        "Southern Province": 3002699,
        "Western Province": 2896484,
        "Northern Province": 2038511,
    }
    pop_df = pd.DataFrame({"province": list(province_population.keys()),
                            "population_2022": list(province_population.values())})
    merged = by_province.reset_index()
    merged.columns = ["province", "n_hospitals"]
    merged = merged.merge(pop_df, on="province")
    merged["hospitals_per_million"] = (merged["n_hospitals"] / merged["population_2022"] * 1_000_000).round(2)
    merged = merged.sort_values("hospitals_per_million", ascending=False)
    merged.to_csv(OUT_DIR / "RWA_hospitals_per_million_by_province.csv", index=False)
    print("\nHospitals per million population, by province (real hospital counts x real 2022 census):")
    print(merged.to_string(index=False))

    fig, ax = plt.subplots(figsize=(7, 4.5))
    merged_sorted = merged.sort_values("hospitals_per_million")
    bars = ax.barh(merged_sorted["province"], merged_sorted["hospitals_per_million"], color="#1b6ca8")
    for bar, val in zip(bars, merged_sorted["hospitals_per_million"]):
        ax.text(val + 0.05, bar.get_y() + bar.get_height() / 2, f"{val}", va="center", fontsize=9)
    ax.set_xlabel("Public hospitals per million population")
    ax.set_title("Rwanda: Public Hospital Density by Province\n"
                  "(REAL data — MoH hospital list x 2022 census population)", fontsize=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    out_path = OUT_DIR / "RWA_hospitals_per_million_by_province.png"
    plt.savefig(out_path, dpi=180)
    plt.close()
    print(f"\nSaved chart -> {out_path}")


if __name__ == "__main__":
    main()
