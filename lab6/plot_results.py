"""
plot_results.py  —  Generate report graphs for the MPI Fourier project (proj06).

Usage (run after your mpirun sessions are done):
    python3 plot_results.py

Reads:
    plot.csv         — written by proj06 each run  (period , sum)
    perf_results.csv — appended by proj06 each run (num_cpus,numelements,mega_sums_per_sec)

Writes:
    fourier_sums.png  — Sums[*] vs. period scatterplot
    performance.png   — mega-sums/sec vs. processor count
"""

import csv
import os

import matplotlib.pyplot as plt

# ── Plot 1: Fourier sums scatter ──────────────────────────────────────────────

PLOT_CSV = "plot.csv"

if not os.path.exists(PLOT_CSV):
    print(f"'{PLOT_CSV}' not found — run proj06 at least once first.")
else:
    periods, sums = [], []
    with open(PLOT_CSV) as f:
        for line in f:
            parts = line.split(",")
            if len(parts) < 2:
                continue
            try:
                periods.append(int(parts[0]))
                sums.append(float(parts[1]))
            except ValueError:
                continue

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.scatter(periods, sums, s=8, color="steelblue", alpha=0.8)
    ax.set_xlabel("Period")
    ax.set_ylabel("Fourier Sum")
    ax.set_title("Fourier Analysis: Sum vs. Period")
    ax.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig("fourier_sums.png", dpi=150)
    print("Saved fourier_sums.png")

    # identify the two secret sine-wave periods
    top2 = sorted(range(len(sums)), key=lambda i: abs(sums[i]), reverse=True)[:2]
    print("Secret sine-wave periods:")
    for i in top2:
        print(f"  period = {periods[i]}  (sum = {sums[i]:.1f})")


# ── Plot 2: Performance ───────────────────────────────────────────────────────

PERF_CSV = "perf_results.csv"

if not os.path.exists(PERF_CSV):
    print(f"'{PERF_CSV}' not found — run proj06 with each processor count first.")
else:
    cpus, perf = [], []
    with open(PERF_CSV) as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) < 3:
                continue
            try:
                cpus.append(int(row[0].strip()))
                perf.append(float(row[2].strip()))
            except ValueError:
                continue

    if not cpus:
        print(f"'{PERF_CSV}' is empty or unparseable.")
    else:
        pairs = sorted(zip(cpus, perf))
        cpus, perf = zip(*pairs)

        fig, ax = plt.subplots(figsize=(7, 5))
        ax.plot(cpus, perf, "o-", color="darkorange", linewidth=2, markersize=7)
        ax.set_xlabel("Number of Processors")
        ax.set_ylabel("Mega-Sums per Second")
        ax.set_title("MPI Fourier Performance vs. Processor Count")
        ax.set_xticks(list(cpus))
        ax.grid(True, linestyle="--", alpha=0.4)
        plt.tight_layout()
        plt.savefig("performance.png", dpi=150)
        print("Saved performance.png")
