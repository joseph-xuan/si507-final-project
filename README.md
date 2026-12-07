This is my final project repository

## Prepare the city data

The repository includes the processed CSV, so you can run the app after
cloning. To regenerate the CSV from the official source, follow these steps.

1. Run `python3 script/download_ucdb.py`.
2. Extract the ZIP into `data/raw/GHS_UCDB_GLOBE_R2024A_V1_2/`.
3. Run `python3 script/process_ucdb.py` to generate `data/processed/urban_centres_2025.csv`.

The CSV contains one row per city centre, sorted by source ID. Blank fields
represent missing or invalid values. Built-up share is stored as a fraction.

Source: European Commission, Joint Research Centre,
[GHS-UCDB R2024A v1.2](https://doi.org/10.2905/1a338be6-7eaf-480c-9664-3a8ade88cbcd).

## Run the Streamlit app

After preparing the CSV, run these commands from the repository root in a
Python environment with pip:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

In **Find similar cities**, select a city and adjust indicator weights or
the number of results. Expand a match to inspect its score or select
**Compare with reference city** to open the prefilled comparison. You can
also select both cities directly in **Compare cities**.

In **Recommend by preferences**, choose one or more indicators, set a low,
medium, or high target for each, and adjust weights if desired. The app shows
each target in its original units and explains each match's score. Use
**Swap cities** on the comparison page to reverse the order and signed differences.

## Reproduce the DS&A benchmark

With the processed CSV in place, run `python3 -m script.benchmark_dsa` from
the repository root. It uses only the standard library and reports fixed-weight
query latency, table build time, serialized size, and how often reweighting
introduces a match the fixed table omitted. Add `--full-table` to build
entries for every reference in the full dataset, which takes substantially longer.
