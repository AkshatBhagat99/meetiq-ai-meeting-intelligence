# Start Here

## Fastest preview

Double-click `open_offline_dashboard_windows.bat` to open the included interactive HTML dashboard without installing Python.

## Windows setup for the full app

1. Install Python 3.10 or newer.
2. Extract this project ZIP.
3. Double-click `setup_and_run_windows.bat`.
4. Wait for dependencies to install.
5. The MeetIQ dashboard will open in your browser.

For later runs, double-click `run_dashboard_windows.bat`.

## Manual setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

## What to show recruiters

- `assets/dashboard_preview.png`
- The running Streamlit dashboard
- `sql/analytics_queries.sql`
- `notebooks/04_overdue_risk_model.ipynb`
- `docs/RESUME_AND_INTERVIEW_GUIDE.md`

## Resume placement

Add the project below Professional Experience in a **Projects** section using the title and three bullets in `docs/RESUME_AND_INTERVIEW_GUIDE.md`.

## Important disclosure

All records and transcripts are synthetic. Do not upload confidential employer transcripts to a public repository.
