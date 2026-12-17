
"""Load trusted Goodspace model artifacts."""
from pathlib import Path
import joblib

ROOT = Path(__file__).resolve().parent
MODEL_DIR = ROOT / "models"

def load_model(filename):
    path = MODEL_DIR / filename
    if not path.exists():
        return None
    return joblib.load(path)

nlp_complaint_classifier = load_model(
    "nlp_complaint_classifier.joblib"
)
knn_model = load_model("mlis_knn_classifier.joblib")
nb_model = load_model("mlis_naive_bayes_classifier.joblib")

def predict_mlis(raw_complaint: str) -> dict:
    if not isinstance(raw_complaint, str) or not raw_complaint.strip():
        raise ValueError("Please provide a non-empty complaint.")

    return {
        "knn_category": (
            str(knn_model.predict([raw_complaint])[0])
            if knn_model is not None else None
        ),
        "naive_bayes_category": (
            str(nb_model.predict([raw_complaint])[0])
            if nb_model is not None else None
        )
    }
