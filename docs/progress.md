## 2026-12-15 — Milestone 1, repository setup

Reviewed the PushT dataset README and exploration notebook. The dataset README
describes v2.0 while local meta/info.json reports v3.0. No root README exists.
Restored dataset, environment and notebook exclusions alongside the staged
AGENTS.md rule. Added local secrets and generated artifact exclusions.
Git check-ignore confirmed the exclusions and kept the notebook, example
environment and test fixture paths visible. Git diff --check passed.
No setup blocker. Next, document the local v3 layout and notebook setup.

## 2026-12-15 — Milestone 1, PushT baseline

Ran all code cells in notebooks/01_explore.ipynb in order from notebooks/
using ../.venv/bin/python (3.13.5) with MPLBACKEND=Agg. The notebook reads
../data/pusht/meta/info.json, meta/tasks.parquet and data/**/*.parquet
under the same dataset root. All assertions passed on 25,650 frames in
206 episodes at 10 fps. All 25,444 within-episode intervals were within
the notebook's existing 0.001 s tolerance. Plots were not visually reviewed.
No video validation or nested vector validity check was performed.

No execution blocker. The tolerance still needs justification. Missing
timestamps can disappear from diff().dropna(). Next, agree on how to
represent missing timestamps and report affected frames before extraction.

## 2026-12-15 — Milestone 1, notebook walkthrough

Organized notebooks/01_explore.ipynb into dataset inventory, recording
checks, trajectory comparisons, synthetic checks and independent practice.
Kept derived fields separate from source frames. Added regression assertions
for timing anomalies and episode resets. Section 5 supplies a fixture and
expected IDs, leaving the implementation and explanation to the learner.

Ran all cells with nbclient in a fresh datadoctor kernel from notebooks/.
All completed assertions passed. Observed 25,444 measured intervals, 206
undefined intervals and zero irregular intervals at the exploratory 1 ms
tolerance. Three plots rendered. Saved notebook passed nbformat validation.
No execution blocker. Next, complete section 5 and verify the three tables.
