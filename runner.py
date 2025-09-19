import yaml
import json
import subprocess
import csv
from pathlib import Path

import logging
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

with open("config.yml", "r", encoding="utf-8") as f:
    base_config = yaml.safe_load(f)

config_path = Path(base_config["config_path"])
input_path = base_config.get("input_path", "")
severity = base_config.get("severity", "info")
project_dir = Path(base_config["project_path"])
binary = project_dir / "cmake-build-debug" / "hui_miner1.exe"

with open("list.yml", "r", encoding="utf-8") as f:
    list_cfg = yaml.safe_load(f)

datasets = list_cfg["dataset"]
algorithms = list_cfg["algorithm"]
result_dir = Path("results")
result_dir.mkdir(exist_ok=True)

def parse_log(output: str):
    """
    2025-09-19 15:18:28 - info - Key: Value
    """
    parsed = {}
    for line in output.splitlines():
        if " - info - " in line:
            try:
                _, _, rest = line.split(" - ", 2)
                key, value = rest.split(":", 1)
                parsed[key.strip().lower()] = value.strip()
            except ValueError:
                continue

    algo = parsed.get("algorithm", "")
    join_count = parsed.get("join counts", "")
    num_hui = parsed.get("number of hui", "")
    runtime = parsed.get("runtime", "")
    memory = parsed.get("memory", "")

    if runtime.endswith("ms"):
        try:
            runtime_val = float(runtime.replace("ms", "").strip()) / 1000.0
            runtime = f"{runtime_val:.6f}"
        except:
            pass
    elif runtime.endswith("s"):
        runtime = runtime.replace("s", "").strip()

    if memory.lower().endswith("mb"):
        memory = memory.replace("MB", "").replace("mb", "").strip()

    return algo, join_count, num_hui, runtime, memory

for dataset_name, dataset_info in datasets.items():
    out_csv = result_dir / f"{dataset_name}.csv"
    if out_csv.exists(): 
        out_csv.unlink()
    with open(out_csv, "a", newline="", encoding="utf-8") as f_csv:
        writer = csv.writer(f_csv)
        writer.writerow(["algorithm", "threshold", "join_count", "number_of_hui", "runtime", "memory"])

        for threshold in dataset_info["threshold"]:
            for algo in algorithms:
                config_data = {
                    "input_path": input_path,
                    "severity": severity,
                    "algorithm": algo,
                    "dataset": dataset_name,
                    "minutils_percentage": threshold,
                }
                with open(config_path, "w", encoding="utf-8") as out:
                    json.dump(config_data, out, indent=2)

                logging.info(f"{dataset_name} | {algo} | {threshold}")

                if not binary.exists():
                    logging.error("Binary not found", binary)
                    continue

                # chạy binary
                proc = subprocess.run([str(binary)], cwd=project_dir, capture_output=True, text=True)
                full_output = (proc.stdout or "") + "\n" + (proc.stderr or "")

                algo_p, join_count, num_hui, runtime, memory = parse_log(full_output)
                writer.writerow([algo_p, threshold, join_count, num_hui, runtime, memory])
                logging.info(f"{algo_p}, {threshold}, {join_count}, {num_hui}, {runtime}, {memory}")
