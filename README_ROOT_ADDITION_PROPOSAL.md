# Proposed addition to the repository root README

Place the following bullet under the existing `## Results and analysis` list, after the `results/overlap_filtered_280/` bullet:

- `results/exact_overlap_filtered_268/` contains an exact-overlap-controlled 268-example sensitivity subset derived from the primary 300-example evaluation. It excludes the union of 32 exact context/question matches and reuses the original per-example scores; no model was retrained or re-inferred. This subset is not claimed to be free of semantic or paraphrased overlap. Its paired statistical analysis is implemented in `analysis/statistical/exact_overlap_filtered_268_analysis.py`.
