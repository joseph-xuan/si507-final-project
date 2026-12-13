"""Streamlit interface for the three city exploration modes."""

from pathlib import Path

import streamlit as st

from app_theme import PAGE_CSS, hero_html
from city_discovery.data import load_cities
from city_discovery.models import FEATURES, City
from city_discovery.recommender import PREFERENCE_LEVELS, CityRecommender, SimilarCity


DATA_PATH = Path(__file__).resolve().parent / "data" / "processed" / "urban_centres_2025.csv"
SIMILAR = "Find similar cities"
PREFERENCES = "Recommend by preferences"
COMPARE = "Compare cities"
FEATURE_LABELS = {
    "population": "Population",
    "population_density_per_km2": "Population density",
    "built_up_share": "Built-up area share",
}
MODE_HINTS = {
    SIMILAR: "Pick a reference urban centre and find the closest matches across the selected indicators.",
    PREFERENCES: "No reference city needed: set low, medium, or high targets and rank every urban centre against them.",
    COMPARE: "Put two urban centres side by side with their 2025 values and differences.",
}


@st.cache_resource
def load_catalog(path: Path, modified_ns: int) -> tuple[dict[int, City], CityRecommender]:
    """Reuse the catalog and percentile lookups until the CSV changes."""
    cities = sorted(load_cities(path), key=lambda city: city.label.casefold())
    return {city.urban_centre_id: city for city in cities}, CityRecommender(cities)


def select_city(label: str, cities: dict[int, City], key: str) -> int | None:
    return st.selectbox(
        label,
        list(cities),
        index=None,
        format_func=lambda city_id: cities[city_id].label,
        placeholder="Search by name, country, or UCDB ID",
        key=key,
    )


def format_value(feature: str, value: float | None, difference: bool = False) -> str:
    """Format raw indicators in their display units."""
    if value is None:
        return "Missing"
    sign = "+" if difference and value else ""
    if feature == "built_up_share":
        unit = " pp" if difference else "%"
        return f"{value * 100:{sign},.2f}{unit}"
    unit = " people/km²" if feature == "population_density_per_km2" else " people"
    return f"{value:{sign},.2f}{unit}"


def format_compact(feature: str, value: float | None) -> str:
    """Short headline form of a value; the tables keep full precision."""
    if value is None:
        return "Missing"
    if feature == "built_up_share":
        return f"{value * 100:.1f}%"
    if feature == "population_density_per_km2":
        return f"{value:,.0f} /km²"
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if value >= 1_000:
        return f"{value / 1_000:.1f}K"
    return f"{value:,.0f}"


def open_comparison(reference_id: int, candidate_id: int) -> None:
    st.session_state["compare_left"] = reference_id
    st.session_state["compare_right"] = candidate_id
    st.session_state["mode"] = COMPARE


def show_rankings(results: list[SimilarCity], k: int, reference_id: int | None = None) -> None:
    if not results:
        st.info("No urban centres have values for all selected indicators.")
        return

    st.caption(f"Showing {len(results)} of {k} requested matches. Lower distance means a closer match.")
    target_label = "Target" if reference_id is None else "Reference"
    for rank, result in enumerate(results, start=1):
        with st.expander(f"{rank}. {result.city.label} · Distance {result.distance:.4f}"):
            st.table([
                {
                    "Indicator": FEATURE_LABELS[item.feature],
                    target_label: format_value(item.feature, item.reference_value),
                    "Match": format_value(item.feature, item.candidate_value),
                    "Percentile gap (points)": f"{item.percentile_gap * 100:.2f}",
                    "Weight": item.weight,
                    "Distance contribution": f"{item.contribution:.4f}",
                }
                for item in result.differences
            ])
            if reference_id is not None:
                st.button(
                    "Compare with reference city",
                    key=f"compare_result_{result.city.urban_centre_id}",
                    on_click=open_comparison,
                    args=(reference_id, result.city.urban_centre_id),
                )


def show_similarity(cities: dict[int, City], recommender: CityRecommender) -> None:
    reference_id = select_city("Reference city", cities, "similar_reference")
    st.caption("Give an indicator more weight to prioritize it. Set its weight to zero to exclude it.")
    weights = {}
    for column, feature in zip(st.columns(len(FEATURES)), FEATURES):
        weights[feature] = column.slider(FEATURE_LABELS[feature], 0, 5, 1, key=f"weight_{feature}")
    k = st.number_input("Number of results", min_value=1, max_value=50, value=5, step=1)
    if reference_id is None:
        return
    try:
        results = recommender.similar_cities(reference_id, weights, k)
    except ValueError as error:
        st.warning(str(error))
        return
    st.subheader(f"Closest to {cities[reference_id].label}")
    show_rankings(results, k, reference_id)


