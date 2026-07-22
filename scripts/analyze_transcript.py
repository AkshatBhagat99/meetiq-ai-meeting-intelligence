from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from meetiq.extraction import analyze_lines
from meetiq.preprocessing import parse_speaker_lines


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze a meeting transcript.")
    parser.add_argument("transcript", type=Path)
    parser.add_argument("--meeting-date", default=date.today().isoformat())
    args = parser.parse_args()
    raw = args.transcript.read_text(encoding="utf-8")
    items = analyze_lines(parse_speaker_lines(raw), date.fromisoformat(args.meeting_date))
    print(json.dumps(items, indent=2))


if __name__ == "__main__":
    main()
