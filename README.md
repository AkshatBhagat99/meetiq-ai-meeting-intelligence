# MeetIQ

**AI-Powered Meeting Intelligence and Accountability Analytics**

MeetIQ converts unstructured meeting transcripts into structured actions, decisions, risks, deadlines, questions and recurring-topic signals. It then combines those records with SQL, machine learning and an interactive dashboard to answer a practical business question: **Are meetings producing clear decisions and completed outcomes?**

![Dashboard preview](assets/dashboard_preview.png)

## What this project demonstrates

- Python data generation, cleaning and NLP-oriented parsing
- SQL schema design, joins, CTEs, controls and window functions
- Exploratory and diagnostic analytics
- Machine-learning classification and risk scoring
- KPI definition and business storytelling
- Streamlit dashboard development
- Testing, documentation, Docker and CI/CD basics

## Dataset

The included synthetic dataset contains:

- 150 meetings across 20 projects and 8 departments
- 50 participant personas
- 15,000+ transcript lines
- 1,800+ action items
- 1,000+ decisions
- 800+ risks
- 1,000+ questions

All names, conversations and business records are synthetic.

## Dashboard modules

1. **Executive Overview:** meeting cost, effectiveness, overdue actions, trends and attention list
2. **Action Accountability:** completion, overdue workload, dependencies and action register
3. **Decision, Risk and Topic Intelligence:** decision conversion, risk portfolio, unresolved questions and conversation loops
4. **Meeting Quality and Cost:** duration, effectiveness, cost and low-value meeting candidates
5. **Transcript Analyzer:** local extraction of actions, decisions, risks, owners and deadlines
6. **Data Explorer:** inspect every analytical table

## Architecture

![Architecture](assets/architecture.png)

```text
Transcripts → preprocessing → extraction/classification → normalized data model
            → SQL analytics + ML risk scoring → Streamlit / Power BI
```

## Instant offline preview

Open `dashboard/meetiq_dashboard.html` in a browser. This standalone interactive dashboard does not require Python.

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python scripts/run_pipeline.py
streamlit run app/streamlit_app.py
```

The processed data and model artifacts are already included, so you can also run the dashboard immediately after installing dependencies.

## Run tests

```bash
pytest
```

## Repository structure

```text
app/                    Streamlit dashboard
dashboard/              Standalone interactive HTML dashboard
assets/                 Preview and architecture images
data/raw_transcripts/   Sample TXT transcripts
data/processed/         Analytics-ready CSV tables
docs/                   Business case, KPI, Power BI and interview guides
models/                 Trained model artifacts and metrics
notebooks/              EDA, NLP and modeling walkthroughs
scripts/                Rebuild and command-line scripts
sql/                    Schema, data-quality controls and analytics
src/meetiq/             Reusable Python package
tests/                  Unit and data-quality tests
```

## Model results

- The overdue-action risk model reaches approximately **0.76 ROC-AUC** on a held-out synthetic test set.
- The sentence classifier has near-perfect random-holdout performance because the data is template-generated. This is documented as an optimistic synthetic benchmark, not a real-world accuracy claim.

See [Model Card](docs/MODEL_CARD.md) for responsible-use guidance.

## Resume bullets

- Built an end-to-end meeting intelligence platform using Python, NLP, SQL and Streamlit to transform 15,000+ synthetic transcript lines into structured actions, decisions, risks, deadlines and unresolved questions.
- Designed a normalized analytical model and reusable SQL analysis library across 150 meetings, enabling measurement of action completion, recurring blockers, meeting cost, decision-to-action conversion and an explainable effectiveness score.
- Developed a machine-learning model to flag overdue-action risk using priority, workload, dependencies, reassignment history and deadline windows, achieving approximately 0.76 ROC-AUC on a held-out synthetic test set.

## Responsible use

MeetIQ is a portfolio prototype. Real workplace deployment would require employee consent, access controls, data-retention policies, encryption, bias evaluation, human review and legal/privacy approval. Meeting analytics should improve processes rather than become a hidden employee-surveillance tool.

## License

MIT
