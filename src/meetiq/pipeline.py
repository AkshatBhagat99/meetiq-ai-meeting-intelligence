from __future__ import annotations

from .analytics import executive_summary, load_processed_data
from .database import build_sqlite_database
from .modeling import train_overdue_risk_model, train_sentence_classifier
from .synthetic_data import generate_synthetic_data


def run_full_pipeline() -> dict:
    bundle = generate_synthetic_data()
    db_path = build_sqlite_database()
    sentence_metrics = train_sentence_classifier()
    overdue_metrics = train_overdue_risk_model()
    summary = executive_summary(load_processed_data())
    return {
        "database": str(db_path),
        "sentence_model": sentence_metrics,
        "overdue_model": overdue_metrics,
        "summary": summary,
        "rows": {name: len(frame) for name, frame in bundle.__dict__.items()},
    }
