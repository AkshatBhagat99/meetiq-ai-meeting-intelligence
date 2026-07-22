# Data Dictionary

## Core entities

| Table | Grain | Purpose |
|---|---|---|
| `participants` | One row per employee persona | Department, role and estimated hourly cost |
| `projects` | One row per project | Project ownership, priority and budget context |
| `meetings` | One row per meeting | Date, type, duration, participants, project and cost |
| `transcript` | One row per spoken line | Speaker, text, label and topic |
| `actions` | One row per commitment | Owner, due date, priority, status and risk features |
| `decisions` | One row per decision | Decision maker, status and decision-to-action flag |
| `risks` | One row per identified risk | Probability, impact, severity, owner and age |
| `questions` | One row per question | Resolution status, answer and resolution time |
| `topics` | One row per meeting-topic occurrence | Repetition and resolution status |
| `meeting_metrics` | One row per meeting | Effectiveness, clarity, completion, cost and output KPIs |

## Important calculated fields

| Field | Logic |
|---|---|
| `estimated_cost` | Meeting hours × sum of participant hourly costs |
| `is_overdue` | 1 when action status is Overdue or Escalated |
| `risk_score` | Probability × impact |
| `action_clarity_rate` | Actions with both owner and deadline ÷ total actions |
| `decision_rate` | Decisions ÷ agenda topics, capped at 100% |
| `participation_balance` | Normalized entropy of speaker contribution shares |
| `effectiveness_score` | Weighted score of decision rate, action clarity, completion, participation balance and agenda coverage |
| `cost_per_decision` | Estimated meeting cost ÷ decisions |
| `question_resolution_rate` | Resolved questions ÷ all questions |
