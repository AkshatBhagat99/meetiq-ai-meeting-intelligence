from __future__ import annotations

from pathlib import Path

import pandas as pd

from .config import PROCESSED_DIR


def load_processed_data(processed_dir: Path = PROCESSED_DIR) -> dict[str, pd.DataFrame]:
    names = ["participants", "projects", "meetings", "transcript", "actions", "decisions", "risks", "questions", "topics", "meeting_metrics"]
    return {name: pd.read_csv(processed_dir / f"{name}.csv") for name in names}


def executive_summary(data: dict[str, pd.DataFrame]) -> dict:
    meetings = data["meetings"]
    actions = data["actions"]
    decisions = data["decisions"]
    risks = data["risks"]
    questions = data["questions"]
    metrics = data["meeting_metrics"]
    return {
        "meetings": int(len(meetings)),
        "meeting_hours": round(meetings.duration_minutes.sum() / 60, 1),
        "estimated_cost": round(float(meetings.estimated_cost.sum()), 2),
        "effectiveness_score": round(float(metrics.effectiveness_score.mean()), 1),
        "actions": int(len(actions)),
        "overdue_actions": int(actions.is_overdue.sum()),
        "decisions": int(len(decisions)),
        "open_high_risks": int(((risks.status != "Closed") & risks.severity.isin(["Critical", "High"])).sum()),
        "unresolved_questions": int((questions.resolved_flag == 0).sum()),
    }
