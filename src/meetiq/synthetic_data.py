from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from .config import PROCESSED_DIR, RANDOM_SEED, RAW_DIR
from .date_utils import humanize_deadline
from .scoring import calculate_meeting_metrics

DEPARTMENTS = ["Engineering", "Product", "Finance", "Operations", "Compliance", "Sales", "Marketing", "Customer Support"]
ROLES = {
    "Engineering": ["Engineering Manager", "Software Engineer", "Data Engineer", "QA Engineer"],
    "Product": ["Product Manager", "Product Analyst", "UX Researcher"],
    "Finance": ["Finance Manager", "Financial Analyst", "Controller"],
    "Operations": ["Operations Manager", "Business Analyst", "Program Manager"],
    "Compliance": ["Compliance Manager", "Risk Analyst", "Controls Analyst"],
    "Sales": ["Sales Manager", "Account Executive", "Sales Operations Analyst"],
    "Marketing": ["Marketing Manager", "Growth Analyst", "Content Strategist"],
    "Customer Support": ["Support Manager", "Customer Success Manager", "Support Analyst"],
}
FIRST_NAMES = [
    "Ava", "Noah", "Mia", "Liam", "Sophia", "Ethan", "Isabella", "Lucas", "Amelia", "Mason",
    "Harper", "Elijah", "Evelyn", "James", "Luna", "Benjamin", "Camila", "Henry", "Gianna", "Alexander",
    "Aria", "Daniel", "Scarlett", "Michael", "Chloe", "Sebastian", "Layla", "Jack", "Riley", "Owen",
    "Nora", "Samuel", "Zoey", "Leo", "Lily", "David", "Hannah", "Julian", "Grace", "Gabriel",
    "Sofia", "Carter", "Avery", "Wyatt", "Ella", "John", "Mila", "Luke", "Aubrey", "Dylan",
]
LAST_NAMES = [
    "Patel", "Johnson", "Kim", "Garcia", "Chen", "Williams", "Brown", "Davis", "Martinez", "Wilson",
    "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson", "White",
]
MEETING_TYPES = ["Sprint Planning", "Risk Review", "Product Review", "Executive Review", "Customer Escalation", "Release Readiness", "Financial Review", "Project Status"]
TOPICS = [
    "revenue calculation", "customer dashboard", "data quality", "release readiness", "finance approval",
    "API performance", "vendor onboarding", "regulatory controls", "customer churn", "pricing experiment",
    "forecast accuracy", "incident resolution", "access management", "marketing attribution", "sales pipeline",
    "support backlog", "cloud migration", "model validation", "invoice reconciliation", "product adoption",
]
ACTIONS = [
    "review the SQL calculation", "validate the source data", "send the updated report", "contact Finance for approval",
    "complete the root-cause analysis", "update the Jira story", "prepare the release checklist", "reconcile the invoice file",
    "test the API response", "document the business rules", "schedule the customer follow-up", "refresh the dashboard dataset",
    "confirm the control threshold", "share the experiment results", "create the rollback plan", "resolve the data mapping issue",
    "review the metric definition", "publish the testing evidence", "update the forecast model", "close the open support tickets",
]
DECISIONS = [
    "use the standardized revenue definition", "delay the release until testing is complete", "proceed with the phased rollout",
    "assign Finance as the approval owner", "replace the legacy data source", "prioritize the customer-impacting defects",
    "run the experiment for two additional weeks", "use weekly rather than monthly reporting", "escalate critical controls within 24 hours",
    "adopt the proposed API contract", "remove duplicate approval steps", "keep the existing pricing model for this quarter",
]
RISKS = [
    "the data mismatch may delay the release", "the vendor feed could arrive late", "missing approvals may block deployment",
    "the current query may understate revenue", "limited test coverage could cause production defects", "the support backlog may breach the SLA",
    "the migration dependency may affect the launch date", "the control gap could create an audit issue", "the forecast error may impact planning",
    "the customer escalation could increase churn", "the API latency may reduce conversion", "the experiment sample may be too small",
]
QUESTIONS = [
    "What is the approved revenue definition?", "Who owns the final validation?", "When will testing be completed?",
    "Has Compliance approved the control?", "Which data source should be treated as authoritative?", "How many customers are affected?",
    "Can the release proceed without Finance approval?", "Why did the metric change this week?", "What is blocking the vendor feed?",
    "Should we extend the experiment?", "Is the customer impact already quantified?", "How will we measure success?",
]
GENERAL = [
    "The latest dashboard refresh completed successfully.", "The team reviewed the current status and supporting evidence.",
    "This topic was also discussed in the previous weekly review.", "The current trend is broadly consistent with last month.",
    "Two teams are contributing data to this workflow.", "The customer feedback has been added to the project notes.",
    "The initial analysis is available in the shared folder.", "The process currently includes a manual verification step.",
    "The metric improved after the most recent data correction.", "The team is working through the remaining test cases.",
    "There are no additional comments on this section.", "The next agenda item covers delivery dependencies.",
]


