"""
buffer_analysis.py

Core GIS methodology:
  1. Load a country boundary polygon.
  2. Load facility point locations (lat/lon).
  3. Project both to an equal-area CRS (Africa Albers Equal Area Conic,
     ESRI:102022) so distances/areas are measured in metres, not degrees.
  4. Buffer each facility by a given radius (default 5 km).
  5. Union the buffers and intersect with the country boundary.
  6. Compute % of country AREA covered by the buffer union.

IMPORTANT — what this metric is and is not:
  This produces "% of land area within N km of a facility", a standard,
  legitimate GIS accessibility screening metric (the same logic your
  colleague used with the 5km buffer in ArcMap). It does NOT produce
  "% of POPULATION within N km", because that requires a population
  raster (e.g. WorldPop) to weight the buffer by where people actually
  live rather than by raw land area. Sparse, largely-uninhabited land
  (e.g. northern Kenya, the Sahara in Egypt/Morocco) will look like a
  bigger "gap" on an area basis than it would on a population basis.

  To upgrade this to a population-weighted metric:
    1. Download a WorldPop population count raster for the country:
         https://www.worldpop.org/
    2. Clip the raster to the buffer-union polygon and to the country
       boundary separately (e.g. with rasterio.mask or rasterstats.zonal_stats).
    3. % covered = sum(population in buffer) / sum(population in country)
  This is exactly the extension a paid client engagement would add.

Usage:
    python src/buffer_analysis.py --radius-km 5
"""

import argparse
from pathlib import Path

import geopandas as gpd
import pandas as pd

BASE = Path(__file__).parent.parent
BOUNDARIES_DIR = BASE / "data" / "boundaries"
FACILITIES_DIR = BASE / "data" / "sample_facilities"
OUT_DIR = BASE / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Africa Albers Equal Area Conic — good for area/distance calculations across the continent
AFRICA_EQUAL_AREA_CRS = "ESRI:102022"

COUNTRIES = ["KEN", "UGA", "TZA", "ETH", "RWA", "ZAF", "EGY", "MAR", "TUN"]


def load_boundary(iso3):
    gdf = gpd.read_file(BOUNDARIES_DIR / f"{iso3}.geojson")
    gdf = gdf.set_crs("EPSG:4326", allow_override=True)
    return gdf.to_crs(AFRICA_EQUAL_AREA_CRS)


def load_facilities(iso3):
    df = pd.read_csv(FACILITIES_DIR / f"{iso3}_sample_facilities.csv")
    gdf = gpd.GeoDataFrame(
        df,
        geometry=gpd.points_from_xy(df.longitude, df.latitude),
        crs="EPSG:4326",
    )
    return gdf.to_crs(AFRICA_EQUAL_AREA_CRS)


def coverage_for_country(iso3, radius_km):
    boundary = load_boundary(iso3)
    facilities = load_facilities(iso3)

    country_poly = boundary.geometry.union_all()
    buffers = facilities.geometry.buffer(radius_km * 1000)  # metres
    buffer_union = buffers.union_all()

    covered = buffer_union.intersection(country_poly)

    country_area_km2 = country_poly.area / 1_000_000
    covered_area_km2 = covered.area / 1_000_000
    pct_area_covered = 100 * covered_area_km2 / country_area_km2

    return {
        "iso3": iso3,
        "n_facilities": len(facilities),
        "radius_km": radius_km,
        "country_area_km2": round(country_area_km2, 1),
        "area_covered_km2": round(covered_area_km2, 1),
        "pct_area_within_radius": round(pct_area_covered, 1),
    }, boundary, facilities, buffer_union


def main():
    parser = argparse.ArgumentParser(description="Facility buffer coverage analysis")
    parser.add_argument("--radius-km", type=float, default=5.0)
    args = parser.parse_args()

    results = []
    for iso3 in COUNTRIES:
        result, *_ = coverage_for_country(iso3, args.radius_km)
        results.append(result)
        print(f"{iso3}: {result['pct_area_within_radius']}% of land area within "
              f"{args.radius_km} km of a facility ({result['n_facilities']} sample facilities)")

    out_df = pd.DataFrame(results)
    out_path = OUT_DIR / f"buffer_coverage_{int(args.radius_km)}km.csv"
    out_df.to_csv(out_path, index=False)
    print(f"\nSaved summary -> {out_path}")


if __name__ == "__main__":
    main()
