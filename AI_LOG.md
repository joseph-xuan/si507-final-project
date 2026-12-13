# AI-assisted work

## 2026-11-30

- Reviewed the course specification and discussed the app's three modes,
  percentile-based distance, and choice of on-demand Top-K. The user approved
  the interaction and distance design and confirmed on-demand computation for
  dynamic weights and targets.
- Downloaded and inspected the official UCDB v1.2 release. The user approved
  generating a UTF-8 CSV from the General Characteristics and GHSL layers.
  The processing script keeps source units so the two derived indicators can
  be independently verified.

- At the user's direction, implemented the first core mode against the prepared
  CSV. Used average ranks for tied percentile values and added tests for
  ranking reversals, missing features, and deterministic ties.

## 2026-12-01

- Implemented the requested preference recommendations and city comparisons.
  Reused the similarity ranking for preference queries. Selected percentile
  targets of 25, 50, and 75 to give each preference level a concrete meaning.

## 2026-12-02

- Connected city similarity and comparison in Streamlit, with a direct
  handoff from each ranked match to its comparison. Verified the handoff
  and independent city selection using Streamlit AppTest and the UCDB CSV.

- At the user's request, exposed preference recommendations in Streamlit and
  added city swapping to comparison. The target preview uses the same quantile
  calculation as ranking so the displayed and scored targets stay aligned.

- Added the requested DS&A benchmark using the UCDB CSV and the production
  ranker. Used complete tables on smaller samples and measured a 100-reference
  table against the full candidate pool to keep the default run practical.

## 2026-12-13

- Asked Codex to review the final deliverables and compare them with the
  repository. The review found that running `pytest` directly in a fresh
  clone failed during imports. Asked Codex to fix it and document the
  workflow. Kept a small pytest configuration and added the test dependency
  so the grader can run `pytest` directly. Updated the README with the
  Python version and setup, test, and launch commands.
- Asked Codex to run Streamlit locally, then tried all three modes manually.
  Noticed a garbled country label and asked Codex to check the other labels.
  Kept exact corrections for the five affected names in both the checked-in
  CSV and its generator so future exports retain the corrections.
- Asked Codex to add a test for the falsification condition. Kept a small
  fixture with hand-calculated expected IDs so the test checks the complete
  ranking independently of the ranker. Retained the Puerto Montt benchmark
  example to demonstrate why changing weights requires a fresh search.
- Asked Codex to document the validated city data constraints, publish the
  changes, and repeat the setup and verification from a fresh GitHub clone.
- Asked Claude Code to restyle the Streamlit front end around the project's
  city theme, after tagging the previous version as `v0.1-pre-ui-theme`.
  Accepted an original hand-drawn SVG skyline (Shanghai's Pudong on the left,
  Manhattan on the right) as a decorative banner instead of a photograph, to
  avoid image licensing questions, plus a light theme,
  pill-style mode selector, compact headline metrics in compare mode, and a
  data attribution footer. Styling lives in `app_theme.py`; ranking and data
  code are unchanged and all tests still pass. The footer states that the
  skyline is decorative and not drawn from the data.