@dataclass
class SyntheticBundle:
    participants: pd.DataFrame
    projects: pd.DataFrame
    meetings: pd.DataFrame
    transcript: pd.DataFrame
    actions: pd.DataFrame
    decisions: pd.DataFrame
    risks: pd.DataFrame
    questions: pd.DataFrame
    topics: pd.DataFrame
    meeting_metrics: pd.DataFrame


def _id(prefix: str, number: int, width: int = 4) -> str:
    return f"{prefix}{number:0{width}d}"


def _generate_participants(rng: random.Random, n: int = 50) -> pd.DataFrame:
    rows = []
    used = set()
    for i in range(1, n + 1):
        while True:
            name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
            if name not in used:
                used.add(name)
                break
        department = DEPARTMENTS[(i - 1) % len(DEPARTMENTS)]
        role = rng.choice(ROLES[department])
        hourly_cost = rng.randint(45, 120)
        rows.append({
            "participant_id": _id("P", i, 3),
            "participant_name": name,
            "first_name": name.split()[0],
            "department": department,
            "role": role,
            "hourly_cost": hourly_cost,
        })
    return pd.DataFrame(rows)


def _generate_projects(rng: random.Random, n: int = 20) -> pd.DataFrame:
    adjectives = ["Atlas", "Nova", "Pulse", "Orbit", "Beacon", "Nimbus", "Summit", "Vertex", "Helix", "Catalyst"]
    nouns = ["Revenue", "Customer", "Risk", "Growth", "Data", "Cloud", "Payments", "Controls", "Forecast", "Support"]
    rows = []
    for i in range(1, n + 1):
        rows.append({
            "project_id": _id("PRJ", i, 3),
            "project_name": f"{adjectives[(i-1)%len(adjectives)]} {nouns[(i*3)%len(nouns)]}",
            "owning_department": DEPARTMENTS[(i * 5) % len(DEPARTMENTS)],
            "strategic_priority": rng.choice(["Critical", "High", "Medium"]),
            "budget_usd": rng.randrange(150_000, 2_000_000, 25_000),
        })
    return pd.DataFrame(rows)


