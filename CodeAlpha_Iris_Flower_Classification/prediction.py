"""Inference for the original saved Iris model; no retraining or network."""
from pathlib import Path
import math

import joblib
import pandas as pd

FEATURE_COLUMNS = ["SepalLengthCm", "SepalWidthCm", "PetalLengthCm", "PetalWidthCm"]
SAMPLES = {
    "Iris-setosa example": [5.1, 3.5, 1.4, 0.2],
    "Iris-versicolor example": [6.0, 2.9, 4.5, 1.5],
    "Iris-virginica example": [6.5, 3.0, 5.2, 2.0],
}


def load_models(folder):
    """Load only the trusted model files bundled with this repository."""
    directory = Path(folder)
    return tuple(joblib.load(directory / filename)
                 for filename in ("best_model.pkl", "scaler.pkl", "label_encoder.pkl"))


def predict(models, measurements):
    if len(measurements) != len(FEATURE_COLUMNS) or any(
        not math.isfinite(float(value)) or float(value) <= 0 for value in measurements
    ):
        raise ValueError("Provide four positive, finite measurements in centimeters.")
    model, scaler, encoder = models
    input_data = pd.DataFrame([measurements], columns=FEATURE_COLUMNS, dtype=float)
    scaled = scaler.transform(input_data)
    encoded_prediction = model.predict(scaled)[0]
    predicted = str(encoder.inverse_transform([encoded_prediction])[0])
    # Probability columns follow the estimator's classes_, not the encoder's
    # independent class ordering.
    model_classes = encoder.inverse_transform(model.classes_)
    probabilities = model.predict_proba(scaled)[0]
    distribution = {str(label): float(value) for label, value in zip(model_classes, probabilities)}
    return predicted, distribution
