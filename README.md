# Healthcare Access Africa — GIS Benchmarking Pipeline

A GIS + data analytics pipeline that measures physical access to healthcare
facilities across nine African countries — five in East Africa (Kenya,
Uganda, Tanzania, Ethiopia, Rwanda) and four of Africa's more industrialised
economies (South Africa, Egypt, Morocco, Tunisia) — and benchmarks them
against each other and against published research.

This repo is set up to run **end-to-end out of the box** on synthetic sample
data, so you can see the full pipeline work immediately. It is also built so
you can drop in **real facility data** and get a real, sellable analysis —
see [Using real data](#using-real-data-for-a-real-client-deliverable) below.

## What this actually does

1. Loads a country's boundary polygon (real data — see [Data sources](#data-sources)).
2. Loads health facility point locations (**synthetic/sample by default**).
3. Buffers each facility by a chosen radius (default 5 km) in an equal-area
   projection, so distances are measured in real metres, not degrees.
4. Computes what % of the country's **land area** falls within that buffer.
5. Generates a map per country and a comparison bar chart across all nine.
6. Joins the result against a table of **real, cited, published** accessibility
   figures (`data/reference/published_access_benchmarks.csv`) pulled from
   peer-reviewed geospatial studies, so you can see where your own analysis
   lines up with, or fills a gap in, the existing literature.

### Area coverage vs. population coverage — read this before presenting results

The pipeline computes **% of land area** within N km of a facility. That is a
legitimate, standard GIS screening metric, but it is **not** the same as
"% of population" within N km — the number most funders/governments actually
care about, because people are not spread evenly across land area. Sparse
land (northern Kenya, the Sahara in Egypt/Morocco) will always look like a
bigger "gap" on an area basis than a population basis.

To get a population-weighted figure — the metric used in the published
studies this repo benchmarks against — you need a population raster
(e.g. [WorldPop](https://www.worldpop.org/)) clipped to the buffer polygon.
See [Using real data](#using-real-data-for-a-real-client-deliverable) for the
exact steps. This is genuinely one of the highest-value upgrades you can
make to this pipeline before selling it as a client deliverable.

## Project structure

```
healthcare-access-africa/
├── data/
│   ├── boundaries/              # REAL country boundary polygons (GeoJSON)
│   ├── real_facilities/         # REAL data: 8 point-level Kenya facilities + 57 Rwanda hospitals (district-level)
│   ├── sample_facilities/       # SYNTHETIC sample facility points (see warning below)
│   └── reference/
│       └── published_access_benchmarks.csv   # REAL, cited published figures
├── src/
│   ├── generate_sample_facilities.py   # creates the synthetic demo data
│   ├── buffer_analysis.py              # core buffer/coverage GIS analysis (synthetic data)
│   ├── real_data_analysis_kenya.py     # same analysis, run on REAL Kenya point data
│   ├── real_data_analysis_rwanda.py    # REAL Rwanda hospital density by district/province
│   ├── scrape_kmhfr.py                 # run on your own machine to scale up real Kenya data
│   ├── make_maps.py                    # per-country + comparison maps
│   └── combine_with_benchmarks.py      # joins pipeline output with real published stats
├── outputs/                     # generated CSVs and maps land here
├── requirements.txt
└── README.md
```

## Quickstart

```bash
git clone <your-repo-url>
cd healthcare-access-africa
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1. Generate synthetic sample facility data (safe to skip if you've added real data)
python src/generate_sample_facilities.py

# 2. Run the buffer/coverage analysis
python src/buffer_analysis.py --radius-km 5

# 3. Generate maps + comparison chart
python src/make_maps.py --radius-km 5

# 4. Compare your pipeline's output against real published benchmarks
python src/combine_with_benchmarks.py

# 5. Run the analysis on REAL, verified Kenya facility data (8 facilities)
python src/real_data_analysis_kenya.py --radius-km 5

# 6. Run the analysis on REAL Rwanda public hospital data (57 hospitals)
python src/real_data_analysis_rwanda.py
```

Outputs land in `outputs/` — per-country maps in `outputs/maps/`, CSV summaries
in `outputs/`.

## ✅ Real data included: Kenya (8 verified facilities, point-level)

`data/real_facilities/KEN_real_facilities.csv` contains **8 real Kenyan
health facilities**, each individually pulled from and cited against its own
record on Kenya's Master Health Facility Registry (KMHFR), including a
`source_url` column you can click to verify every single row yourself:
Kenyatta National Hospital (Nairobi), Kitengela Sub-County Hospital
(Kajiado), two Mombasa facilities, Elgon View Hospital (Uasin Gishu),
Primecare Medical Centre (Kisumu), Equity Afia Medical Centre (Nairobi), and
Gateway Diagnosis and Health Care (Turkana/Kakuma).

Run the real-data analysis with:
```bash
python src/real_data_analysis_kenya.py --radius-km 5
```
This computes a genuine buffer-coverage figure from real coordinates and
produces `outputs/maps/KEN_real_data_buffer_map.png`. **Read the printed
caveat when you run it**: 8 facilities is a real but small sample — it proves
the pipeline is correct on genuine data, it is not a national estimate.
`src/scrape_kmhfr.py` (see below) is how you scale this up.

## ✅ Real data included: Rwanda (57 public hospitals, district-level)

`data/real_facilities/RWA_real_public_hospitals.csv` is the **complete
public hospital list published by Rwanda's Ministry of Health**
(https://www.moh.gov.rw/affiliates-teaching-hospitals/hospitals) —
57 hospitals, every one with its real name, facility type, province,
district, sector and cell. This page doesn't publish GPS coordinates, so
rather than invent them, `src/real_data_analysis_rwanda.py` does an honest
**district/province-level density analysis** instead — hospitals per
district, and hospitals per million population by province (cross-checked
against real 2022 census figures, cited in the script). Run it with:
```bash
python src/real_data_analysis_rwanda.py
```
Real finding from this run: Kigali City has the highest hospital density
(6.3 per million), Eastern Province the lowest (3.1 per million) — a genuine,
citable result. If you obtain a Rwanda district boundary file (see
`data/boundaries` note below), `outputs/RWA_hospitals_per_district.csv` is
ready to join onto it for a real choropleth map.

## ⚠️ About the sample facility data (the other 7 countries)

`data/sample_facilities/*.csv` is **randomly generated synthetic data** —
points scattered randomly inside each country's boundary. It exists purely so
the pipeline runs end-to-end for demonstration, for the countries where
this sandbox could not reach a real point-level data source (see network note
below). Every facility name is prefixed `[SAMPLE]` and every row is
reproducible (fixed random seed) so you can tell it apart from anything real.
**Do not present this data, or maps generated from it, as real facility
locations to a client.**

### Why not all nine countries have real point-level data yet

This project was built in a sandboxed environment whose network access is
limited to package registries (PyPI, npm, GitHub) — it cannot reach
data.humdata.org, most ministry-of-health portals, or WorldPop directly.
Kenya's facility registry (KMHFR) happens to render individual facility
pages as plain server-side HTML, which made it possible to pull real,
verified rows one at a time. Rwanda's Ministry of Health publishes a
complete hospital list as a plain HTML table (no coordinates, but complete
and current). The other seven countries' sources are real and linked below,
but require either a bulk file download (blocked here) or a JS-rendered page
(not scrapable without a browser) — both trivial on a normal internet
connection. Running `src/scrape_kmhfr.py` or downloading the files below on
your own machine removes this limitation entirely.

**Real sources identified for each remaining country** (verified to exist,
not yet pulled into this repo):
- **Ethiopia**: geocoded shapefile, OCHA Ethiopia / Ministry of Health, via HDX — search "Ethiopia Location of Health Facilities HDX".
- **Uganda**: 2018 National Health Facility Master List (PDF, listed by region from page 24) — https://health.go.ug/sites/default/files/Signed%20n%20final%20mfl.pdf
- **South Africa**: CSV export, National Department of Health data dictionary — https://dd.dhmis.org/orgunits.html
- **Tunisia**: JSON API, data.gov.tn open data portal — http://fr-api.data.gov.tn (dataset id 586f67d4ea9cd)
- **Tanzania, Egypt, Morocco**: no single official machine-readable source was confirmed in this pass — use the KEMRI-Wellcome/WHO Sub-Saharan Africa Master Health Facility List (below) or healthsites.io as a fallback for Tanzania; Egypt and Morocco may need a direct request to their respective Ministries of Health.
- **All countries, as a fallback**: [KEMRI-Wellcome/WHO Sub-Saharan Africa Master Health Facility List](https://data.humdata.org/dataset/health-facilities-in-sub-saharan-africa) — ~98,745 geocoded facilities across 50 countries in one downloadable file.
- **District/province boundaries for a real Rwanda choropleth**: [geoBoundaries RWA ADM2](https://data.humdata.org/dataset/geoboundaries-admin-boundaries-for-rwanda) (blocked in this sandbox via Git LFS, downloads fine in a browser).

## Data sources

**Already included (real data):**
- Country boundary polygons: derived from Natural Earth via the
  [`johan/world.geo.json`](https://github.com/johan/world.geo.json) GitHub
  mirror (simplified boundaries — fine for country-level analysis; swap for
  higher-resolution [Natural Earth](https://www.naturalearthdata.com/) or
  [GADM](https://gadm.org/) boundaries for district/ward-level work).
- `data/reference/published_access_benchmarks.csv`: figures transcribed from
  the peer-reviewed studies cited in that file's `source` column (Ouma et al.
  pan-African hospital access study 2018; Kenya NHIF facility access study
  2024; Ethiopia two-step floating catchment analysis 2023; Uganda country-wide
  facility access study 2021; South Africa district hospital access study 2020;
  WHO/World Bank hospital bed density compilations).

**Not included — you provide these for a real deliverable:**
- Real facility locations:
  - [Kenya Master Health Facility List (KMHFL)](https://kmhfl.health.go.ke/) — open API + CSV export.
  - [KEMRI-Wellcome/WHO Sub-Saharan Africa Master Health Facility List](https://data.humdata.org/dataset/health-facilities-in-sub-saharan-africa) — ~98,745 geocoded facilities across 50 countries, free download.
  - [healthsites.io](https://healthsites.io/) — OpenStreetMap-based, global, exportable by country.
  - Individual Ministry of Health registries (Rwanda HMIS, Tanzania HFR, etc.) — open-ness varies by country; some require a data request.
- Population rasters: [WorldPop](https://www.worldpop.org/) (free, no login for most products).
- Higher-resolution admin boundaries: [GADM](https://gadm.org/) or [Natural Earth](https://www.naturalearthdata.com/).

## Using real data for a real client deliverable

1. **Replace facility data.** Download a real facility list for your target
   country (see sources above) and save it as
   `data/sample_facilities/<ISO3>_sample_facilities.csv` with at minimum
   `facility_id, name, tier, latitude, longitude` columns — the same schema
   the synthetic generator produces — so the rest of the pipeline needs no
   changes.
2. **Add population weighting.** Download a WorldPop population-count GeoTIFF
   for the country, then in `buffer_analysis.py`, after computing
   `buffer_union`, use `rasterio`/`rasterstats` to sum population inside the
   buffer polygon vs. the whole country polygon:
   ```python
   from rasterstats import zonal_stats
   stats = zonal_stats(buffer_union, "path/to/worldpop_raster.tif", stats="sum")
   ```
3. **Upgrade boundaries** to district/ward level (GADM level 2) if the client
   needs sub-national detail, not just a national headline number.
4. **Re-run `combine_with_benchmarks.py`** — with real, population-weighted
   figures, this becomes a genuinely new, citable dataset rather than a demo.

## Publishing this to GitHub

```bash
cd healthcare-access-africa
git init
git add .
git commit -m "Initial commit: healthcare access GIS benchmarking pipeline"
git branch -M main
git remote add origin https://github.com/<your-username>/healthcare-access-africa.git
git push -u origin main
```

If you don't have a repo created yet: go to github.com → New repository →
name it `healthcare-access-africa` → **do not** initialize with a README
(you already have one) → create, then run the commands above with the URL
GitHub gives you.

## Suggested next steps (turning this into a paid product)

- Swap in real facility data for one flagship country (Kenya is easiest —
  KMHFL is open and well-documented) and add WorldPop population weighting.
  That single upgrade turns this from a demo into a genuine, sellable report.
- Package results as a one-page PDF/Word brief per country for pitching to
  county health departments, NGOs, or donor organisations.
- Extend `combine_with_benchmarks.py` into a small Flask/Streamlit dashboard
  so a non-technical client can explore the map interactively.

## License

MIT — see `LICENSE`.
