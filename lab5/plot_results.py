#!/usr/bin/env python3
# Read results.csv (one line per (NUMTRIALS, BLOCKSIZE) run, CSV format from proj05.cu
# with #define CSV enabled), print the rectangular performance table, and save the
# two required graphs.
#
# Expected CSV columns (no header): NUMTRIALS, BLOCKSIZE, MegaTrialsPerSecond
# Example sweep that produces it:
#   for t in 1024 4096 16384 65536 262144 1048576 2097152; do
#     for b in 8 32 64 128 256; do
#       nvcc -DNUMTRIALS=$t -DBLOCKSIZE=$b -o proj05 proj05.cu
#       ./proj05 2>> results.csv
#     done
#   done

import sys
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

CSV_PATH = Path(__file__).parent / "results.csv"
OUT_DIR  = Path(__file__).parent


def load(path: Path) -> pd.DataFrame:
    df = pd.read_csv(
        path,
        header=None,
        names=["NUMTRIALS", "BLOCKSIZE", "MTPS"],
        skipinitialspace=True,
    )
    # If you ran the sweep more than once, keep the fastest measurement per combo.
    df = df.groupby(["NUMTRIALS", "BLOCKSIZE"], as_index=False)["MTPS"].max()
    return df


def print_table(df: pd.DataFrame) -> pd.DataFrame:
    # Rows = NUMTRIALS, Cols = BLOCKSIZE, Cells = MegaTrials/Second.
    table = df.pivot(index="NUMTRIALS", columns="BLOCKSIZE", values="MTPS")
    print("\nPerformance table (MegaTrials/Second)")
    print("Rows = NUMTRIALS, Columns = BLOCKSIZE\n")
    print(table.to_string(float_format=lambda x: f"{x:8.2f}"))
    table.to_csv(OUT_DIR / "results_table.csv")
    return table


def plot_vs_numtrials(df: pd.DataFrame) -> None:
    # Performance vs NUMTRIALS, one colored curve per BLOCKSIZE.
    fig, ax = plt.subplots(figsize=(8, 5))
    for blocksize, sub in df.groupby("BLOCKSIZE"):
        sub = sub.sort_values("NUMTRIALS")
        ax.plot(sub["NUMTRIALS"], sub["MTPS"], marker="o", label=f"BLOCKSIZE={blocksize}")
    ax.set_xscale("log", base=2)
    ax.set_xlabel("NUMTRIALS (log scale)")
    ax.set_ylabel("MegaTrials/Second")
    ax.set_title("CUDA Monte Carlo: Performance vs NUMTRIALS")
    ax.grid(True, which="both", linestyle="--", alpha=0.4)
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUT_DIR / "perf_vs_numtrials.png", dpi=150)
    plt.close(fig)


def plot_vs_blocksize(df: pd.DataFrame) -> None:
    # Performance vs BLOCKSIZE, one colored curve per NUMTRIALS.
    fig, ax = plt.subplots(figsize=(8, 5))
    for numtrials, sub in df.groupby("NUMTRIALS"):
        sub = sub.sort_values("BLOCKSIZE")
        ax.plot(sub["BLOCKSIZE"], sub["MTPS"], marker="o", label=f"NUMTRIALS={numtrials}")
    ax.set_xscale("log", base=2)
    ax.set_xlabel("BLOCKSIZE (log scale)")
    ax.set_ylabel("MegaTrials/Second")
    ax.set_title("CUDA Monte Carlo: Performance vs BLOCKSIZE")
    ax.grid(True, which="both", linestyle="--", alpha=0.4)
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUT_DIR / "perf_vs_blocksize.png", dpi=150)
    plt.close(fig)


def main() -> int:
    if not CSV_PATH.exists():
        print(f"error: {CSV_PATH} not found. Run the sweep first.", file=sys.stderr)
        return 1
    df = load(CSV_PATH)
    print_table(df)
    plot_vs_numtrials(df)
    plot_vs_blocksize(df)
    print(f"\nWrote: results_table.csv, perf_vs_numtrials.png, perf_vs_blocksize.png in {OUT_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
