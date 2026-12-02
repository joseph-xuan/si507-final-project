"""Benchmark exact on-demand ranking against a fixed-weight result table."""

import argparse
import pickle
import platform
import random
from pathlib import Path
from statistics import median
from time import perf_counter, perf_counter_ns

from city_discovery.data import load_cities
from city_discovery.models import FEATURES, City
from city_discovery.recommender import CityRecommender


DATA = Path("data/processed/urban_centres_2025.csv")
K = 5
FIXED = dict.fromkeys(FEATURES, 1)
DYNAMIC = dict(zip(FEATURES, (1, 5, 1)))
SEED = 507


def benchmark(catalog: list[City], requested_entries: int) -> None:
    """Time a table over selected references against queries over the same catalog."""
    eligible = [
        city.urban_centre_id for city in catalog
        if all(getattr(city, feature) is not None for feature in FEATURES)
    ]
    if not eligible:
        raise ValueError("No reference has all three benchmark indicators")
    chosen = random.Random(SEED).sample(eligible, min(requested_entries, len(eligible)))
    query_ids = chosen[: min(30, len(chosen))]

    start = perf_counter()
    model = CityRecommender(catalog)
    prepare_seconds = perf_counter() - start
    model.similar_cities(query_ids[0], FIXED, K)

    start = perf_counter()
    table = {city_id: tuple(model.similar_cities(city_id, FIXED, K)) for city_id in chosen}
    build_seconds = perf_counter() - start

    on_demand = []
    lookup = []
    omitted = 0
    example = None
    for city_id in query_ids:
        start = perf_counter_ns()
        live = model.similar_cities(city_id, FIXED, K)
        on_demand.append(perf_counter_ns() - start)

        start = perf_counter_ns()
        for _ in range(10_000):
            cached = list(table[city_id])
        lookup.append((perf_counter_ns() - start) / 10_000)
        if live != cached:
            raise AssertionError(f"Fixed-weight results differ for reference {city_id}")

        old_ids = {result.city.urban_centre_id for result in cached}
        changed = model.similar_cities(city_id, DYNAMIC, K)
        new_ids = [result.city.urban_centre_id for result in changed]
        if missing := [candidate for candidate in new_ids if candidate not in old_ids]:
            omitted += 1
            if example is None:
                example = (city_id, [r.city.urban_centre_id for r in cached], new_ids, missing)

    payload_bytes = len(pickle.dumps(table, protocol=5))
    print(
        f"n={len(catalog):,}, table entries={len(table):,}/{len(eligible):,}, "
        f"sample queries={len(query_ids)}, prepare={prepare_seconds:.4f} s, "
        f"build={build_seconds:.4f} s, serialized={payload_bytes:,} bytes, "
        f"on-demand median={median(on_demand) / 1e6:.3f} ms, "
        f"lookup median={median(lookup) / 1e3:.3f} µs, "
        f"coverage failures after reweighting={omitted}/{len(query_ids)}",
        flush=True,
    )
    if example:
        print(f"  example (reference, fixed Top-K, changed Top-K, omitted IDs): {example}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument(
        "--full-table", action="store_true",
        help="Build a row for every reference in the full catalog (quadratic build time).",
    )
    args = parser.parse_args()
    cities = load_cities(args.data)
    random.Random(SEED).shuffle(cities)
    print(
        f"Python {platform.python_version()} on {platform.system()} {platform.machine()}, "
        f"K={K}, seed={SEED}, fixed={tuple(FIXED.values())}, changed={tuple(DYNAMIC.values())}",
        flush=True,
    )
    for size in (500, 1000):
        if len(cities) > size:
            benchmark(cities[:size], size)
    benchmark(cities, len(cities) if args.full_table else 100)


if __name__ == "__main__":
    main()
