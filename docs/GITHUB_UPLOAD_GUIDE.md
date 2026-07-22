# GitHub Upload Guide

## Browser method

1. Create a new public repository named `meetiq-meeting-intelligence`.
2. Do not initialize it with another README because this project already contains one.
3. Extract the project ZIP.
4. Upload the project files in smaller groups if the browser rejects the full folder.
5. Commit with the message: `Add MeetIQ meeting intelligence portfolio project`.
6. Add `assets/dashboard_preview.png` as the repository social preview.
7. Pin the repository to your GitHub profile.

The project is designed to remain below GitHub's 25 MB browser-upload limit per file. The largest included file is the standalone HTML dashboard, which is under 5 MB.

## Git command-line method

```bash
git init
git add .
git commit -m "Add MeetIQ meeting intelligence portfolio project"
git branch -M main
git remote add origin YOUR_REPOSITORY_URL
git push -u origin main
```

## Suggested repository description

AI-powered meeting intelligence analytics platform using Python, NLP, SQL, machine learning and Streamlit to track actions, decisions, risks, unresolved questions and meeting effectiveness.

## Suggested topics

`data-analytics`, `python`, `sql`, `nlp`, `machine-learning`, `streamlit`, `business-intelligence`, `portfolio-project`
