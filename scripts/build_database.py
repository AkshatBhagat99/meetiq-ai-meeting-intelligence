from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from meetiq.database import build_sqlite_database

if __name__ == "__main__":
    print(build_sqlite_database())
