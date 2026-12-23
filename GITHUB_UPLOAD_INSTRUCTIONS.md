# GitHub integration instructions

Target repository: `TheNexoraLabs/peft-vs-rbicl-qa`

Target branch: `analysis/exact-overlap-filtered-268` (already created from the reviewed `main` baseline).

Copy these package paths into the repository root, preserving the directory structure:

- `analysis/statistical/exact_overlap_filtered_268_analysis.py`
- `results/exact_overlap_filtered_268/` (all CSV and README files)
- `VALIDATION_REPORT.md` and `REBUILD_VALIDATION.json` may be kept as review artifacts outside the repository or placed under `docs/` after deciding the repository's documentation convention.

Do not copy anything over `results/primary_300/`, `results/overlap_filtered_280/`, the existing Q1 statistical script, notebooks, `CITATION.cff`, or release/DOI metadata. Do not merge this branch yet.

After the files are copied into a local clone:

```bash
git switch analysis/exact-overlap-filtered-268
git status --short
python analysis/statistical/exact_overlap_filtered_268_analysis.py
git diff --check
git add analysis/statistical/exact_overlap_filtered_268_analysis.py results/exact_overlap_filtered_268
git commit -m "Add exact-overlap-filtered 268 sensitivity analysis"
git push -u origin analysis/exact-overlap-filtered-268
```

Then create a **Draft** pull request from `analysis/exact-overlap-filtered-268` into `main`. Review the file list and confirm that no protected Q1/Q2, manuscript, notebook, citation, or DOI files are included.
