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
