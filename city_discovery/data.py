"""Load and validate the processed UCDB CSV."""

import csv
import math
from dataclasses import fields
from pathlib import Path

from .models import City


CITY_COLUMNS = tuple(field.name for field in fields(City))


def load_cities(path: Path) -> list[City]:
    """Read a UTF-8 city CSV, preserving blank numeric values as None."""
    cities = []
    seen_ids = set()
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = set(CITY_COLUMNS) - set(reader.fieldnames or ())
        if missing:
            raise ValueError(f"Missing CSV columns: {', '.join(sorted(missing))}")
        for row in reader:
            try:
                city_id = int(row["urban_centre_id"])
                if city_id in seen_ids:
                    raise ValueError(f"duplicate urban centre ID {city_id}")
                values = {}
                for column in CITY_COLUMNS[3:]:
                    raw = row[column].strip()
                    value = float(raw) if raw else None
                    if value is not None and (
                        not math.isfinite(value)
                        or value < 0
                        or (column == "area_km2" and value == 0)
                        or (column == "built_up_share" and value > 1)
                    ):
                        raise ValueError(f"invalid {column}: {raw}")
                    values[column] = value
                cities.append(City(city_id, row["name"].strip(), row["country"].strip(), **values))
                seen_ids.add(city_id)
            except (AttributeError, TypeError, ValueError) as error:
                raise ValueError(f"Invalid city CSV at line {reader.line_num}: {error}") from error
    if not cities:
        raise ValueError("City CSV contains no records")
    return cities
