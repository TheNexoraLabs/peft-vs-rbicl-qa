# Manuscript Figure Generation

The `create_grouped_bar_8.py` script generates the three main numerical comparison figures used in the manuscript:

- `lexical_performance_comparison.pdf` and `.png`
- `semantic_performance_comparison.pdf` and `.png`
- `computational_cost_and_memory_comparison.pdf` and `.png`

## Data provenance

The Q1 lexical and semantic metric values embedded in the script are rounded to four decimal places from the six per-system files in `results/primary_300/`. Training and QA runtime values are sourced from `results/resource_usage/runtime_measurement_sources.csv`, and peak allocated GPU memory values are sourced from `results/resource_usage/peak_gpu_memory.csv`. The values are stored in the script for deterministic figure regeneration; the script does not rerun model inference or statistical analysis.

## Figure typography

A shared Matplotlib base font size of 18 pt is applied consistently to titles, axis labels, tick labels, legends, category labels, and value annotations across all three figures. The effective font size in the manuscript is smaller because the vector figures are scaled when included in LaTeX (currently at `0.95\textwidth`). The embedded PDF text remains vector/editable.

## Requirements

- Python 3
- NumPy
- Matplotlib

## Usage

Run from the repository root:

```bash
python analysis/visualization/create_grouped_bar_8.py --output-dir figures
```

The script validates that all plotted series contain six system values and writes vector PDF files and 300-dpi PNG previews.
