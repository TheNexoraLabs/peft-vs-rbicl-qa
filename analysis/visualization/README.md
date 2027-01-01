# Manuscript Figure Generation

The `create_grouped_bar_8.py` script generates the three main numerical comparison figures used in the manuscript:

- `lexical_performance_comparison.pdf` and `.png`
- `semantic_performance_comparison.pdf` and `.png`
- `computational_cost_and_memory_comparison.pdf` and `.png`

The Q1 metric values embedded in the script are rounded to four decimal places from the six per-system files in `results/primary_300/`. Training and QA runtime values are sourced from `results/resource_usage/runtime_measurement_sources.csv`, and peak allocated GPU memory values are sourced from `results/resource_usage/peak_gpu_memory.csv`.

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

The script uses the rounded values embedded in its source; it does not rerun model inference or statistical analysis.