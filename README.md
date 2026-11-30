This is my final project repository

## Prepare the city data

1. Run `python3 script/download_ucdb.py`.
2. Extract the ZIP into `data/raw/GHS_UCDB_GLOBE_R2024A_V1_2/`.
3. Run `python3 script/process_ucdb.py` to generate `data/processed/urban_centres_2025.csv`.

The CSV contains one row per city centre, sorted by source ID. Blank fields
represent missing or invalid values. Built-up share is stored as a fraction.

Source: European Commission, Joint Research Centre,
[GHS-UCDB R2024A v1.2](https://doi.org/10.2905/1a338be6-7eaf-480c-9664-3a8ade88cbcd).
