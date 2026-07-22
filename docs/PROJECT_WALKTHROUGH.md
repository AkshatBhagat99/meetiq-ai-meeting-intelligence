# Project Walkthrough

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python scripts/run_pipeline.py
streamlit run app/streamlit_app.py
```

The dashboard opens at the local Streamlit URL shown in the terminal.

## Fastest demo path

1. Open **Executive** and explain the KPI layer.
2. Open **Actions** and filter to one department.
3. Show how dependencies, workload and priority affect overdue risk.
4. Open **Intelligence** and explain recurring conversation loops.
5. Paste a sample transcript into **Transcript Analyzer**.
6. Open `sql/analytics_queries.sql` and demonstrate window functions and CTE-based business analysis.
7. Finish with `docs/RESUME_AND_INTERVIEW_GUIDE.md`.

## Rebuild artifacts

```bash
python scripts/generate_data.py
python scripts/build_database.py
python scripts/train_models.py
pytest
```

## GitHub checklist

- Add dashboard preview as the repository social image.
- Pin the repository to your GitHub profile.
- Include the project under a resume **Projects** section.
- Add screenshots to a short LinkedIn post.
- Do not upload confidential workplace transcripts.
