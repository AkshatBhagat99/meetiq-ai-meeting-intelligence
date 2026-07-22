from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from meetiq.analytics import executive_summary, load_processed_data
from meetiq.extraction import analyze_lines
from meetiq.preprocessing import parse_speaker_lines

st.set_page_config(page_title="MeetIQ", page_icon="🧠", layout="wide")


@st.cache_data
def get_data() -> dict[str, pd.DataFrame]:
    data = load_processed_data()
    for name in ["meetings", "actions", "decisions", "risks", "topics"]:
        for col in data[name].columns:
            if col.endswith("_date") or col in {"meeting_date", "due_date", "created_date", "completed_date"}:
                data[name][col] = pd.to_datetime(data[name][col], errors="coerce")
    return data


def apply_filters(data: dict[str, pd.DataFrame], departments: list[str], projects: list[str], meeting_types: list[str]) -> dict[str, pd.DataFrame]:
    meetings = data["meetings"].copy()
    if departments:
        meetings = meetings[meetings.department.isin(departments)]
    if projects:
        meetings = meetings[meetings.project_name.isin(projects)]
    if meeting_types:
        meetings = meetings[meetings.meeting_type.isin(meeting_types)]
    ids = set(meetings.meeting_id)
    filtered = {"meetings": meetings}
    for name, frame in data.items():
        if name == "meetings":
            continue
        filtered[name] = frame[frame.meeting_id.isin(ids)].copy() if "meeting_id" in frame.columns else frame.copy()
    return filtered


def kpi(label: str, value: str, help_text: str | None = None) -> None:
    st.metric(label, value, help=help_text)


def executive_page(data: dict[str, pd.DataFrame]) -> None:
    summary = executive_summary(data)
    st.subheader("Executive Overview")
    cols = st.columns(5)
    with cols[0]: kpi("Meetings", f"{summary['meetings']:,}")
    with cols[1]: kpi("Meeting hours", f"{summary['meeting_hours']:,.1f}")
    with cols[2]: kpi("Estimated cost", f"${summary['estimated_cost']:,.0f}")
    with cols[3]: kpi("Effectiveness", f"{summary['effectiveness_score']:.1f}/100")
    with cols[4]: kpi("Overdue actions", f"{summary['overdue_actions']:,}")

    meetings = data["meetings"].merge(data["meeting_metrics"], on="meeting_id", how="left")
    meetings["month"] = pd.to_datetime(meetings.meeting_date).dt.to_period("M").astype(str)
    monthly = meetings.groupby("month", as_index=False).agg(
        meetings=("meeting_id", "nunique"),
        estimated_cost=("estimated_cost", "sum"),
        effectiveness_score=("effectiveness_score", "mean"),
        overdue_actions=("overdue_actions", "sum"),
    )
    left, right = st.columns(2)
    with left:
        fig = px.line(monthly, x="month", y="effectiveness_score", markers=True, title="Meeting Effectiveness Trend")
        fig.update_yaxes(range=[0, 100], title="Score")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        dept = meetings.groupby("department", as_index=False).agg(
            estimated_cost=("estimated_cost", "sum"),
            effectiveness_score=("effectiveness_score", "mean"),
        ).sort_values("estimated_cost", ascending=False)
        fig = px.bar(dept, x="department", y="estimated_cost", hover_data=["effectiveness_score"], title="Meeting Cost by Department")
        st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)
    with left:
        action_status = data["actions"].groupby("status", as_index=False).size().sort_values("size", ascending=False)
        fig = px.pie(action_status, values="size", names="status", hole=0.45, title="Action Status Mix")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        risks = data["risks"]
        heat = risks.pivot_table(index="impact", columns="probability", values="risk_id", aggfunc="count", fill_value=0)
        fig = px.imshow(heat, text_auto=True, labels={"x": "Probability", "y": "Impact", "color": "Risk count"}, title="Risk Heatmap")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Meetings needing attention")
    attention = meetings.sort_values(["overdue_actions", "effectiveness_score"], ascending=[False, True])[
        ["meeting_title", "meeting_date", "department", "estimated_cost", "effectiveness_score", "overdue_actions", "unresolved_question_count"]
    ].head(12)
    st.dataframe(attention, use_container_width=True, hide_index=True)


