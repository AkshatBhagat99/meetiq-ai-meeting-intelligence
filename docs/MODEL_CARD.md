# Model Card

## Sentence classifier

- **Purpose:** classify transcript lines as general discussion, action, decision, risk or question.
- **Model:** TF-IDF bigrams with class-balanced logistic regression.
- **Training data:** synthetic transcript lines generated from controlled templates.
- **Limitation:** random holdout performance is optimistic because train and test examples share generation patterns. Real transcripts require a separate labeled evaluation set.

## Overdue-action risk model

- **Purpose:** flag actions likely to become overdue.
- **Model:** random forest with categorical and numerical preprocessing.
- **Features:** priority, owner department, dependency count, reassignment count, owner workload, extraction confidence and due-window length.
- **Held-out synthetic performance:** approximately 0.76 ROC-AUC; exact values are stored in `models/overdue_risk_metrics.json`.

## Appropriate use

- Portfolio demonstration
- Analytical prototyping
- Human-reviewed prioritization experiments

## Inappropriate use

- Automated employee performance evaluation
- Disciplinary decisions
- Monitoring without consent
- Production deployment without privacy, fairness and accuracy validation
