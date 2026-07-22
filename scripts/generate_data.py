from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from meetiq.synthetic_data import generate_synthetic_data

if __name__ == "__main__":
    bundle = generate_synthetic_data()
    for name, frame in bundle.__dict__.items():
        print(f"{name:20s} {len(frame):>8,} rows")