def actions_page(data: dict[str, pd.DataFrame]) -> None:
    st.subheader("Action Accountability")
    actions = data["actions"].copy()
    total = len(actions)
    completed = int((actions.status == "Completed").sum())
    overdue = int(actions.is_overdue.sum())
    clarity = ((actions.owner_name.notna()) & (actions.due_date.notna())).mean() if total else 0
    cols = st.columns(5)
    with cols[0]: kpi("Total actions", f"{total:,}")
    with cols[1]: kpi("Completion rate", f"{completed / total:.1%}" if total else "0%")
    with cols[2]: kpi("Overdue", f"{overdue:,}")
    with cols[3]: kpi("Action clarity", f"{clarity:.1%}")
    with cols[4]: kpi("Avg. days overdue", f"{actions.loc[actions.is_overdue == 1, 'days_overdue'].mean():.1f}" if overdue else "0")

    owner_summary = actions.groupby(["owner_name", "owner_department"], as_index=False).agg(
        total_actions=("action_id", "count"),
        overdue_actions=("is_overdue", "sum"),
        avg_workload=("owner_open_workload", "mean"),
    )
    owner_summary["overdue_rate"] = owner_summary.overdue_actions / owner_summary.total_actions

    left, right = st.columns(2)
    with left:
        top = owner_summary.nlargest(12, "overdue_actions")
        fig = px.bar(top, x="owner_name", y="overdue_actions", color="owner_department", title="Highest Overdue Workload")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        dept = actions.groupby("owner_department", as_index=False).agg(total=("action_id", "count"), overdue=("is_overdue", "sum"))
        dept["overdue_rate"] = dept.overdue / dept.total
        fig = px.bar(dept.sort_values("overdue_rate", ascending=False), x="owner_department", y="overdue_rate", title="Overdue Rate by Department")
        fig.update_yaxes(tickformat=".0%")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Action risk drivers")
    driver = actions.groupby(["priority", "dependency_count"], as_index=False).agg(
        overdue_rate=("is_overdue", "mean"), actions=("action_id", "count")
    )
    fig = px.scatter(driver, x="dependency_count", y="overdue_rate", size="actions", color="priority", title="Overdue Risk by Priority and Dependencies")
    fig.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Overdue action register")
    table = actions[actions.is_overdue == 1].sort_values(["priority", "days_overdue"], ascending=[True, False])[
        ["action_id", "action_description", "owner_name", "owner_department", "priority", "due_date", "days_overdue", "dependency_count", "status"]
    ]
    st.dataframe(table, use_container_width=True, hide_index=True)


def intelligence_page(data: dict[str, pd.DataFrame]) -> None:
    st.subheader("Decision, Risk and Topic Intelligence")
    decisions = data["decisions"]
    risks = data["risks"]
    questions = data["questions"]
    cols = st.columns(4)
    with cols[0]: kpi("Decisions", f"{len(decisions):,}")
    with cols[1]: kpi("Decision-to-action", f"{decisions.produced_action_flag.mean():.1%}" if len(decisions) else "0%")
    with cols[2]: kpi("Open high risks", f"{((risks.status != 'Closed') & risks.severity.isin(['Critical', 'High'])).sum():,}")
    with cols[3]: kpi("Unresolved questions", f"{(questions.resolved_flag == 0).sum():,}")

    left, right = st.columns(2)
    with left:
        status = decisions.groupby("status", as_index=False).size()
        fig = px.bar(status, x="status", y="size", title="Decision Status")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        severity = risks.groupby(["severity", "status"], as_index=False).size()
        fig = px.bar(severity, x="severity", y="size", color="status", barmode="stack", title="Risk Portfolio")
        st.plotly_chart(fig, use_container_width=True)

    topics = data["topics"].groupby("topic_name", as_index=False).agg(
        meetings_discussed=("meeting_id", "nunique"),
        open_mentions=("resolution_status", lambda s: int((s != "Resolved").sum())),
    )
    topics["loop_rate"] = topics.open_mentions / topics.meetings_discussed
    st.markdown("#### Recurring conversation loops")
    fig = px.scatter(topics, x="meetings_discussed", y="open_mentions", size="meetings_discussed", hover_name="topic_name", title="Topics Repeated Without Closure")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(topics.sort_values(["open_mentions", "meetings_discussed"], ascending=False).head(15), use_container_width=True, hide_index=True)


