#!/usr/bin/env python3
"""Reproducible paired analysis for the exact-overlap-filtered 268-case subset.

This script reads only data-minimized per-sample metric CSVs. It does not require
or expose questions, contexts, reference answers, or generated predictions.

Run from the repository root:
    python analysis/statistical/exact_overlap_filtered_268_analysis.py

The primary 300-example analysis script and its outputs are left unchanged.
"""

from __future__ import annotations

from pathlib import Path
import argparse

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon
from statsmodels.stats.multitest import multipletests

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "results" / "exact_overlap_filtered_268"
PRIMARY_DIR = ROOT_DIR / "results" / "primary_300"

FILES = {
    "LoRA": "lora.csv",
    "DoRA": "dora.csv",
    "LoRA + DeepSeek": "lora_deepseek.csv",
    "DoRA + DeepSeek": "dora_deepseek.csv",
    "RB-ICL": "rb_icl.csv",
    "RB-ICL + DeepSeek": "rb_icl_deepseek.csv",
}

METRICS = [
    "exact_match",
    "token_f1",
    "rouge1",
    "rougeL",
    "meteor",
    "bertscore_precision",
    "bertscore_recall",
    "bertscore_f1",
    "semantic_similarity",
    "sacrebleu",
]

N_BOOTSTRAP = 20_000
CONFIDENCE_LEVEL = 0.95
RANDOM_SEED = 42
ALPHA = 0.05


def load_model_csv(model_name: str, path: Path) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(f"Missing {model_name} input file: {path}")

    df = pd.read_csv(path)
    required = ["sample_id", "source_dataset", "split", *METRICS]
    missing = [column for column in required if column not in df.columns]
    if missing:
        raise ValueError(f"{model_name} is missing columns: {missing}")

    df = df[required].copy()
    df["sample_id"] = df["sample_id"].astype("string").str.strip()
    if df["sample_id"].isna().any() or (df["sample_id"] == "").any():
        raise ValueError(f"{model_name} contains blank sample IDs")
    if df["sample_id"].duplicated().any():
        raise ValueError(f"{model_name} contains duplicate sample IDs")

    for metric in METRICS:
        df[metric] = pd.to_numeric(df[metric], errors="coerce")
    if df[METRICS].isna().any().any():
        bad = df[METRICS].isna().sum()
        raise ValueError(f"{model_name} has missing/non-numeric metrics: {bad[bad > 0].to_dict()}")

    if len(df) != 268:
        raise ValueError(f"{model_name} must contain 268 rows; found {len(df)}")
    return df


def validate_common_cohort(model_data: dict[str, pd.DataFrame]) -> list[str]:
    first_name = next(iter(model_data))
    first = model_data[first_name]
    expected = set(first["sample_id"])
    first_order = first["sample_id"].tolist()
    for name, df in model_data.items():
        current = set(df["sample_id"])
        if current != expected:
            raise ValueError(f"{name} does not have the same 268 sample IDs as {first_name}")
        if df["sample_id"].tolist() != first_order:
            raise ValueError(f"{name} does not preserve the common sample order used by {first_name}")
        aligned = first[["sample_id", "source_dataset", "split"]].merge(
            df[["sample_id", "source_dataset", "split"]],
            on="sample_id",
            suffixes=("__reference", "__current"),
            validate="one_to_one",
        )
        for field in ["source_dataset", "split"]:
            if not (aligned[f"{field}__reference"] == aligned[f"{field}__current"]).all():
                raise ValueError(f"{name} has inconsistent {field} metadata for matched sample IDs")
    return sorted(expected)


def bootstrap_mean_difference(
    differences: np.ndarray,
    rng: np.random.Generator,
) -> tuple[float, float, float]:
    differences = np.asarray(differences, dtype=float)
    differences = differences[np.isfinite(differences)]
    n = len(differences)
    if n == 0:
        return np.nan, np.nan, np.nan

    observed = float(np.mean(differences))
    indices = rng.integers(0, n, size=(N_BOOTSTRAP, n))
    bootstrap_means = differences[indices].mean(axis=1)
    alpha = 1.0 - CONFIDENCE_LEVEL
    lower = float(np.quantile(bootstrap_means, alpha / 2))
    upper = float(np.quantile(bootstrap_means, 1 - alpha / 2))
    return observed, lower, upper


