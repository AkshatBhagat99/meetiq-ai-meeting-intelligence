# Power BI Build Guide

The repository includes a complete Streamlit dashboard. This guide lets you create an additional Power BI version for your portfolio.

## Import

Import these files from `data/processed/`:

- `meetings.csv`
- `meeting_metrics.csv`
- `actions.csv`
- `decisions.csv`
- `risks.csv`
- `questions.csv`
- `topics.csv`
- `participants.csv`
- `projects.csv`

## Relationships

Use single-direction, one-to-many relationships:

- Projects `project_id` → Meetings `project_id`
- Meetings `meeting_id` → Meeting Metrics `meeting_id`
- Meetings `meeting_id` → Actions `meeting_id`
- Meetings `meeting_id` → Decisions `meeting_id`
- Meetings `meeting_id` → Risks `meeting_id`
- Meetings `meeting_id` → Questions `meeting_id`
- Meetings `meeting_id` → Topics `meeting_id`
- Participants `participant_id` → Actions `owner_id`

## Recommended DAX measures

```DAX
Total Meetings = DISTINCTCOUNT(Meetings[meeting_id])

Meeting Hours = DIVIDE(SUM(Meetings[duration_minutes]), 60)

Estimated Meeting Cost = SUM(Meetings[estimated_cost])

Average Effectiveness = AVERAGE(Meeting_Metrics[effectiveness_score])

Total Actions = COUNTROWS(Actions)

Overdue Actions = CALCULATE(COUNTROWS(Actions), Actions[is_overdue] = 1)

Overdue Rate = DIVIDE([Overdue Actions], [Total Actions])

Completed Actions = CALCULATE(COUNTROWS(Actions), Actions[status] = "Completed")

Completion Rate = DIVIDE([Completed Actions], [Total Actions])

Total Decisions = COUNTROWS(Decisions)

Decision To Action Rate = AVERAGE(Decisions[produced_action_flag])

Unresolved Questions = CALCULATE(COUNTROWS(Questions), Questions[resolved_flag] = 0)

Open High Risks =
CALCULATE(
    COUNTROWS(Risks),
    Risks[status] <> "Closed",
    Risks[severity] IN {"Critical", "High"}
)

Cost Per Decision = DIVIDE([Estimated Meeting Cost], [Total Decisions])
```

## Page design

### 1. Executive Overview
KPI cards, monthly effectiveness line, cost by department, action-status donut, risk heatmap and attention table.

### 2. Action Accountability
Completion and overdue KPIs, owner workload, overdue rate by department, dependency-risk scatter and overdue register.

### 3. Decision and Risk Intelligence
Decision status, decision-to-action rate, risk severity, unresolved questions and recurring-topic loops.

### 4. Meeting Quality
Duration vs effectiveness, effectiveness by meeting type, cost per decision and low-value meeting candidates.

## Portfolio note

Do not claim a `.pbix` file was production-deployed. Describe the dashboard as a portfolio analytical prototype built on synthetic data.