def generate_synthetic_data(
    meeting_count: int = 150,
    seed: int = RANDOM_SEED,
    output_dir: Path = PROCESSED_DIR,
    raw_dir: Path = RAW_DIR,
) -> SyntheticBundle:
    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)
    output_dir.mkdir(parents=True, exist_ok=True)
    raw_dir.mkdir(parents=True, exist_ok=True)

    participants = _generate_participants(rng)
    projects = _generate_projects(rng)

    meeting_rows, transcript_rows, action_rows = [], [], []
    decision_rows, risk_rows, question_rows, topic_rows = [], [], [], []
    transcript_counter = action_counter = decision_counter = risk_counter = question_counter = topic_counter = 0

    start_date = date(2026, 1, 5)
    for m in range(1, meeting_count + 1):
        meeting_id = _id("M", m, 4)
        project = projects.iloc[(m * 7) % len(projects)]
        meeting_date = start_date + timedelta(days=int((m - 1) * 1.25))
        meeting_type = MEETING_TYPES[(m * 3) % len(MEETING_TYPES)]
        participant_count = rng.randint(4, 10)
        primary_department = project.owning_department
        dept_participants = participants[participants.department == primary_department]
        selected_ids = list(dept_participants.sample(min(2, len(dept_participants)), random_state=seed + m).participant_id)
        remaining = participants[~participants.participant_id.isin(selected_ids)]
        selected_ids += list(remaining.sample(participant_count - len(selected_ids), random_state=seed + 500 + m).participant_id)
        meeting_people = participants[participants.participant_id.isin(selected_ids)].copy()
        duration = rng.choice([30, 45, 60, 75, 90])
        avg_cost = round(meeting_people.hourly_cost.mean(), 2)
        estimated_cost = round(duration / 60 * meeting_people.hourly_cost.sum(), 2)
        agenda_topics = rng.sample(TOPICS, rng.randint(2, 5))
        agenda_coverage = round(float(np.clip(np_rng.normal(0.78, 0.14), 0.35, 1.0)), 2)
        start_dt = datetime.combine(meeting_date, time(hour=rng.choice([9, 10, 11, 13, 14, 15, 16]), minute=rng.choice([0, 15, 30])))

        meeting_rows.append({
            "meeting_id": meeting_id,
            "meeting_title": f"{project.project_name} - {meeting_type}",
            "meeting_date": meeting_date.isoformat(),
            "start_datetime": start_dt.isoformat(),
            "duration_minutes": duration,
            "meeting_type": meeting_type,
            "department": primary_department,
            "project_id": project.project_id,
            "project_name": project.project_name,
            "participant_count": participant_count,
            "avg_hourly_cost": avg_cost,
            "estimated_cost": estimated_cost,
            "agenda_topic_count": len(agenda_topics),
            "agenda_topics": " | ".join(agenda_topics),
            "agenda_coverage": agenda_coverage,
        })

        # Ensure repeated topics across meetings, then add variation.
        current_topics = list(dict.fromkeys([TOPICS[(m * 2) % len(TOPICS)], *agenda_topics]))
        for topic in current_topics:
            topic_counter += 1
            topic_rows.append({
                "topic_occurrence_id": _id("T", topic_counter, 5),
                "meeting_id": meeting_id,
                "meeting_date": meeting_date.isoformat(),
                "topic_name": topic,
                "topic_cluster": TOPICS.index(topic) % 6 + 1,
                "resolution_status": rng.choices(["Open", "In Progress", "Resolved"], weights=[0.28, 0.34, 0.38])[0],
            })

        target_lines = rng.randint(82, 118)
        minute_cursor = 0
        raw_lines = []
        unresolved_question_ids = set()
        for line_no in range(1, target_lines + 1):
            speaker = meeting_people.iloc[rng.randrange(len(meeting_people))]
            topic = rng.choice(current_topics)
            category = rng.choices(
                ["general", "action", "decision", "risk", "question"],
                weights=[0.68, 0.12, 0.07, 0.06, 0.07],
                k=1,
            )[0]
            text = ""
            gold_owner = None
            gold_due = None
            resolved_flag = None
            answer_text = None

            if category == "action":
                action_description = rng.choice(ACTIONS)
                due_date = meeting_date + timedelta(days=rng.randint(1, 28))
                deadline_phrase = humanize_deadline(due_date, meeting_date)
                form = rng.choice(["self", "named", "team"])
                if form == "self":
                    text = f"I will {action_description} by {deadline_phrase}."
                    owner = speaker
                elif form == "named":
                    owner = meeting_people.iloc[rng.randrange(len(meeting_people))]
                    text = f"{owner.first_name} will {action_description} by {deadline_phrase}."
                else:
                    owner = speaker
                    text = f"Let me {action_description} before {deadline_phrase}."
                gold_owner = owner.participant_name
                gold_due = due_date.isoformat()

                created = meeting_date
                priority = rng.choices(["Critical", "High", "Medium", "Low"], weights=[0.08, 0.32, 0.45, 0.15])[0]
                dependency_count = int(np_rng.poisson(1.2))
                reassignment_count = rng.choices([0, 1, 2, 3], weights=[0.72, 0.20, 0.06, 0.02])[0]
                owner_open_workload = rng.randint(2, 18)
                confidence_score = round(rng.uniform(0.82, 0.99), 3)
                due_window_days = (due_date - created).days

                priority_effect = {"Critical": 0.95, "High": 0.50, "Medium": 0.10, "Low": -0.25}[priority]
                linear_risk = (
                    -2.65
                    + 1.20 * priority_effect
                    + 0.62 * dependency_count
                    + 1.05 * reassignment_count
                    + 0.105 * max(0, owner_open_workload - 7)
                    + 0.075 * max(0, 10 - due_window_days)
                    + 2.00 * max(0.0, 0.92 - confidence_score)
                    + float(np_rng.normal(0, 0.35))
                )
                overdue_probability = 1 / (1 + np.exp(-linear_risk))
                is_overdue = int(rng.random() < overdue_probability and due_date < date(2026, 7, 1))

                if is_overdue:
                    completion_date = None
                    days_past = (date(2026, 7, 1) - due_date).days
                    status = "Escalated" if days_past > 21 and rng.random() < 0.30 else "Overdue"
                else:
                    completed = rng.random() < 0.78
                    if completed:
                        completion_date = due_date + timedelta(days=rng.randint(-6, 0))
                        status = "Completed"
                    else:
                        completion_date = None
                        status = rng.choice(["Open", "In Progress"])

                action_counter += 1
                transcript_counter += 1
                transcript_id = _id("TR", transcript_counter, 6)
                if completion_date:
                    days_overdue = max(0, (completion_date - due_date).days)
                elif status in ["Overdue", "Escalated"]:
                    days_overdue = max(0, (date(2026, 7, 1) - due_date).days)
                else:
                    days_overdue = 0
                action_rows.append({
                    "action_id": _id("A", action_counter, 5),
                    "meeting_id": meeting_id,
                    "source_transcript_id": transcript_id,
                    "owner_id": owner.participant_id,
                    "owner_name": owner.participant_name,
                    "owner_department": owner.department,
                    "action_description": action_description,
                    "topic_name": topic,
                    "created_date": created.isoformat(),
                    "due_date": due_date.isoformat(),
                    "priority": priority,
                    "status": status,
                    "completed_date": completion_date.isoformat() if completion_date else None,
                    "days_overdue": days_overdue,
                    "confidence_score": confidence_score,
                    "dependency_count": dependency_count,
                    "reassignment_count": reassignment_count,
                    "owner_open_workload": owner_open_workload,
                    "due_window_days": due_window_days,
                    "overdue_probability": round(float(overdue_probability), 4),
                    "is_overdue": is_overdue,
                })
            elif category == "decision":
                decision = rng.choice(DECISIONS)
                text = rng.choice([
                    f"We agreed to {decision}.",
                    f"The decision is to {decision}.",
                    f"The team confirmed we will {decision}.",
                ])
                decision_counter += 1
                transcript_counter += 1
                transcript_id = _id("TR", transcript_counter, 6)
                decision_rows.append({
                    "decision_id": _id("D", decision_counter, 5),
                    "meeting_id": meeting_id,
                    "source_transcript_id": transcript_id,
                    "decision_text": decision,
                    "decision_maker_id": speaker.participant_id,
                    "decision_maker_name": speaker.participant_name,
                    "decision_date": meeting_date.isoformat(),
                    "project_id": project.project_id,
                    "status": rng.choices(["Active", "Reversed", "Pending Approval"], weights=[0.82, 0.06, 0.12])[0],
                    "produced_action_flag": rng.choices([1, 0], weights=[0.79, 0.21])[0],
                    "decision_turnaround_days": rng.randint(0, 18),
                })
            elif category == "risk":
                risk = rng.choice(RISKS)
                text = rng.choice([
                    f"There is a risk that {risk}.",
                    f"We are blocked by a dependency because {risk}.",
                    f"The current issue may delay delivery because {risk}.",
                ])
                probability = rng.randint(1, 5)
                impact = rng.randint(2, 5)
                risk_counter += 1
                transcript_counter += 1
                transcript_id = _id("TR", transcript_counter, 6)
                risk_rows.append({
                    "risk_id": _id("R", risk_counter, 5),
                    "meeting_id": meeting_id,
                    "source_transcript_id": transcript_id,
                    "risk_description": risk,
                    "probability": probability,
                    "impact": impact,
                    "risk_score": probability * impact,
                    "severity": "Critical" if probability * impact >= 20 else "High" if probability * impact >= 12 else "Medium" if probability * impact >= 6 else "Low",
                    "owner_id": speaker.participant_id,
                    "owner_name": speaker.participant_name,
                    "status": rng.choices(["Open", "Mitigating", "Closed"], weights=[0.42, 0.36, 0.22])[0],
                    "identified_date": meeting_date.isoformat(),
                    "blocker_age_days": rng.randint(0, 65),
                })
            elif category == "question":
                question = rng.choice(QUESTIONS)
                text = question
                resolved_flag = rng.choices([1, 0], weights=[0.63, 0.37])[0]
                answer_text = rng.choice([
                    "The owner confirmed the answer in the project documentation.",
                    "Finance will provide the final definition after validation.",
                    "The team agreed that the existing source remains authoritative.",
                    "The issue affects a limited pilot group and not all customers.",
                ]) if resolved_flag else None
                question_counter += 1
                transcript_counter += 1
                transcript_id = _id("TR", transcript_counter, 6)
                question_rows.append({
                    "question_id": _id("Q", question_counter, 5),
                    "meeting_id": meeting_id,
                    "source_transcript_id": transcript_id,
                    "question_text": question,
                    "asked_by_id": speaker.participant_id,
                    "asked_by_name": speaker.participant_name,
                    "resolved_flag": resolved_flag,
                    "answer_text": answer_text,
                    "resolution_days": rng.randint(0, 12) if resolved_flag else None,
                    "topic_name": topic,
                })
            else:
                text = rng.choice(GENERAL)
                # Add some ambiguous language to make classification less trivial.
                if rng.random() < 0.12:
                    text = f"The team discussed whether to {rng.choice(ACTIONS)}."
                transcript_counter += 1
                transcript_id = _id("TR", transcript_counter, 6)

            minute_cursor += rng.randint(8, 55)
            transcript_rows.append({
                "transcript_id": transcript_id,
                "meeting_id": meeting_id,
                "line_number": line_no,
                "timestamp_seconds": minute_cursor,
                "speaker_id": speaker.participant_id,
                "speaker_name": speaker.participant_name,
                "speaker_department": speaker.department,
                "text": text,
                "sentence_type": category,
                "gold_owner_name": gold_owner,
                "gold_due_date": gold_due,
                "topic_name": topic,
            })
            raw_lines.append(f"{speaker.participant_name}: {text}")
            if category == "question" and resolved_flag:
                # Add a natural answer in the raw transcript and labeled data.
                answer_speaker = meeting_people.iloc[rng.randrange(len(meeting_people))]
                transcript_counter += 1
                minute_cursor += rng.randint(5, 35)
                transcript_rows.append({
                    "transcript_id": _id("TR", transcript_counter, 6),
                    "meeting_id": meeting_id,
                    "line_number": line_no + 0.1,
                    "timestamp_seconds": minute_cursor,
                    "speaker_id": answer_speaker.participant_id,
                    "speaker_name": answer_speaker.participant_name,
                    "speaker_department": answer_speaker.department,
                    "text": answer_text,
                    "sentence_type": "general",
                    "gold_owner_name": None,
                    "gold_due_date": None,
                    "topic_name": topic,
                })
                raw_lines.append(f"{answer_speaker.participant_name}: {answer_text}")

        if m <= 12:
            (raw_dir / f"{meeting_id}_{meeting_type.lower().replace(' ', '_')}.txt").write_text("\n".join(raw_lines), encoding="utf-8")

    meetings = pd.DataFrame(meeting_rows)
    transcript = pd.DataFrame(transcript_rows)
    actions = pd.DataFrame(action_rows)
    decisions = pd.DataFrame(decision_rows)
    risks = pd.DataFrame(risk_rows)
    questions = pd.DataFrame(question_rows)
    topics = pd.DataFrame(topic_rows)
    meeting_metrics = calculate_meeting_metrics(meetings, actions, decisions, questions, transcript)

    bundle = SyntheticBundle(participants, projects, meetings, transcript, actions, decisions, risks, questions, topics, meeting_metrics)
    for name, frame in bundle.__dict__.items():
        frame.to_csv(output_dir / f"{name}.csv", index=False)
    return bundle
