"""Exact city rankings and raw-value comparisons."""

import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from itertools import groupby

from .models import FEATURES, City


PREFERENCE_LEVELS = {"low": 0.25, "medium": 0.50, "high": 0.75}


@dataclass(frozen=True)
class FeatureDifference:
    """Raw target and candidate values, percentile gap, and weighted contribution."""

    feature: str
    reference_value: float
    candidate_value: float
    percentile_gap: float
    weight: float

    @property
    def contribution(self) -> float:
        return self.percentile_gap * self.weight


@dataclass(frozen=True)
class SimilarCity:
    """A ranked candidate and the feature differences that explain its score."""

    city: City
    distance: float
    differences: tuple[FeatureDifference, ...]


@dataclass(frozen=True)
class ComparedFeature:
    """Raw values for one feature in left-to-right comparison order."""

    feature: str
    left_value: float | None
    right_value: float | None

    @property
    def difference(self) -> float | None:
        if self.left_value is None or self.right_value is None:
            return None
        return self.right_value - self.left_value


@dataclass(frozen=True)
class CityComparison:
    """Two city records and their raw feature comparisons."""

    left: City
    right: City
    features: tuple[ComparedFeature, ...]


class CityRecommender:
    """Rank cities by weighted absolute percentile distance, then source ID."""

    def __init__(self, cities: Iterable[City]):
        self._cities = {}
        for city in cities:
            if city.urban_centre_id in self._cities:
                raise ValueError(f"Duplicate urban centre ID {city.urban_centre_id}")
            self._cities[city.urban_centre_id] = city
        self._percentiles = {
            feature: self._feature_percentiles(feature) for feature in FEATURES
        }
        # Percentile dictionaries follow the sorted raw value order.
        self._sorted_values = {
            feature: tuple(getattr(self._cities[city_id], feature) for city_id in ranks)
            for feature, ranks in self._percentiles.items()
        }

    def _feature_percentiles(self, feature: str) -> dict[int, float]:
        values = sorted(
            (value, city_id)
            for city_id, city in self._cities.items()
            if (value := getattr(city, feature)) is not None
        )
        percentiles = {}
        start = 0
        for _, group in groupby(values, key=lambda item: item[0]):
            ids = [city_id for _, city_id in group]
            midpoint = start + (len(ids) - 1) / 2
            rank = midpoint / (len(values) - 1) if len(values) > 1 else 0.5
            percentiles.update(dict.fromkeys(ids, rank))
            start += len(ids)
        return percentiles

    def similar_cities(
        self,
        reference_id: int,
        weights: Mapping[str, float] | None = None,
        k: int = 5,
    ) -> list[SimilarCity]:
        """Return up to k other centres with values for all active features."""
        reference = self._get_city(reference_id)
        active = self._active_weights(FEATURES, weights)
        missing = [feature for feature in active if reference_id not in self._percentiles[feature]]
        if missing:
            raise ValueError(f"Reference urban centre is missing: {', '.join(missing)}")
        targets = {
            feature: (self._percentiles[feature][reference_id], getattr(reference, feature))
            for feature in active
        }
        return self._rank(targets, active, k, exclude_id=reference_id)

    def recommend_by_preferences(
        self,
        preferences: Mapping[str, str],
        weights: Mapping[str, float] | None = None,
        k: int = 5,
    ) -> list[SimilarCity]:
        """Rank centres against low, medium, or high targets for selected features."""
        for feature, level in preferences.items():
            if feature not in FEATURES:
                raise ValueError(f"Unknown preference feature: {feature}")
            if level not in PREFERENCE_LEVELS:
                raise ValueError(f"Unknown preference level for {feature}: {level}")
        active = self._active_weights(preferences, weights)
        targets = {feature: self.preference_target(feature, preferences[feature]) for feature in active}
        return self._rank(targets, active, k)

    def preference_target(self, feature: str, level: str) -> tuple[float, float]:
        """Return the target percentile and its interpolated value in source units."""
        if feature not in FEATURES:
            raise ValueError(f"Unknown preference feature: {feature}")
        if level not in PREFERENCE_LEVELS:
            raise ValueError(f"Unknown preference level for {feature}: {level}")
        percentile = PREFERENCE_LEVELS[level]
        values = self._sorted_values[feature]
        if not values:
            raise ValueError(f"No data for preference feature: {feature}")
        position = percentile * (len(values) - 1)
        lower, upper = math.floor(position), math.ceil(position)
        value = values[lower] + (values[upper] - values[lower]) * (position - lower)
        return percentile, value

    def compare_cities(self, left_id: int, right_id: int) -> CityComparison:
        """Compare original values for all three project features."""
        left, right = self._get_city(left_id), self._get_city(right_id)
        features = tuple(
            ComparedFeature(feature, getattr(left, feature), getattr(right, feature))
            for feature in FEATURES
        )
        return CityComparison(left, right, features)

    def _get_city(self, city_id: int) -> City:
        try:
            return self._cities[city_id]
        except KeyError:
            raise ValueError(f"Unknown urban centre ID {city_id}") from None

    @staticmethod
    def _active_weights(
        features: Iterable[str], weights: Mapping[str, float] | None
    ) -> dict[str, float]:
        allowed = set(features)
        if weights is None:
            weights = dict.fromkeys(allowed, 1.0)
        if weights.keys() - allowed:
            raise ValueError("Unknown feature in weights or weight without a target")
        if any(
            not isinstance(weight, (int, float)) or not math.isfinite(weight) or weight < 0
            for weight in weights.values()
        ):
            raise ValueError("Weights must be finite and nonnegative")
        active = {feature: weights[feature] for feature in FEATURES if weights.get(feature, 0) > 0}
        if not active:
            raise ValueError("At least one feature weight must be positive")
        return active

    def _rank(
        self,
        targets: Mapping[str, tuple[float, float]],
        weights: Mapping[str, float],
        k: int,
        exclude_id: int | None = None,
    ) -> list[SimilarCity]:
        if type(k) is not int or k < 1:
            raise ValueError("k must be a positive integer")
        results = []
        for city_id, city in self._cities.items():
            if city_id == exclude_id or any(city_id not in self._percentiles[f] for f in targets):
                continue
            differences = tuple(
                FeatureDifference(
                    feature,
                    target_value,
                    getattr(city, feature),
                    abs(self._percentiles[feature][city_id] - target_percentile),
                    weights[feature],
                )
                for feature, (target_percentile, target_value) in targets.items()
            )
            results.append(SimilarCity(city, sum(item.contribution for item in differences), differences))
        results.sort(key=lambda result: (result.distance, result.city.urban_centre_id))
        return results[:k]
