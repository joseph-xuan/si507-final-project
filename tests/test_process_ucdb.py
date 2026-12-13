"""Contract tests for the UCDB-to-CSV transformation."""

import csv
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from script.process_ucdb import GENERAL, GHSL, process


class ProcessUcdbTest(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.source = Path(directory) / "source.gpkg"
        self.output = Path(directory) / "cities.csv"
        self.db = self.enterContext(closing(sqlite3.connect(self.source)))
        self.db.executescript(f"""
            CREATE TABLE {GENERAL} (
                ID_UC_G0, GC_UCN_MAI_2025, GC_CNT_GAD_2025,
                GC_POP_TOT_2025, GC_UCA_KM2_2025
            );
            CREATE TABLE {GHSL} (ID_UC_G0, GH_BUS_TOT_2025);
            INSERT INTO {GENERAL} VALUES
                (2, NULL, 'Brasil', 1200, 0),
                (1, ' São ', 'Brasil', 1500.5, 2);
            INSERT INTO {GHSL} VALUES (1, 500000), (2, 100);
        """)

    def test_export_preserves_names_and_converts_area_units(self):
        process(self.source, self.output)
        with self.output.open(encoding="utf-8", newline="") as stream:
            first, second = csv.DictReader(stream)
        self.assertEqual(first["urban_centre_id"], "1")
        self.assertEqual(first["name"], "São")
        self.assertEqual(first["population_density_per_km2"], "750.25")
        self.assertEqual(first["built_up_share"], "0.25")
        self.assertEqual(second["name"], "")
        self.assertEqual(second["area_km2"], "")
        self.assertEqual(second["built_up_share"], "")
        self.assertEqual(second["population_density_per_km2"], "")

    def test_rejects_duplicate_ids(self):
        self.db.execute(f"INSERT INTO {GHSL} VALUES (1, 200)")
        self.db.commit()
        with self.assertRaisesRegex(ValueError, "duplicate"):
            process(self.source, self.output)
        self.assertFalse(self.output.exists())

    def test_repairs_known_country_label_encoding(self):
        country_names = [
            (" CuraÃ§ao ", "Curaçao"),
            ("CÃ´te d'Ivoire", "Côte d'Ivoire"),
            ("MÃ©xico", "México"),
            ("RÃ©union", "Réunion"),
            ("SÃ£o TomÃ© and PrÃ\u00adncipe", "São Tomé and Príncipe"),
            ("México", "México"),
            ("Brasil", "Brasil"),
        ]
        self.db.executemany(
            f"INSERT INTO {GENERAL} VALUES (?, 'Unknown', ?, 1000, 2)",
            [(city_id, country) for city_id, (country, _) in enumerate(country_names, start=3)],
        )
        self.db.executemany(
            f"INSERT INTO {GHSL} VALUES (?, 100)",
            [(city_id,) for city_id in range(3, 3 + len(country_names))],
        )
        self.db.commit()

        process(self.source, self.output)

        with self.output.open(encoding="utf-8", newline="") as stream:
            countries = [row["country"] for row in csv.DictReader(stream)]
        self.assertEqual(countries[2:], [expected for _, expected in country_names])

    def test_rejects_incomplete_join(self):
        self.db.execute(f"UPDATE {GHSL} SET ID_UC_G0 = 3 WHERE ID_UC_G0 = 2")
        self.db.commit()
        with self.assertRaisesRegex(ValueError, "do not match"):
            process(self.source, self.output)
        self.assertFalse(self.output.exists())
