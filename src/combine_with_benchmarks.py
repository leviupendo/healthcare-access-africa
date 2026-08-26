"""
combine_with_benchmarks.py

Joins the (synthetic) buffer-analysis output with the real, cited published
benchmark figures in data/reference/published_access_benchmarks.csv, so you
get one table showing:
  - what your own pipeline computes (currently on sample data)
  - what has actually been published for that country, with source + year
  - a flag for which countries have NO published country-level figure
    (the "data gap" that is the actual business opportunity)

Usage:
    python src/combine_with_benchmarks.py
"""

from pathlib import Path
import pandas as pd

BASE = Path(__file__).parent.parent
OUT_DIR = BASE / "outputs"


def main():
    buffer_path = OUT_DIR / "buffer_coverage_5km.csv"
    if not buffer_path.exists():
        raise SystemExit("Run buffer_analysis.py first to generate outputs/buffer_coverage_5km.csv")

    buffer_df = pd.read_csv(buffer_path)
    ref_df = pd.read_csv(BASE / "data" / "reference" / "published_access_benchmarks.csv")

    # Pull the primary "% within Xhr of hospital/facility" row per country where it exists
    access_rows = ref_df[ref_df["metric"].str.contains("pct_pop_within", na=False)]
    primary = access_rows.sort_values("year", ascending=False).drop_duplicates("iso3")

    merged = buffer_df.merge(
        primary[["iso3", "metric", "value", "source", "year", "notes"]],
        on="iso3", how="left",
    )
    merged["published_figure_available"] = merged["value"].notna()
    merged = merged.rename(columns={
        "pct_area_within_radius": "sample_pipeline_pct_area_covered",
        "value": "published_pct_pop_metric",
        "metric": "published_metric_name",
    })

    out_path = OUT_DIR / "combined_pipeline_vs_published.csv"
    merged.to_csv(out_path, index=False)
    print(merged[[
        "iso3", "sample_pipeline_pct_area_covered", "published_pct_pop_metric",
        "published_metric_name", "source", "year", "published_figure_available",
    ]].to_string(index=False))
    print(f"\nSaved -> {out_path}")


if __name__ == "__main__":
    main()
