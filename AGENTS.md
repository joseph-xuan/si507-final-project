# AGENTS.md — Global City Discovery

## Project context
This repository is for the **SI 507 Fall 2026 Final Project**. We are building **Global City Discovery**, a Python-based, data-driven application that helps users explore and compare cities worldwide and discover cities with similar urban characteristics.

The project is currently in its early design stage. Treat the plan below as a starting point, not as finalized requirements. Prioritize a small, well-tested working system over extra features.

## Proposed scope
- **Primary data:** European Commission's GHS Urban Centre Database (GHS-UCDB R2024A). Each record represents a UCDB urban centre. Verify the exact release, download package, field names, units, missing-value coverage, and reuse and attribution terms before coding against it.
- **City features:** Use population, population density, and built-up area share from a common reference year, subject to field and coverage verification. Use the source urban centre ID as the key and show country and ID to distinguish records with the same name.
- **Core functionality (initial target):**
  1. **Find similar cities.** Select a reference urban centre, optionally adjust feature weights, and get the K nearest other urban centres with a breakdown of their feature differences.
  2. **Recommend by preferences.** Set target levels for selected features without choosing a reference city. Use low, medium, and high as dataset percentile targets, and show their corresponding values in the original units. Rank urban centres by how closely they match the targets.
  3. **Compare cities.** Select two urban centres and view their same-year feature values side by side, with units and differences.
- **Potential extension:** A city-similarity graph or "city hopping" exploration feature, only if it provides meaningful functionality.

## Technical direction
- Use **Python** for the core application; **Streamlit** is the preferred interface.
- Use appropriate libraries such as pandas, NumPy, and scikit-learn when helpful, but keep the core data-structure/algorithm decision explicit and explainable.
- Model cities with meaningful object-oriented design (for example, a `City` or `CityRecommender` class), without introducing unnecessary abstraction.
- **DS&A decision:** Compute exact Top-K results on demand. For each similarity or preference query, score all eligible candidates using the current targets and weights, then return the K lowest-distance results (or all eligible results if fewer than K). Break ties by urban centre ID.
- **Alternative:** A precomputed Top-K neighbor table speeds up repeated city-to-city queries with fixed weights. Changing weights can bring a previously omitted city into the Top-K, and a custom preference target may have no table entry. Test the ranking reversal on a small example. Document the time complexity of both approaches, benchmark query latency under the same fixed weights, and record the table's build time and storage cost.
- **Initial implementation:** Use a full sort to select the Top-K. Consider a size-K heap if benchmarks show a meaningful improvement while preserving the same results and tie-breaking.
- **Provisional similarity metric:** Convert each feature value to its percentile within the dataset. Score each candidate by summing the absolute percentile gaps from the reference or target, multiplied by the respective feature weights. Smaller scores indicate closer matches. Show original values alongside ranking explanations.
- **Weights and targets:** A weight controls how strongly a feature's gap affects the score. A target sets the level to match. In city-to-city search, the selected urban centre supplies the targets. In preference search, the user supplies them.
- Handle missing values, normalization, feature weights, and inconsistent city identifiers explicitly. Do not label invented results or subjective rankings as data-backed findings.
- Avoid adding LLM features, large infrastructure, or external services unless they solve a clear project need.

## SI 507 requirements
The final repository must include:
- A working application with **at least three distinct data interaction modes**.
- A justified **DS&A choice** and comparison with a straightforward alternative.
- Meaningful **object-oriented design** and real-world data.
- `SPEC.md`: system claims, input/output and data contracts, DS&A rationale and complexity, plus a concrete falsification condition.
- `pytest` tests that verify behavior, edge cases, and catch plausible incorrect implementations.
- `AI_LOG.md`: record significant AI-assisted work, what was accepted or changed, and why.
- Clear setup/run instructions in `README.md`.

## How Codex should work
1. Inspect the existing repository and relevant documents before editing. Do not assume files, datasets, or functions already exist.
2. Before substantial changes, briefly state the proposed approach and trade-offs. Implement in small, reviewable steps.
3. Keep data loading, feature processing, recommendation logic, and user interface separate where practical.
4. Add or update tests when changing core behavior. Run relevant tests after edits; report what passed and what could not be verified.
5. Keep `SPEC.md` aligned with actual behavior and note AI contributions for inclusion in `AI_LOG.md`.
6. State assumptions and limitations clearly. Ask before making major scope or architecture changes.

**Main priority:** Build a trustworthy, explainable city recommender that satisfies the course rubric—not the most complicated application possible.