def wilcoxon_p_value(differences: np.ndarray) -> float:
    differences = np.asarray(differences, dtype=float)
    differences = differences[np.isfinite(differences)]
    differences = differences[differences != 0]
    if len(differences) == 0:
        return np.nan
    try:
        return float(wilcoxon(
            differences,
            alternative="two-sided",
            zero_method="wilcox",
            method="auto",
        ).pvalue)
    except ValueError:
        return np.nan


def rank_biserial(differences: np.ndarray) -> float:
    differences = np.asarray(differences, dtype=float)
    differences = differences[np.isfinite(differences)]
    differences = differences[differences != 0]
    if len(differences) == 0:
        return np.nan
    ranks = pd.Series(np.abs(differences)).rank(method="average").to_numpy()
    positive = ranks[differences > 0].sum()
    negative = ranks[differences < 0].sum()
    total = positive + negative
    return float((positive - negative) / total) if total else np.nan


def analyze_pair(
    model_data: dict[str, pd.DataFrame],
    model_a: str,
    model_b: str,
    contrast: str,
    family: str,
    rng: np.random.Generator,
) -> list[dict]:
    # Preserve model A's row order, as the primary 300-example analysis does
    # through a left-sided one-to-one merge on sample_id.
    a = model_data[model_a].set_index("sample_id")
    b = model_data[model_b].set_index("sample_id")
    common = model_data[model_a]["sample_id"].tolist()
    if len(common) != 268 or set(common) != set(b.index):
        raise ValueError(f"{contrast} does not have exactly 268 aligned paired samples")

    rows = []
    for metric in METRICS:
        # Positive values indicate model B is higher than model A.
        differences = b.loc[common, metric].to_numpy(dtype=float) - a.loc[common, metric].to_numpy(dtype=float)
        estimate, lower, upper = bootstrap_mean_difference(differences, rng)
        rows.append({
            "analysis_type": "paired_comparison",
            "hypothesis_family": family,
            "contrast": contrast,
            "metric": metric,
            "n_paired": len(differences),
            "effect_estimate": estimate,
            "ci_lower": lower,
            "ci_upper": upper,
            "p": wilcoxon_p_value(differences),
            "holm_adjusted_p": np.nan,
            "rank_biserial": rank_biserial(differences),
        })
    return rows


def interaction_analysis(model_data: dict[str, pd.DataFrame]) -> list[dict]:
    # Match the primary analysis: lexicographically sorted sample IDs and seed 142.
    common = set(model_data["LoRA"]["sample_id"])
    for name in FILES:
        common &= set(model_data[name]["sample_id"])
    common_ids = sorted(common)
    if len(common_ids) != 268:
        raise ValueError(f"H5 has {len(common_ids)} common samples; expected 268")

    indexed = {name: df.set_index("sample_id") for name, df in model_data.items()}
    rng = np.random.default_rng(RANDOM_SEED + 100)
    rows = []

    for metric in METRICS:
        lora = indexed["LoRA"].loc[common_ids, metric].to_numpy(dtype=float)
        dora = indexed["DoRA"].loc[common_ids, metric].to_numpy(dtype=float)
        lora_ds = indexed["LoRA + DeepSeek"].loc[common_ids, metric].to_numpy(dtype=float)
        dora_ds = indexed["DoRA + DeepSeek"].loc[common_ids, metric].to_numpy(dtype=float)
        rb_icl = indexed["RB-ICL"].loc[common_ids, metric].to_numpy(dtype=float)
        rb_icl_ds = indexed["RB-ICL + DeepSeek"].loc[common_ids, metric].to_numpy(dtype=float)

        peft_effect = ((lora_ds + dora_ds) / 2) - ((lora + dora) / 2)
        rb_icl_effect = rb_icl_ds - rb_icl
        interaction = peft_effect - rb_icl_effect
        estimate, lower, upper = bootstrap_mean_difference(interaction, rng)
        rows.append({
            "analysis_type": "interaction",
            "hypothesis_family": "H5_backbone_x_regime_interaction",
            "contrast": "PEFT backbone effect minus RB-ICL backbone effect",
            "metric": metric,
            "n_paired": len(interaction),
            "effect_estimate": estimate,
            "ci_lower": lower,
            "ci_upper": upper,
            "p": wilcoxon_p_value(interaction),
            "holm_adjusted_p": np.nan,
            "rank_biserial": rank_biserial(interaction),
        })

    return rows


