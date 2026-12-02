"""Verify preference targets and raw city comparisons."""

import pytest

from city_discovery.models import City
from city_discovery.recommender import CityRecommender


@pytest.fixture
def model():
    cities = [
        City(5, "E", "", None, 1, None, 80, None),
        City(4, "D", "", 40, 1, None, 60, None),
        City(3, "C", "", 30, 1, None, None, None),
        City(2, "B", "", 20, 1, None, 40, None),
        City(1, "A", "", 10, 1, None, 20, None),
    ]
    return CityRecommender(cities)


@pytest.mark.parametrize(
    "level, expected_id, raw_target",
    [("low", 2, 17.5), ("medium", 3, 25), ("high", 3, 32.5)],
)
def test_preferences_use_quantile_target_and_available_features(model, level, expected_id, raw_target):
    results = model.recommend_by_preferences({"population": level}, k=1)
    result, = results
    assert result.city.urban_centre_id == expected_id
    difference, = result.differences
    assert difference.reference_value == raw_target
    assert result.distance == pytest.approx(difference.contribution)


def test_adjusting_preference_weights_changes_winner(model):
    targets = {"population": "low", "population_density_per_km2": "high"}
    population_first = {"population": 4, "population_density_per_km2": 1}
    density_first = {"population": 1, "population_density_per_km2": 4}
    assert model.recommend_by_preferences(targets, population_first)[0].city.urban_centre_id == 2
    results = model.recommend_by_preferences(targets, density_first)
    assert results[0].city.urban_centre_id == 4
    assert 3 not in {result.city.urban_centre_id for result in results}


@pytest.mark.parametrize(
    "targets, weights, message",
    [
        ({}, None, "positive"),
        ({"population": "highest"}, None, "level"),
        ({"built_up_share": "high"}, None, "No data"),
        ({"population": "low"}, {"built_up_share": 1}, "without a target"),
    ],
)
def test_invalid_preferences(model, targets, weights, message):
    with pytest.raises(ValueError, match=message):
        model.recommend_by_preferences(targets, weights)


def test_comparison_preserves_raw_values_and_missing_data(model):
    comparison = model.compare_cities(4, 3)
    assert (comparison.left.urban_centre_id, comparison.right.urban_centre_id) == (4, 3)
    fields = {item.feature: item for item in comparison.features}
    population = fields["population"]
    assert (population.left_value, population.right_value, population.difference) == (40, 30, -10)
    assert fields["population_density_per_km2"].difference is None
    with pytest.raises(ValueError, match="Unknown urban centre ID 99"):
        model.compare_cities(4, 99)
