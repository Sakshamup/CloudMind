
import joblib
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"

# Load saved model and feature names
model = joblib.load(
    MODEL_DIR / "cpu_forecasting_model.pkl"
)

features = joblib.load(
    MODEL_DIR / "cpu_forecasting_features.pkl"
)


def predict_cpu(
    avg_cpu,
    min_cpu,
    max_cpu,
    cpu_lag_1,
    cpu_lag_2,
    cpu_lag_3
):
    """
    Predict CPU utilization 15 minutes ahead.
    """

    input_data = pd.DataFrame(
        [[
            avg_cpu,
            min_cpu,
            max_cpu,
            cpu_lag_1,
            cpu_lag_2,
            cpu_lag_3
        ]],
        columns=features
    )

    prediction = model.predict(input_data)[0]

    # CPU utilization is represented as a percentage.
    prediction = max(0.0, min(100.0, float(prediction)))

    return round(prediction, 2)


if __name__ == "__main__":

    # Example input for testing
    predicted_cpu = predict_cpu(
        avg_cpu=25.0,
        min_cpu=20.0,
        max_cpu=30.0,
        cpu_lag_1=23.0,
        cpu_lag_2=21.0,
        cpu_lag_3=19.0
    )

    print("\n========== CLOUDMIND CPU FORECAST ==========")
    print("Current CPU: 25.0%")
    print("Forecast horizon: 15 minutes")
    print("Predicted CPU:", predicted_cpu, "%")
    print("============================================")
