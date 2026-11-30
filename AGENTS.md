# AGENTS.md — Global City Discovery

## Project context
This repository is for the **SI 507 Fall 2026 Final Project**. We are building **Global City Discovery**, a Python-based, data-driven application that helps users explore and compare cities worldwide and discover cities with similar urban characteristics.

The project is currently in its early design stage. Treat the plan below as a starting point, not as finalized requirements. Prioritize a small, well-tested working system over extra features.

## Proposed scope
- **Primary data:** European Commission's GHS Urban Centre Database (UCDB). Start by verifying the dataset, available fields, usage terms, and download process before coding against it.
- **City features:** Possible dimensions include population, density, built-up area, green space, climate, and infrastructure, depending on verified dataset availability.
- **Core functionality (initial target):**
  1. Find cities similar to a selected city.
  2. Recommend cities based on user-selected feature preferences.
  3. Compare cities and explain their differences using actual feature values.
- **Potential extension:** A city-similarity graph or "city hopping" exploration feature, only if it provides meaningful functionality.

## Technical direction
- Use **Python** for the core application; **Streamlit** is the preferred interface.
- Use appropriate libraries such as pandas, NumPy, and scikit-learn when helpful, but keep the core data-structure/algorithm decision explicit and explainable.
- Model cities with meaningful object-oriented design (for example, a `City` or `CityRecommender` class), without introducing unnecessary abstraction.
- Investigate **on-demand similarity calculation and ranking** versus **precomputed Top-K neighbors / a similarity index**. Compare their behavior, time complexity, and measured performance before choosing an approach.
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
