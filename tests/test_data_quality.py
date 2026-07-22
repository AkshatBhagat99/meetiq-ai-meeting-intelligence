from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"


def test_primary_keys_are_unique():
    checks = {
        "meetings": "meeting_id",
        "transcript": "transcript_id",
        "actions": "action_id",
        "decisions": "decision_id",
        "risks": "risk_id",
        "questions": "question_id",
    }
    for table, key in checks.items():
        frame = pd.read_csv(DATA / f"{table}.csv")
        assert frame[key].is_unique, f"Duplicate keys in {table}"


def test_foreign_keys_are_valid():
    meetings = set(pd.read_csv(DATA / "meetings.csv").meeting_id)
    for table in ["transcript", "actions", "decisions", "risks", "questions", "topics", "meeting_metrics"]:
        frame = pd.read_csv(DATA / f"{table}.csv")
        assert set(frame.meeting_id).issubset(meetings)


def test_metric_ranges():
    metrics = pd.read_csv(DATA / "meeting_metrics.csv")
    assert metrics.effectiveness_score.between(0, 100).all()
    actions = pd.read_csv(DATA / "actions.csv")
    assert actions.confidence_score.between(0, 1).all()
