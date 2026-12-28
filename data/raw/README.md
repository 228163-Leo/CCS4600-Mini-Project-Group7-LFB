# Raw Data Download Instructions (Group Leader Only)

Raw London Fire Brigade (LFB) Incident Records are large (>50 MB combined) and are **git-ignored** (`data/raw/*.csv`, `data/raw/*.xlsx`). Only **M1 (Group Leader)** downloads them locally to generate the frozen datasets in `data/processed/`.

## Official Download Steps

1. Open the London Datastore page:
   https://data.london.gov.uk/dataset/london-fire-brigade-incident-records
2. Download the incident record files covering at least **48 complete months** (recommended window: **2022-01-01 to 2025-12-31**, or the latest 48 complete calendar months available on the portal):
   - Historical file: `LFB Incident data from 2018 - 2023.csv` (or `.xlsx`)
   - Recent file: `LFB Incident data from 2024 onwards.csv` (or `.xlsx`)
   - *(Optional for Data Card reference)*: `Metadata.xlsx`
3. Save the downloaded files directly into this folder (`data/raw/`).
4. Run `notebooks/01_eda_and_preprocessing.ipynb` top-to-bottom. It will automatically detect all `.csv` / `.xlsx` files in `data/raw/` (excluding `Metadata.xlsx`), unify column names, filter to the exact 48-month window, remove post-event leakage columns, and export the frozen files to `data/processed/`.

## Citation (APA)

London Fire Brigade. (2025). *London Fire Brigade Incident Records* [Data set]. London Datastore, Greater London Authority. https://data.london.gov.uk/dataset/london-fire-brigade-incident-records
