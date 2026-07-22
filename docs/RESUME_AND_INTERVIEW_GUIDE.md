# Resume and Interview Guide

## Resume project title

**MeetIQ — AI-Powered Meeting Intelligence & Accountability Analytics**

## Recommended resume bullets

Use three bullets:

- Built an end-to-end meeting intelligence platform using Python, NLP, SQL and Streamlit to transform 15,000+ synthetic transcript lines into structured actions, decisions, risks, deadlines and unresolved questions.
- Designed a normalized analytical model and reusable SQL analysis library across 150 meetings, enabling measurement of action completion, recurring blockers, meeting cost, decision-to-action conversion and an explainable effectiveness score.
- Developed a machine-learning model to flag overdue-action risk using priority, workload, dependencies, reassignment history and deadline windows, achieving approximately 0.76 ROC-AUC on a held-out synthetic test set.

## One-line portfolio description

MeetIQ converts meeting conversations into measurable operational intelligence and highlights commitments, decisions, risks, unresolved topics and low-value meeting patterns.

## Interview walkthrough

### Situation
Teams hold many meetings, but commitments and decisions are difficult to track across transcripts and follow-up sessions.

### Task
Design an analytical product that converts unstructured conversations into structured records and produces decision-ready operational metrics.

### Action
1. Created a synthetic enterprise dataset spanning departments, projects and meeting types.
2. Built a preprocessing and extraction pipeline for actions, owners, deadlines, decisions, risks and questions.
3. Modeled the data in CSV and SQLite with reusable SQL controls and analytical queries.
4. Defined explainable KPIs for action clarity, completion, decision output, participation balance, meeting cost and recurring topics.
5. Trained a sentence classifier and an overdue-action risk model.
6. Built a multi-page Streamlit dashboard and documented a Power BI implementation.

### Result
Delivered a reproducible project that analyzes 150 meetings and more than 15,000 transcript lines, with a working dashboard, SQL database, tests, notebooks and deployment configuration.

## Interview-safe disclosure

All data is synthetic. Model metrics demonstrate the pipeline on generated patterns and should not be presented as proof of production accuracy on real workplace transcripts.

## Likely questions

**Why not just use an LLM summary?**  
A summary is difficult to aggregate. MeetIQ stores actions, decisions, risks and questions in normalized tables so teams can trend, filter, audit and predict outcomes.

**How would you productionize it?**  
Add authenticated Teams or Zoom ingestion, a validated JSON-schema LLM extraction service, human-review queues for low-confidence items, role-based access, encryption, retention policies, monitoring and model-drift checks.

**What was the hardest analytical decision?**  
Defining meeting effectiveness without turning it into employee surveillance. I used transparent meeting-output and process metrics and documented responsible-use limitations.
