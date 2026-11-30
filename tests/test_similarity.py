"""Behavior tests for city loading and exact similarity ranking."""

from dataclasses import replace

import pytest

from city_discovery.data import load_cities
from city_discovery.models import City
from city_discovery.recommender import CityRecommender


def city(city_id, population, density):
    return City(city_id, "Same name", "Country", population, None, None, density, None)


def test_weights_reverse_top_result_and_explain_distance():
    model = CityRecommender([city(1, 10, 10), city(2, 10, 20), city(3, 20, 10)])
    for weights, expected_id, expected_gap in (
        ({"population": 2, "population_density_per_km2": 1}, 2, "population_density_per_km2"),
        ({"population": 1, "population_density_per_km2": 2}, 3, "population"),
    ):
        result, = model.similar_cities(1, weights, k=1)
        assert result.city.urban_centre_id == expected_id
        assert result.distance == pytest.approx(0.75)
        gaps = {item.feature: item for item in result.differences}
        assert gaps[expected_gap].reference_value == 10
        assert gaps[expected_gap].candidate_value == 20
        assert gaps[expected_gap].percentile_gap == pytest.approx(0.75)
        assert sum(item.contribution for item in result.differences) == result.distance


def test_ties_use_id_and_missing_values_only_exclude_active_features():
    model = CityRecommender([city(3, 10, None), city(1, 10, 10), city(2, 10, 10), city(4, None, 10)])
    assert [r.city.urban_centre_id for r in model.similar_cities(1, {"population": 1})] == [2, 3]
    assert [r.city.urban_centre_id for r in model.similar_cities(1, {"population_density_per_km2": 1})] == [2, 4]
    with pytest.raises(ValueError, match="Reference urban centre is missing"):
        model.similar_cities(3, {"population_density_per_km2": 1})


@pytest.mark.parametrize("weights", [{}, {"unknown": 1}, {"population": -1}, {"population": float("nan")}])
def test_invalid_weights(weights):
    with pytest.raises(ValueError):
        CityRecommender([city(1, 10, 10)]).similar_cities(1, weights)


def test_csv_loader_preserves_missing_values_and_rejects_duplicate_ids(tmp_path):
    path = tmp_path / "cities.csv"
    header = (
        "urban_centre_id,name,country,population,area_km2,built_up_area_m2,"
        "population_density_per_km2,built_up_share\n"
    )
    line = "1, São ,Brasil,12.5,1,5,12.5,\n"
    path.write_text(header + line, encoding="utf-8")
    expected = replace(city(1, 12.5, 12.5), name="São", country="Brasil", area_km2=1, built_up_area_m2=5)
    assert load_cities(path) == [expected]
    path.write_text(header + line * 2, encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate urban centre ID"):
        load_cities(path)