def quality_page(data: dict[str, pd.DataFrame]) -> None:
    st.subheader("Meeting Quality and Cost")
    meetings = data["meetings"].merge(data["meeting_metrics"], on="meeting_id", how="left")
    left, right = st.columns(2)
    with left:
        fig = px.scatter(
            meetings,
            x="duration_minutes",
            y="effectiveness_score",
            size="estimated_cost",
            color="meeting_type",
            hover_name="meeting_title",
            title="Duration vs. Effectiveness",
        )
        st.plotly_chart(fig, use_container_width=True)
    with right:
        type_summary = meetings.groupby("meeting_type", as_index=False).agg(
            avg_effectiveness=("effectiveness_score", "mean"),
            avg_cost=("estimated_cost", "mean"),
            meetings=("meeting_id", "count"),
        )
        fig = px.bar(type_summary.sort_values("avg_effectiveness"), x="meeting_type", y="avg_effectiveness", hover_data=["avg_cost", "meetings"], title="Effectiveness by Meeting Type")
        fig.update_yaxes(range=[0, 100])
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Low-value meeting candidates")
    low_value = meetings[(meetings.effectiveness_score < meetings.effectiveness_score.quantile(0.25)) & (meetings.estimated_cost > meetings.estimated_cost.median())]
    low_value = low_value.sort_values(["estimated_cost", "effectiveness_score"], ascending=[False, True])[
        ["meeting_title", "meeting_date", "meeting_type", "participant_count", "duration_minutes", "estimated_cost", "effectiveness_score", "decision_count", "open_actions"]
    ]
    st.dataframe(low_value, use_container_width=True, hide_index=True)


def analyzer_page() -> None:
    st.subheader("Transcript Analyzer")
    st.caption("Paste a transcript formatted as 'Speaker: statement'. The local rules engine identifies actions, decisions, risks and questions without sending data to an external API.")
    sample = """Sarah: The revenue dashboard is still showing an incorrect total.
Michael: I will review the SQL calculation by Friday.
David: There is a risk that the mismatch may delay the release.
Sarah: What is the approved revenue definition?
Michael: We agreed to use Finance's standardized definition."""
    uploaded = st.file_uploader("Upload a TXT transcript", type=["txt"])
    raw = uploaded.read().decode("utf-8") if uploaded else st.text_area("Transcript", value=sample, height=240)
    meeting_date = st.date_input("Meeting date", value=date(2026, 7, 22))
    if st.button("Analyze transcript", type="primary"):
        lines = parse_speaker_lines(raw)
        results = pd.DataFrame(analyze_lines(lines, meeting_date))
        if results.empty:
            st.warning("No structured items were detected.")
        else:
            counts = results.item_type.value_counts()
            cols = st.columns(4)
            for idx, category in enumerate(["action", "decision", "risk", "question"]):
                with cols[idx]: kpi(category.title(), str(int(counts.get(category, 0))))
            st.dataframe(results, use_container_width=True, hide_index=True)
            st.download_button("Download JSON-compatible CSV", results.to_csv(index=False), "meeting_intelligence.csv", "text/csv")


def explorer_page(data: dict[str, pd.DataFrame]) -> None:
    st.subheader("Data Explorer")
    selected = st.selectbox("Table", sorted(data.keys()))
    st.caption(f"{len(data[selected]):,} rows × {len(data[selected].columns)} columns")
    st.dataframe(data[selected], use_container_width=True, hide_index=True)


st.title("MeetIQ")
st.caption("AI-Powered Meeting Intelligence and Accountability Analytics")
all_data = get_data()
with st.sidebar:
    st.header("Filters")
    departments = st.multiselect("Department", sorted(all_data["meetings"].department.dropna().unique()))
    projects = st.multiselect("Project", sorted(all_data["meetings"].project_name.dropna().unique()))
    meeting_types = st.multiselect("Meeting type", sorted(all_data["meetings"].meeting_type.dropna().unique()))
    st.divider()
    st.caption("All data is synthetic and generated for portfolio demonstration.")
filtered_data = apply_filters(all_data, departments, projects, meeting_types)

pages = st.tabs(["Executive", "Actions", "Intelligence", "Quality & Cost", "Transcript Analyzer", "Data Explorer"])
with pages[0]: executive_page(filtered_data)
with pages[1]: actions_page(filtered_data)
with pages[2]: intelligence_page(filtered_data)
with pages[3]: quality_page(filtered_data)
with pages[4]: analyzer_page()
with pages[5]: explorer_page(filtered_data)
