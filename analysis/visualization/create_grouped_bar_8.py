#!/usr/bin/env python3
"""Create the three manuscript comparison figures used in the paper.

Version 8 consolidates the separate lexical (v3), semantic (v4), and
computational-cost/memory (v7) figure scripts into one reproducible script.
It uses the final RB-ICL labels and validated Q1 values. The corresponding
repository sources are results/primary_300/,
results/resource_usage/runtime_measurement_sources.csv, and
results/resource_usage/peak_gpu_memory.csv.

Outputs (each as PDF and 300-dpi PNG):
  - lexical_performance_comparison
  - semantic_performance_comparison
  - computational_cost_and_memory_comparison

Run from any working directory:
  python create_grouped_bar_8.py
  python create_grouped_bar_8.py --output-dir "C:/path/to/article/figures"
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Safe for scripts run from PowerShell/servers without a GUI.

import matplotlib.pyplot as plt
import numpy as np


# Keep editable vector text in PDF output and use high-resolution PNG previews.
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42

SYSTEMS = [
    "LoRA",
    "DoRA",
    "LoRA + DeepSeek",
    "DoRA + DeepSeek",
    "RB-ICL",
    "RB-ICL + DeepSeek",
]

# Q1 (primary_300) mean per-sample metrics, rounded to four decimals as in
# the manuscript's results tables. These values reproduce the v3/v4 plots,
# with only the retrieval-system display names corrected from RAG to RB-ICL.
LEXICAL_METRICS = {
    "Token F1": [0.6556, 0.6591, 0.6010, 0.5997, 0.4629, 0.1654],
    "ROUGE-L": [0.6853, 0.6849, 0.6215, 0.6200, 0.5155, 0.2043],
    "METEOR": [0.5499, 0.5543, 0.5010, 0.4992, 0.4000, 0.2686],
    "SacreBLEU (per-sample)": [0.5857, 0.5886, 0.5289, 0.5272, 0.3867, 0.0599],
}

SEMANTIC_METRICS = {
    "BERTScore F1": [0.6470, 0.6514, 0.5809, 0.5753, 0.4605, 0.1052],
    "Semantic Similarity": [0.8070, 0.8066, 0.7562, 0.7532, 0.6881, 0.4814],
}

# Final Q1 timing values are taken from the validated runtime provenance in
# results/resource_usage/runtime_measurement_sources.csv. Peak allocated GPU
# memory is sourced from results/resource_usage/peak_gpu_memory.csv. The
# stored timing values are seconds and are converted to minutes for plotting.
# RB-ICL has no training/adaptation stage (N/A).
TRAINING_SECONDS = [13531.81, 31531.08, 15151.93, 32551.80, np.nan, np.nan]
QA_SECONDS = [
    1467.630650,
    1956.859631,
    6388.578393,
    6754.555159,
    652.474631,
    1293.976578,
]
PEAK_GPU_ALLOCATED_GB = [11.622, 13.106, 11.866, 13.350, 7.171, 7.414]

TRAINING_MINUTES = [value / 60 if not np.isnan(value) else np.nan for value in TRAINING_SECONDS]
QA_MINUTES = [value / 60 for value in QA_SECONDS]

# Use one consistent font size across every text element in all three figures.
FIGURE_FONT_SIZE = 18


def _validate_data() -> None:
    """Fail early if any plot series no longer aligns with the six systems."""
    collections = {
        "systems": SYSTEMS,
        **LEXICAL_METRICS,
        **SEMANTIC_METRICS,
        "training time": TRAINING_MINUTES,
        "QA runtime": QA_MINUTES,
        "peak GPU memory": PEAK_GPU_ALLOCATED_GB,
    }
    for name, values in collections.items():
        if len(values) != len(SYSTEMS):
            raise ValueError(
                f"{name!r} has {len(values)} values; expected {len(SYSTEMS)}."
            )
    for metric_name, values in {**LEXICAL_METRICS, **SEMANTIC_METRICS}.items():
        if not all(np.isfinite(v) for v in values):
            raise ValueError(f"Metric {metric_name!r} contains a non-finite value.")


def _save_figure(fig: plt.Figure, output_dir: Path, stem: str, title: str) -> None:
    """Save one figure as vector PDF and 300-dpi PNG."""
    output_dir.mkdir(parents=True, exist_ok=True)
    metadata = {
        "Title": title,
        "Subject": "Q1 primary evaluation (300 questions); RB-ICL naming convention.",
        "Creator": "create_grouped_bar_8.py",
    }
    pdf_path = output_dir / f"{stem}.pdf"
    png_path = output_dir / f"{stem}.png"
    fig.savefig(pdf_path, bbox_inches="tight", metadata=metadata)
    fig.savefig(png_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Created: {pdf_path}")
    print(f"Created: {png_path}")


def make_lexical_figure(output_dir: Path) -> None:
    x = np.arange(len(SYSTEMS))
    n_metrics = len(LEXICAL_METRICS)
    bar_width = 0.18
    fig, ax = plt.subplots(figsize=(14, 7))

    for i, (metric, values) in enumerate(LEXICAL_METRICS.items()):
        offset = (i - (n_metrics - 1) / 2) * bar_width
        ax.bar(x + offset, values, width=bar_width, label=metric)

    ax.set_xlabel("Configuration", fontsize=FIGURE_FONT_SIZE)
    ax.set_ylabel("Score", fontsize=FIGURE_FONT_SIZE)
    ax.set_title(
        "Lexical Performance Comparison Across Configurations",
        fontsize=FIGURE_FONT_SIZE,
        fontweight="bold",
    )
    ax.set_xticks(x)
    ax.set_xticklabels(SYSTEMS, rotation=20, ha="right", fontsize=FIGURE_FONT_SIZE)
    ax.tick_params(axis="y", labelsize=FIGURE_FONT_SIZE)
    ax.set_ylim(0, 0.8)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    ax.legend(fontsize=FIGURE_FONT_SIZE)
    fig.tight_layout()
    _save_figure(fig, output_dir, "lexical_performance_comparison", "Lexical performance comparison")


def make_semantic_figure(output_dir: Path) -> None:
    x = np.arange(len(SYSTEMS))
    bar_width = 0.32
    fig, ax = plt.subplots(figsize=(12, 7))

    for i, (metric, values) in enumerate(SEMANTIC_METRICS.items()):
        offset = (i - 0.5) * bar_width
        ax.bar(x + offset, values, width=bar_width, label=metric)

    ax.set_xlabel("Configuration", fontsize=FIGURE_FONT_SIZE)
    ax.set_ylabel("Score", fontsize=FIGURE_FONT_SIZE)
    ax.set_title(
        "Semantic Performance Comparison Across Configurations",
        fontsize=FIGURE_FONT_SIZE,
        fontweight="bold",
    )
    ax.set_xticks(x)
    ax.set_xticklabels(SYSTEMS, rotation=20, ha="right", fontsize=FIGURE_FONT_SIZE)
    ax.tick_params(axis="y", labelsize=FIGURE_FONT_SIZE)
    ax.set_ylim(0, 0.9)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    ax.legend(fontsize=FIGURE_FONT_SIZE)
    fig.tight_layout()
    _save_figure(fig, output_dir, "semantic_performance_comparison", "Semantic performance comparison")


def make_computational_figure(output_dir: Path) -> None:
    x = np.arange(len(SYSTEMS))
    bar_width = 0.35
    fig, axes = plt.subplots(2, 1, figsize=(13, 11))

    # Panel (a): final training/adaptation and QA timings.
    ax1 = axes[0]
    bars_train = ax1.bar(
        x - bar_width / 2,
        TRAINING_MINUTES,
        width=bar_width,
        label="Training / Adaptation Time",
    )
    bars_qa = ax1.bar(
        x + bar_width / 2,
        QA_MINUTES,
        width=bar_width,
        label="QA Runtime",
    )
    ax1.set_title("(a) Runtime Comparison", fontsize=FIGURE_FONT_SIZE, fontweight="bold")
    ax1.set_ylabel("Runtime (minutes)", fontsize=FIGURE_FONT_SIZE)
    ax1.set_xticks(x)
    ax1.set_xticklabels(SYSTEMS, rotation=20, ha="right")
    ax1.tick_params(axis="both", labelsize=FIGURE_FONT_SIZE)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.set_axisbelow(True)
    ax1.legend(fontsize=FIGURE_FONT_SIZE)

    finite_times = [v for v in TRAINING_MINUTES + QA_MINUTES if np.isfinite(v)]
    ymax = max(finite_times) * 1.17
    ax1.set_ylim(0, ymax)

    for bar, value in zip(bars_train, TRAINING_MINUTES):
        xpos = bar.get_x() + bar.get_width() / 2
        if np.isnan(value):
            ax1.text(xpos, ymax * 0.015, "N/A", ha="center", va="bottom", fontsize=FIGURE_FONT_SIZE)
        else:
            ax1.text(
                xpos,
                value + ymax * 0.012,
                f"{value:.1f}",
                ha="center",
                va="bottom",
                fontsize=FIGURE_FONT_SIZE,
            )

    for bar, value in zip(bars_qa, QA_MINUTES):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            value + ymax * 0.012,
            f"{value:.1f}",
            ha="center",
            va="bottom",
            fontsize=FIGURE_FONT_SIZE,
        )

    # Panel (b): peak allocated GPU memory.
    ax2 = axes[1]
    bars_memory = ax2.bar(x, PEAK_GPU_ALLOCATED_GB)
    ax2.set_title("(b) Peak GPU Memory Usage", fontsize=FIGURE_FONT_SIZE, fontweight="bold")
    ax2.set_xlabel("Configuration", fontsize=FIGURE_FONT_SIZE)
    ax2.set_ylabel("Peak Allocated GPU Memory (GB)", fontsize=FIGURE_FONT_SIZE)
    ax2.set_xticks(x)
    ax2.set_xticklabels(SYSTEMS, rotation=20, ha="right")
    ax2.tick_params(axis="both", labelsize=FIGURE_FONT_SIZE)
    ax2.set_ylim(0, max(PEAK_GPU_ALLOCATED_GB) + 2)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.set_axisbelow(True)

    for bar, value in zip(bars_memory, PEAK_GPU_ALLOCATED_GB):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            value + 0.15,
            f"{value:.3f}",
            ha="center",
            va="bottom",
            fontsize=FIGURE_FONT_SIZE,
        )

    fig.suptitle("Computational Cost and GPU Memory Usage", fontsize=FIGURE_FONT_SIZE, fontweight="bold", y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    _save_figure(
        fig,
        output_dir,
        "computational_cost_and_memory_comparison",
        "Computational cost and GPU memory usage",
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate the lexical, semantic, and computational figures for the manuscript."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "generated_figures_v8",
        help="Directory for the six PDF/PNG outputs (default: generated_figures_v8 next to this script).",
    )
    args = parser.parse_args()
    output_dir = args.output_dir.expanduser().resolve()

    _validate_data()
    print("Generating all three manuscript figures with final Q1 values...")
    print(f"Output directory: {output_dir}")
    make_lexical_figure(output_dir)
    make_semantic_figure(output_dir)
    make_computational_figure(output_dir)
    print("Done. Six figure files were generated (three PDF and three PNG).")


if __name__ == "__main__":
    main()
