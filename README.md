# Global City Discovery

Explore 2025 urban centres by finding cities similar to a reference city,
ranking cities against your preferred indicators, or comparing two cities.

## Set up the project

Use Python 3.13. Run these commands from the repository root on macOS or Linux.

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, run these commands in PowerShell.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Prepare the city data

The repository includes `data/processed/urban_centres_2025.csv`, ready for use
after cloning. To regenerate the CSV from the official source, run the following
commands from the repository root with the virtual environment active.

```bash
python script/download_ucdb.py
python -m zipfile -e data/raw/GHS_UCDB_GLOBE_R2024A_V1_2.zip data/raw/GHS_UCDB_GLOBE_R2024A_V1_2
python script/process_ucdb.py
```

The CSV contains one row per city centre, sorted by source ID. Blank fields
represent missing or invalid values. Built-up share is stored as a fraction.

Source: European Commission, Joint Research Centre,
[GHS-UCDB R2024A v1.2](https://doi.org/10.2905/1a338be6-7eaf-480c-9664-3a8ade88cbcd).

## Run the tests

With the virtual environment active, run this command from the repository root.

```bash
pytest
```

## Run the Streamlit app

With the virtual environment active, run this command from the repository root.

```bash
python -m streamlit run app.py
```

Open the local URL printed in the terminal, usually `http://localhost:8501`.

In **Find similar cities**, select a city and adjust indicator weights or
the number of results. Expand a match to inspect its score or select
**Compare with reference city** to open the prefilled comparison. You can
also select both cities directly in **Compare cities**.

In **Recommend by preferences**, choose one or more indicators, set a low,
medium, or high target for each, and adjust weights if desired. The app shows
each target in its original units and explains each match's score. Use
**Swap cities** on the comparison page to reverse the order and signed differences.

## Reproduce the DS&A benchmark

With the processed CSV in place, run `python -m script.benchmark_dsa` from
the repository root. It uses only the standard library and reports fixed-weight
query latency, table build time, serialized size, and how often reweighting
introduces a match the fixed table omitted. Add `--full-table` to build
entries for every reference in the full dataset, which takes substantially longer.
