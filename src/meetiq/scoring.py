from __future__ import annotations

import numpy as np
import pandas as pd


def safe_ratio(numerator: float, denominator: float) -> float:
    return float(numerator / denominator) if denominator else 0.0


def calculate_meeting_metrics(
    meetings: pd.DataFrame,
    actions: pd.DataFrame,
    decisions: pd.DataFrame,
    questions: pd.DataFrame,
    transcript: pd.DataFrame,
) -> pd.DataFrame:
    records: list[dict] = []
    for meeting in meetings.itertuples(index=False):
        mid = meeting.meeting_id
        a = actions[actions.meeting_id == mid]
        d = decisions[decisions.meeting_id == mid]
        q = questions[questions.meeting_id == mid]
        t = transcript[transcript.meeting_id == mid]

        action_clarity = safe_ratio(((a.owner_name.notna()) & (a.due_date.notna())).sum(), len(a))
        completion_rate = safe_ratio((a.status == "Completed").sum(), len(a))
        decision_rate = min(1.0, safe_ratio(len(d), max(1, meeting.agenda_topic_count)))
        agenda_coverage = float(getattr(meeting, "agenda_coverage", 0.75))

        if t.empty:
            participation_balance = 0.0
        else:
            counts = t.groupby("speaker_id").size().to_numpy(dtype=float)
            shares = counts / counts.sum()
            normalized_entropy = -np.sum(shares * np.log(shares + 1e-12)) / np.log(max(2, len(shares)))
            participation_balance = float(np.clip(normalized_entropy, 0, 1))

        effectiveness = 100 * (
            0.30 * decision_rate
            + 0.25 * action_clarity
            + 0.20 * completion_rate
            + 0.15 * participation_balance
            + 0.10 * agenda_coverage
        )
        resolved_rate = safe_ratio((q.resolved_flag == 1).sum(), len(q))
        cost_per_decision = safe_ratio(meeting.estimated_cost, len(d))
        cost_per_completed_action = safe_ratio(meeting.estimated_cost, (a.status == "Completed").sum())

        records.append(
            {
                "meeting_id": mid,
                "decision_rate": round(decision_rate, 4),
                "action_clarity_rate": round(action_clarity, 4),
                "completion_rate": round(completion_rate, 4),
                "participation_balance": round(participation_balance, 4),
                "agenda_coverage": round(agenda_coverage, 4),
                "question_resolution_rate": round(resolved_rate, 4),
                "effectiveness_score": round(effectiveness, 2),
                "cost_per_decision": round(cost_per_decision, 2),
                "cost_per_completed_action": round(cost_per_completed_action, 2),
                "open_actions": int((a.status.isin(["Open", "In Progress", "Overdue", "Escalated"])).sum()),
                "overdue_actions": int((a.status.isin(["Overdue", "Escalated"])).sum()),
                "decision_count": int(len(d)),
                "unresolved_question_count": int((q.resolved_flag == 0).sum()),
            }
        )
    return pd.DataFrame(records)
