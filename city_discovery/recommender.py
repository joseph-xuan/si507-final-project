"""Exact on-demand city similarity with feature-level explanations."""

import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from itertools import groupby

from .models import FEATURES, City


@dataclass(frozen=True)
class FeatureDifference:
    """A feature's raw values, percentile gap, and weighted contribution."""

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
        if type(k) is not int or k < 1:
            raise ValueError("k must be a positive integer")
        if reference_id not in self._cities:
            raise ValueError(f"Unknown reference urban centre ID {reference_id}")
        if weights is None:
            weights = dict.fromkeys(FEATURES, 1.0)
        if weights.keys() - set(FEATURES):
            raise ValueError("Unknown feature in weights")
        if any(
            not isinstance(weight, (int, float)) or not math.isfinite(weight) or weight < 0
            for weight in weights.values()
        ):
            raise ValueError("Weights must be finite and nonnegative")
        active = [(feature, weights[feature]) for feature in FEATURES if weights.get(feature, 0) > 0]
        if not active:
            raise ValueError("At least one feature weight must be positive")
        missing = [feature for feature, _ in active if reference_id not in self._percentiles[feature]]
        if missing:
            raise ValueError(f"Reference urban centre is missing: {', '.join(missing)}")

        reference = self._cities[reference_id]
        results = []
        for city_id, city in self._cities.items():
            if city_id == reference_id or any(city_id not in self._percentiles[f] for f, _ in active):
                continue
            differences = tuple(
                FeatureDifference(
                    feature,
                    getattr(reference, feature),
                    getattr(city, feature),
                    abs(self._percentiles[feature][city_id] - self._percentiles[feature][reference_id]),
                    weight,
                )
                for feature, weight in active
            )
            results.append(SimilarCity(city, sum(item.contribution for item in differences), differences))
        results.sort(key=lambda result: (result.distance, result.city.urban_centre_id))
        return results[:k]
