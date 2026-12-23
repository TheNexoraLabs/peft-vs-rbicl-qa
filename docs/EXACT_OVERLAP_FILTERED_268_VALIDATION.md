# Validation report — exact_overlap_filtered_268

## Scope and GitHub status

This report documents the exact-overlap-filtered 268-example sensitivity package on branch `analysis/exact-overlap-filtered-268` in `TheNexoraLabs/peft-vs-rbicl-qa`.

The branch was created from `main` at baseline commit `0910dea4d37e02483a34c27f3c1c77e9caf51087`. The initial package commit is `dcb207a1d3ac67b23a447fa3ce559a014fc11722`. This validation update adds the missing Token F1 sensitivity output, extends the existing sample manifest with audited cohort flags, documents the 268 subset in the root README, and relocates this report under `docs/`. It does not change `main`, create a pull request, merge, publish a release, or modify DOI metadata.

## Cohort construction and provenance

The 268-example subset is derived from the original Q1 300-example held-out evaluation by excluding the union of 32 unique examples identified by exact context/question overlap checks:

- 20 exact training-context matches;
- 4 validation-only exact-context matches;
- 9 exact-question matches;
- one example is flagged by both validation-only context and exact-question checks, so the union is 32, not 33.

The retained 268 cases are shared across all six systems. This subset is not a new model run, is not Q3, and is not claimed to be completely leakage-free: semantic or paraphrased overlap was not exhaustively audited. No model was retrained and no inference was rerun.

## Manifest validation

The existing `results/sample_manifest.csv` retains its original 300 rows and original five columns, with four audit fields appended:

- `in_exact_overlap_filtered_268`
- `has_train_context_match`
- `has_validation_only_context_match`
- `has_exact_question_match`

The 268 inclusion flag is the complement of the union of the three exclusion flags. Expected flag totals are 268 included, 20 training-context matches, 4 validation-only context matches, and 9 exact-question matches. One row has two exclusion flags.

## Six public per-system files

Each file in `results/exact_overlap_filtered_268/` contains 268 rows and the same ordered sample IDs. The schema is limited to `sample_id`, `source_dataset`, `split`, and ten numeric evaluation metrics. Questions, contexts, reference answers, generated answers, and retrieval traces are not redistributed.

All 16,080 metric cells (six systems × 268 examples × ten metrics) were validated against the audit-derived canonical values within absolute tolerance `5e-12`. The maximum observed difference was below that tolerance.

## Statistical reproducibility

The unchanged analysis script `analysis/statistical/exact_overlap_filtered_268_analysis.py` generates:

- `paired_statistics.csv`: 80 rows (70 H1–H4 paired metric tests and 10 H5 interaction tests);
- `all_metrics_summary.csv`: 60 rows;
- `dataset_counts.csv`: four rows;
- `token_f1_sensitivity.csv`: six rows.

The canonical per-system metrics were taken from the completed audit export and data-minimized before publication. The current script reproduces the archived 268 paired-statistics table for all 80 rows and all six reported statistic fields (`effect_estimate`, `ci_lower`, `ci_upper`, `p`, `holm_adjusted_p`, and `rank_biserial`) within absolute tolerance `5e-12`.

The earlier discrepancy arose because compact Q1 CSV serialization and the audit-export representation differ by tiny floating-point amounts. Those differences can change exact ties among nonzero paired differences and therefore affect Wilcoxon tie correction and average-rank effect calculations. This is an input-precision/serialization issue, not a change in statistical method.

Holm-significant counts are H1 0/20, H2 20/20, H3 0/20, H4 10/10, and H5 10/10. For H5 Token F1, the interaction estimate is 0.2443303486, 95% bootstrap CI [0.1790970445, 0.3106159318], raw p = 9.5804868054e-11, and Holm-adjusted p = 5.1867042345e-10.

## Files deliberately excluded

The public package excludes the merged audit file containing questions, reference answers, and predictions; the 32-row exclusion manifest containing question/answer text; audit bundles; and notebook outputs containing original text or retrieval traces.

## Protected files and scope

The existing Q1 and Q2 per-system results, primary statistical analysis script, notebooks, manuscript, `CITATION.cff`, Zenodo DOI metadata, and release metadata are outside this change. The new analysis script reads the Q1 files only as comparison inputs for the Token F1 sensitivity summary; it does not modify them.
