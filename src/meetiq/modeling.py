from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .config import MODELS_DIR, PROCESSED_DIR, RANDOM_SEED


def train_sentence_classifier(processed_dir: Path = PROCESSED_DIR, models_dir: Path = MODELS_DIR) -> dict:
    frame = pd.read_csv(processed_dir / "transcript.csv")
    X_train, X_test, y_train, y_test = train_test_split(
        frame.text,
        frame.sentence_type,
        test_size=0.25,
        random_state=RANDOM_SEED,
        stratify=frame.sentence_type,
    )
    model = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=12000, sublinear_tf=True)),
        ("classifier", LogisticRegression(max_iter=1200, class_weight="balanced", random_state=RANDOM_SEED)),
    ])
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    report = classification_report(y_test, predictions, output_dict=True, zero_division=0)
    metrics = {
        "accuracy": round(accuracy_score(y_test, predictions), 4),
        "macro_f1": round(f1_score(y_test, predictions, average="macro"), 4),
        "weighted_f1": round(f1_score(y_test, predictions, average="weighted"), 4),
        "classification_report": report,
        "test_rows": int(len(X_test)),
    }
    models_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, models_dir / "sentence_classifier.joblib")
    (models_dir / "sentence_classifier_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


def train_overdue_risk_model(processed_dir: Path = PROCESSED_DIR, models_dir: Path = MODELS_DIR) -> dict:
    frame = pd.read_csv(processed_dir / "actions.csv")
    features = ["priority", "owner_department", "dependency_count", "reassignment_count", "owner_open_workload", "confidence_score", "due_window_days"]
    X = frame[features]
    y = frame.is_overdue
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=RANDOM_SEED, stratify=y
    )
    categorical = ["priority", "owner_department"]
    numeric = ["dependency_count", "reassignment_count", "owner_open_workload", "confidence_score", "due_window_days"]
    preprocessor = ColumnTransformer([
        ("categorical", OneHotEncoder(handle_unknown="ignore"), categorical),
        ("numeric", StandardScaler(), numeric),
    ])
    model = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", RandomForestClassifier(n_estimators=250, min_samples_leaf=5, class_weight="balanced", random_state=RANDOM_SEED)),
    ])
    model.fit(X_train, y_train)
    probabilities = model.predict_proba(X_test)[:, 1]
    predictions = (probabilities >= 0.5).astype(int)
    metrics = {
        "accuracy": round(accuracy_score(y_test, predictions), 4),
        "f1": round(f1_score(y_test, predictions), 4),
        "roc_auc": round(roc_auc_score(y_test, probabilities), 4),
        "test_rows": int(len(X_test)),
        "positive_rate": round(float(y.mean()), 4),
    }
    models_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, models_dir / "overdue_risk_model.joblib")
    (models_dir / "overdue_risk_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics
