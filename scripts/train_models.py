from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from meetiq.modeling import train_overdue_risk_model, train_sentence_classifier

if __name__ == "__main__":
    output = {
        "sentence_classifier": train_sentence_classifier(),
        "overdue_risk_model": train_overdue_risk_model(),
    }
    print(json.dumps(output, indent=2))
