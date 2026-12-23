# Exact-overlap-filtered 268-example sensitivity analysis

## Scope and relationship to the other evaluation sets

This directory contains a supplementary sensitivity analysis derived from the original primary evaluation set:

- **Q1 — `primary_300`:** the original 300-example held-out test set.
- **Q2 — `overlap_filtered_280`:** the separate 280-example sensitivity set that excludes the 20 examples with an exact training-context match.
- **`exact_overlap_filtered_268`:** a further, distinct subset formed by excluding the union of 32 unique Q1 examples flagged for exact context and/or exact question overlap.

The 268-example set is not a third model evaluation run and should not be called Q3. It is a post hoc subset of the original Q1 per-example outputs. No model was retrained, and no inference was rerun for this analysis.

## Cohort construction

The 32 excluded examples are the union of three overlap flags:

- 20 examples with an exact context match in the training data;
- 4 examples with an exact context match in validation only;
- 9 examples with an exact question match in training or validation.

One example was flagged by both the validation-only context and exact-question checks, so the union contains 32 unique examples rather than 33. The remaining 268 sample IDs are shared across all six system files.

This cohort controls the identified exact context/question matches only. It is **not evidence that the retained set is completely leakage-free**: semantic, paraphrased, or otherwise near-duplicate overlap was not exhaustively ruled out.

## Data minimization and file contents

The six per-system CSVs contain only:

`sample_id`, `source_dataset`, `split`, and the ten per-example evaluation metrics.

They do not contain source questions, contexts, reference answers, or generated answers. The `sample_id` values reuse the repository's stable SHA-256 identifier convention; the source text used to derive those IDs is not redistributed here.

Other files:

- `all_metrics_summary.csv` — mean of each per-example metric for each of the six systems on these 268 rows. Its SacreBLEU value is the mean of per-example SacreBLEU scores, not corpus-level SacreBLEU.
- `dataset_counts.csv` — retained sample counts by source dataset.
- `token_f1_sensitivity.csv` — Q1 (300) versus this 268-example subset for the primary metric, Token F1.
- `paired_statistics.csv` — the 70 H1–H4 paired metric tests and 10 H5 interaction tests (80 rows total).

Retained source-dataset counts:

| Dataset | n |
|---|---:|
| TweetQA | 73 |
| NLQuAD | 71 |
| CoQA | 67 |
| SQuAD v2 | 57 |
| **Total** | **268** |

## Statistical procedure

The script `analysis/statistical/exact_overlap_filtered_268_analysis.py` applies the same paired-analysis implementation used by the repository's primary 300-example analysis:

- paired comparisons aligned by `sample_id`;
- 20,000 paired bootstrap resamples and 95% percentile confidence intervals;
- two-sided Wilcoxon signed-rank tests;
- matched-pairs rank-biserial effect sizes;
- Holm correction within each hypothesis family.

H1–H4 use the primary analysis random seed (42) and preserve the common sample order in the per-system files. H5 uses seed 142 and lexicographically sorted common sample IDs, matching the repository's interaction-analysis convention.

Run from the repository root:

```bash
python analysis/statistical/exact_overlap_filtered_268_analysis.py
```

The script writes `paired_statistics.csv`, `all_metrics_summary.csv`, `dataset_counts.csv`, and `token_f1_sensitivity.csv` in this directory. It reads the six files in this directory plus the existing Q1 files in `results/primary_300/`. It does not modify the Q1 analysis script or Q1/Q2 outputs.

## Main sensitivity findings

The ordering by mean Token F1 is unchanged across all six systems:

| System | Q1 Token F1 (n=300) | 268 subset Token F1 | Difference |
|---|---:|---:|---:|
| LoRA | 0.655650 | 0.664003 | +0.008353 |
| DoRA | 0.659089 | 0.669894 | +0.010806 |
| LoRA + DeepSeek | 0.601040 | 0.612192 | +0.011153 |
| DoRA + DeepSeek | 0.599742 | 0.610740 | +0.010998 |
| RB-ICL | 0.462856 | 0.465724 | +0.002868 |
| RB-ICL + DeepSeek | 0.165408 | 0.165911 | +0.000503 |

Holm-significant results in the recomputed 268-example paired analysis:

| Hypothesis family | Significant metric tests |
|---|---:|
| H1 — Adapter choice | 0/20 |
| H2 — Adaptation regime | 20/20 |
| H3 — Backbone under PEFT | 0/20 |
| H4 — Backbone within RB-ICL | 10/10 |
| H5 — Backbone × regime interaction | 10/10 |

For H5, the Token F1 interaction estimate is 0.244330 (95% bootstrap CI: [0.179097, 0.310616]; Holm-adjusted p = 5.17 × 10⁻¹⁰).

These are sensitivity results, not a causal estimate of the effect of removing overlap. Q1 remains the primary evaluation set, and the 268-example findings should be interpreted as a robustness check on a specifically filtered subset.


## Numeric precision and statistical reproducibility

The six public per-system CSVs in this directory use the data-minimized metric values from the completed 268-case audit export. They retain only `sample_id`, `source_dataset`, `split`, and the ten per-example metrics; questions, contexts, reference answers, generated answers, and retrieval traces are excluded. The sample IDs and row order are inherited from the validated Q1 subset.

This is intentional: when the earlier compact Q1 CSV values were used to reconstruct the 268 subset, tiny floating-point serialization differences (maximum absolute difference below 5e-12) changed some exact ties among nonzero paired differences. Wilcoxon tie handling and average-rank calculations are sensitive to those ties. Re-running the current analysis script on the audit-export metric values reproduces the archived 268 paired-statistics table for all 80 rows and all six reported statistic fields (absolute tolerance 5e-12). The analysis method and script are unchanged; the canonical input precision/source is now aligned with the audit-derived 268 results.

The resulting Holm-significant counts are H1 0/20, H2 20/20, H3 0/20, H4 10/10, and H5 10/10. These are sensitivity results on an exact-overlap-controlled subset, not proof that semantic or paraphrased overlap is absent and not a causal estimate of the effect of removing overlap.
