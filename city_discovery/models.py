"""Domain records used by Global City Discovery."""

from dataclasses import dataclass


FEATURES = ("population", "population_density_per_km2", "built_up_share")


@dataclass(frozen=True)
class City:
    """A 2025 UCDB urban centre and its measured and derived values.

    In a validated catalog, the integer source ID is unique. Names and
    countries may be empty. Missing numeric values are represented by None.
    Numeric values that are present are finite and nonnegative, area in km²
    is positive, and built-up share is a fraction from 0 through 1.
    """

    urban_centre_id: int
    name: str
    country: str
    population: float | None
    area_km2: float | None
    built_up_area_m2: float | None
    population_density_per_km2: float | None
    built_up_share: float | None

    @property
    def label(self) -> str:
        """Show the source ID even for unnamed or identically named centres."""
        location = ", ".join(part for part in (self.name, self.country) if part)
        return f"{location or 'Unnamed urban centre'} ({self.urban_centre_id})"
