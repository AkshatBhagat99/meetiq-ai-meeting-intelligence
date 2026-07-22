from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from .config import DB_PATH, PROCESSED_DIR

TABLES = ["participants", "projects", "meetings", "transcript", "actions", "decisions", "risks", "questions", "topics", "meeting_metrics"]


def build_sqlite_database(db_path: Path = DB_PATH, processed_dir: Path = PROCESSED_DIR) -> Path:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    with sqlite3.connect(db_path) as connection:
        for table in TABLES:
            csv_path = processed_dir / f"{table}.csv"
            if not csv_path.exists():
                raise FileNotFoundError(f"Missing processed file: {csv_path}")
            frame = pd.read_csv(csv_path)
            frame.to_sql(table, connection, index=False, if_exists="replace")
        connection.executescript(
            """
            CREATE INDEX idx_actions_meeting ON actions(meeting_id);
            CREATE INDEX idx_actions_owner ON actions(owner_id);
            CREATE INDEX idx_actions_status ON actions(status);
            CREATE INDEX idx_transcript_meeting ON transcript(meeting_id);
            CREATE INDEX idx_decisions_meeting ON decisions(meeting_id);
            CREATE INDEX idx_risks_meeting ON risks(meeting_id);
            CREATE INDEX idx_questions_meeting ON questions(meeting_id);
            CREATE VIEW IF NOT EXISTS vw_meeting_analytics AS
            SELECT
                m.meeting_id,
                m.meeting_title,
                m.meeting_date,
                m.department,
                m.project_name,
                m.duration_minutes,
                m.estimated_cost,
                mm.effectiveness_score,
                mm.open_actions,
                mm.overdue_actions,
                mm.decision_count,
                mm.unresolved_question_count
            FROM meetings m
            JOIN meeting_metrics mm ON m.meeting_id = mm.meeting_id;
            """
        )
    return db_path


def query_dataframe(sql: str, db_path: Path = DB_PATH) -> pd.DataFrame:
    with sqlite3.connect(db_path) as connection:
        return pd.read_sql_query(sql, connection)
