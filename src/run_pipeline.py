"""Run the complete data pipeline in a fresh project environment."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable


def run(script: str) -> None:
    subprocess.run([PYTHON, str(ROOT / script)], cwd=ROOT, check=True)


def main() -> None:
    run("src/generate_sample_data.py")
    run("src/analyze_sales.py")
    subprocess.run([PYTHON, "-m", "pytest", "-q"], cwd=ROOT, check=True)
    print("Pipeline, SQLite reporting, and tests completed successfully.")


if __name__ == "__main__":
    main()
