"""Extract 2025 city attributes from GHS-UCDB R2024A v1.2."""

import csv
import math
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory


DATA = Path(__file__).resolve().parents[1] / "data"
SOURCE = (
    DATA / "raw" / "GHS_UCDB_GLOBE_R2024A_V1_2" / "GHS_UCDB_GLOBE_R2024A.gpkg"
)
OUTPUT = DATA / "processed" / "urban_centres_2025.csv"
GENERAL = "GHSL_UCDB_THEME_GENERAL_CHARACTERISTICS_GLOBE_R2024A"
GHSL = "GHSL_UCDB_THEME_GHSL_GLOBE_R2024A"

# These UCDB country labels contain UTF-8 bytes misread as Latin-1.
COUNTRY_NAME_CORRECTIONS = {
    "CuraÃ§ao": "Curaçao",
    "CÃ´te d'Ivoire": "Côte d'Ivoire",
    "MÃ©xico": "México",
    "RÃ©union": "Réunion",
    "SÃ£o TomÃ© and PrÃ\u00adncipe": "São Tomé and Príncipe",
}

HEADER = (
    "urban_centre_id",
    "name",
    "country",
    "population",
    "area_km2",
    "built_up_area_m2",
    "population_density_per_km2",
    "built_up_share",
)


def load_rows(source: Path) -> list[tuple]:
    """Read both layers and require a complete one-to-one match by source ID."""
    with closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        counts = {}
        for table in (GENERAL, GHSL):
            total, unique_ids = db.execute(
                f"SELECT COUNT(*), COUNT(DISTINCT ID_UC_G0) FROM {table}"
            ).fetchone()
            counts[table] = total
            if total == 0 or total != unique_ids:
                raise ValueError(f"{table}: empty layer or duplicate/NULL city IDs")

        rows = db.execute(
            f"""
            SELECT g.ID_UC_G0, g.GC_UCN_MAI_2025, g.GC_CNT_GAD_2025,
                   g.GC_POP_TOT_2025, g.GC_UCA_KM2_2025, h.GH_BUS_TOT_2025
            FROM {GENERAL} AS g
            INNER JOIN {GHSL} AS h USING (ID_UC_G0)
            ORDER BY g.ID_UC_G0
            """
        ).fetchall()

    if len(rows) != counts[GENERAL] or len(rows) != counts[GHSL]:
        raise ValueError(
            f"City IDs do not match: General={counts[GENERAL]}, "
            f"GHSL={counts[GHSL]}, matched={len(rows)}"
        )
    print(f"Source rows: General={counts[GENERAL]}, GHSL={counts[GHSL]}, matched={len(rows)}")
    return rows


def nonnegative(value: object) -> bool:
    """Check a numeric source field without coercing text or missing values."""
    return isinstance(value, (int, float)) and math.isfinite(value) and value >= 0


def process(source: Path, output: Path) -> None:
    """Write validated records atomically and report issues by source field."""
    rows = load_rows(source)
    issues = dict.fromkeys((*HEADER[1:6], "built_up_share"), 0)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as directory:
        temporary = Path(directory) / output.name
        with temporary.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(HEADER)
            for city_id, name, country, population, area, built_up in rows:
                name = (name or "").strip()
                country = (country or "").strip()
                country = COUNTRY_NAME_CORRECTIONS.get(country, country)
                issues["name"] += not name
                issues["country"] += not country
                population_ok = nonnegative(population)
                area_ok = nonnegative(area) and area > 0
                built_up_ok = nonnegative(built_up)
                issues["population"] += not population_ok
                issues["area_km2"] += not area_ok
                issues["built_up_area_m2"] += not built_up_ok

                density = population / area if population_ok and area_ok else None
                share = built_up / (area * 1_000_000) if built_up_ok and area_ok else None
                if share is not None and share > 1:
                    issues["built_up_share"] += 1
                    share = None
                writer.writerow((
                    city_id, name, country, population if population_ok else None,
                    area if area_ok else None, built_up if built_up_ok else None,
                    density, share,
                ))
        temporary.replace(output)
    print("Missing or invalid values:", ", ".join(f"{key}={value}" for key, value in issues.items()))
    print(f"Wrote {len(rows)} rows to {output}")


if __name__ == "__main__":
    try:
        process(SOURCE, OUTPUT)
    except (OSError, sqlite3.Error, ValueError) as error:
        raise SystemExit(f"UCDB processing failed: {error}") from error