def show_preferences(recommender: CityRecommender) -> None:
    selected = st.multiselect(
        "Indicators to match", FEATURES, format_func=FEATURE_LABELS.__getitem__
    )
    if not selected:
        st.info("Choose at least one indicator to see recommendations.")
        return

    preferences = {}
    weights = {}
    for feature in selected:
        target_column, weight_column = st.columns(2)
        label = FEATURE_LABELS[feature]
        level = target_column.selectbox(
            f"{label} target", tuple(PREFERENCE_LEVELS), index=1, format_func=str.capitalize,
            key=f"level_{feature}",
        )
        preferences[feature] = level
        weights[feature] = weight_column.slider(
            f"{label} weight", 1, 5, 1, key=f"preference_weight_{feature}"
        )
        try:
            percentile, value = recommender.preference_target(feature, level)
        except ValueError:
            target_column.caption("No observations for this indicator.")
        else:
            target_column.caption(
                f"{percentile * 100:.0f}th percentile · {format_value(feature, value)}"
            )

    k = st.number_input(
        "Number of recommendations", min_value=1, max_value=50, value=5, step=1
    )
    try:
        results = recommender.recommend_by_preferences(preferences, weights, k)
    except ValueError as error:
        st.warning(str(error))
        return
    st.subheader("Closest to your targets")
    show_rankings(results, k)


def swap_comparison() -> None:
    state = st.session_state
    state["compare_left"], state["compare_right"] = state["compare_right"], state["compare_left"]


def show_comparison(cities: dict[int, City], recommender: CityRecommender) -> None:
    left_column, right_column = st.columns(2)
    with left_column:
        left_id = select_city("Left city", cities, "compare_left")
    with right_column:
        right_id = select_city("Right city", cities, "compare_right")
    if left_id is None or right_id is None:
        st.info("Select both cities to see their 2025 values and differences.")
        return

    st.button("Swap cities", on_click=swap_comparison, disabled=left_id == right_id)
    comparison = recommender.compare_cities(left_id, right_id)
    st.caption(f"Headline values for {comparison.right.label}; change shown relative to {comparison.left.label}.")
    for column, item in zip(st.columns(len(comparison.features)), comparison.features):
        column.metric(
            FEATURE_LABELS[item.feature],
            format_compact(item.feature, item.right_value),
            delta=None if item.difference is None
            else f"{format_value(item.feature, item.difference, difference=True)} vs left",
            delta_color="off",
            help=f"Full value: {format_value(item.feature, item.right_value)}",
        )
    st.table([
        {
            "Indicator": FEATURE_LABELS[item.feature],
            f"Left · {comparison.left.label}": format_value(item.feature, item.left_value),
            f"Right · {comparison.right.label}": format_value(item.feature, item.right_value),
            "Difference (right − left)": format_value(item.feature, item.difference, difference=True),
        }
        for item in comparison.features
    ])
    st.caption("pp = percentage points.")


def main() -> None:
    st.set_page_config(page_title="Global City Discovery", page_icon="🌆", layout="wide")
    st.markdown(PAGE_CSS, unsafe_allow_html=True)
    st.markdown(
        hero_html(
            "Global City Discovery",
            "From the Bund to Broadway",
            "Explore, compare, and find look-alike urban centres worldwide "
            "by population, density, and built-up area.",
        ),
        unsafe_allow_html=True,
    )
    try:
        cities, recommender = load_catalog(DATA_PATH, DATA_PATH.stat().st_mtime_ns)
    except FileNotFoundError:
        st.error("City data is missing. Follow the data preparation steps in README.md.")
        st.stop()
    except (OSError, ValueError) as error:
        st.error(f"Could not load the city data. {error}")
        st.stop()

    mode = st.radio(
        "Explore", (SIMILAR, PREFERENCES, COMPARE), horizontal=True, key="mode",
        label_visibility="collapsed",
    )
    st.markdown(f'<p class="gcd-mode-hint">{MODE_HINTS[mode]}</p>', unsafe_allow_html=True)
    if mode == SIMILAR:
        show_similarity(cities, recommender)
    elif mode == PREFERENCES:
        show_preferences(recommender)
    else:
        show_comparison(cities, recommender)

    st.markdown(
        '<div class="gcd-footer">Data: GHS Urban Centre Database (GHS-UCDB R2024A), '
        "European Commission Joint Research Centre · 2025 epoch. "
        "Skyline illustration is decorative and not drawn from the data.</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
