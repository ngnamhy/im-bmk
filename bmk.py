import subprocess
import sys

import logging
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

def run_script(script_name):
    logging.info(f"Running {script_name} ...")
    result = subprocess.run([sys.executable, script_name])
    if result.returncode == 0:
        logging.info(f"{script_name} finished successfully")
    else:
        logging.info(f"{script_name} failed with code {result.returncode}")

if __name__ == "__main__":
    run_script("runner.py")
    run_script("plotter.py")
