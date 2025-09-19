import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

import logging
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)


result_dir = Path("results")
out_dir = Path("plots")
out_dir.mkdir(exist_ok=True)

markers = ["o", "s", "D", "^", "v", "x", "*", "P", "H"]

for csv_file in result_dir.glob("*.csv"):
    dataset_name = csv_file.stem
    df = pd.read_csv(csv_file)

    df["threshold"] = pd.to_numeric(df["threshold"], errors="coerce")
    df["runtime"] = pd.to_numeric(df["runtime"], errors="coerce")
    df["memory"] = pd.to_numeric(df["memory"], errors="coerce")

    plt.figure()
    for i, (algo, group) in enumerate(df.groupby("algorithm")):
        plt.plot(
            group["threshold"],
            group["runtime"],
            marker=markers[i % len(markers)],
            label=algo,
            linewidth=1.5
        )
    plt.xlabel("Threshold")
    plt.ylabel("Runtime (s)")
    plt.title(f"Runtime vs Threshold ({dataset_name})")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.savefig(out_dir / f"{dataset_name}_runtime.png", dpi=150)
    plt.close()

    plt.figure()
    for i, (algo, group) in enumerate(df.groupby("algorithm")):
        plt.plot(
            group["threshold"],
            group["memory"],
            marker=markers[i % len(markers)],
            label=algo,
            linewidth=1.5
        )
    plt.xlabel("Threshold")
    plt.ylabel("Memory (MB)")
    plt.title(f"Memory vs Threshold ({dataset_name})")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.savefig(out_dir / f"{dataset_name}_memory.png", dpi=150)
    plt.close()

    logging.info(f"Saved plots for {dataset_name}")