def apply_holm(results: pd.DataFrame) -> pd.DataFrame:
    results = results.copy()
    for _, group in results.groupby("hypothesis_family", sort=False):
        valid = group["p"].notna()
        if valid.any():
            adjusted = multipletests(group.loc[valid, "p"].to_numpy(), alpha=ALPHA, method="holm")[1]
            results.loc[group.index[valid], "holm_adjusted_p"] = adjusted
    return results


def build_summaries(model_data: dict[str, pd.DataFrame], output_dir: Path) -> None:
    summary_rows = []
    for name, df in model_data.items():
        for metric in METRICS:
            summary_rows.append({
                "system": FILES[name].removesuffix(".csv"),
                "metric": metric,
                "mean": float(df[metric].mean()),
                "n": len(df),
            })
    pd.DataFrame(summary_rows).to_csv(output_dir / "all_metrics_summary.csv", index=False, float_format="%.15g")

    first = next(iter(model_data.values()))
    counts = first["source_dataset"].value_counts().rename_axis("source_dataset").reset_index(name="n")
    counts.to_csv(output_dir / "dataset_counts.csv", index=False)

    sensitivity_rows = []
    for model_name, filename in FILES.items():
        primary_path = PRIMARY_DIR / filename
        if not primary_path.is_file():
            raise FileNotFoundError(f"Missing Q1 comparison file: {primary_path}")
        primary = pd.read_csv(primary_path)
        if "sample_id" not in primary.columns or "token_f1" not in primary.columns:
            raise ValueError(f"Invalid Q1 file schema: {primary_path}")
        primary["sample_id"] = primary["sample_id"].astype("string").str.strip()
        subset = model_data[model_name]
        if set(subset["sample_id"]) - set(primary["sample_id"]):
            raise ValueError(f"{model_name} 268 subset contains IDs absent from Q1")
        q1_mean = float(pd.to_numeric(primary["token_f1"], errors="raise").mean())
        subset_mean = float(subset["token_f1"].mean())
        sensitivity_rows.append({
            "system": model_name,
            "n_q1": len(primary),
            "n_exact_overlap_filtered_268": len(subset),
            "tokenf1_q1_300": q1_mean,
            "tokenf1_exact_overlap_filtered_268": subset_mean,
            "delta_268_minus_300": subset_mean - q1_mean,
        })
    pd.DataFrame(sensitivity_rows).to_csv(output_dir / "token_f1_sensitivity.csv", index=False, float_format="%.15g")


def main() -> int:
    global ROOT_DIR, DATA_DIR, PRIMARY_DIR
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
        help="Repository root (defaults to the parent of analysis/statistical).",
    )
    args = parser.parse_args()
    ROOT_DIR = args.root.resolve()
    DATA_DIR = ROOT_DIR / "results" / "exact_overlap_filtered_268"
    PRIMARY_DIR = ROOT_DIR / "results" / "primary_300"

    model_data = {
        name: load_model_csv(name, DATA_DIR / filename)
        for name, filename in FILES.items()
    }
    sample_ids = validate_common_cohort(model_data)
    if len(sample_ids) != 268:
        raise ValueError(f"Expected 268 common sample IDs; found {len(sample_ids)}")

    # Preserve the same comparison order and one shared RNG stream as Q1 analysis.
    rng = np.random.default_rng(RANDOM_SEED)
    comparisons = {
        "H1_adapter": [("LoRA", "DoRA"), ("LoRA + DeepSeek", "DoRA + DeepSeek")],
        "H2_regime": [("RB-ICL", "LoRA"), ("RB-ICL", "DoRA")],
        "H3_backbone": [("LoRA", "LoRA + DeepSeek"), ("DoRA", "DoRA + DeepSeek")],
        "H4_rb_icl_reasoning": [("RB-ICL", "RB-ICL + DeepSeek")],
    }

    rows = []
    for family, pairs in comparisons.items():
        for model_a, model_b in pairs:
            contrast = f"{model_b} vs {model_a}"
            rows.extend(analyze_pair(model_data, model_a, model_b, contrast, family, rng))

    rows.extend(interaction_analysis(model_data))
    results = apply_holm(pd.DataFrame(rows))

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    results.to_csv(DATA_DIR / "paired_statistics.csv", index=False, float_format="%.15g")
    build_summaries(model_data, DATA_DIR)

    significance = results.assign(significant=results["holm_adjusted_p"] < ALPHA).groupby("hypothesis_family")["significant"].agg(["sum", "count"])
    print(f"Validated {len(sample_ids)} common sample IDs across six systems.")
    print("Holm-significant metric tests by family:")
    print(significance.to_string())
    print(f"Outputs written to: {DATA_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
