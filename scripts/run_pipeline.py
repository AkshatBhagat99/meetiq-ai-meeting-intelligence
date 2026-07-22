from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from meetiq.pipeline import run_full_pipeline

if __name__ == "__main__":
    print(json.dumps(run_full_pipeline(), indent=2))
