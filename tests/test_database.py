from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "meetiq.db"


def test_database_contains_core_tables():
    with sqlite3.connect(DB) as connection:
        tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"meetings", "transcript", "actions", "decisions", "risks", "questions"}.issubset(tables)


def test_executive_view_returns_rows():
    with sqlite3.connect(DB) as connection:
        count = connection.execute("SELECT COUNT(*) FROM vw_meeting_analytics").fetchone()[0]
    assert count == 150
