
import pandas as pd
import numpy as np
import joblib
import os

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

FILE_PATH = r"datasets\azure2019\azure_cpu_selected.csv"
FORECAST_STEPS = 3

# Load dataset
df = pd.read_csv(FILE_PATH)
df = df.sort_values(["vm_id", "timestamp"]).copy()

# Preserve chronological position
df["raw_position"] = df.groupby("vm_id").cumcount()

grouped = df.groupby("vm_id", sort=False)

# Historical features
for lag in [1, 2, 3]:
    df[f"cpu_lag_{lag}"] = grouped["avg_cpu"].shift(lag)

# Future target
df["cpu_target"] = grouped["avg_cpu"].shift(-FORECAST_STEPS)
df["target_position"] = grouped["raw_position"].shift(-FORECAST_STEPS)

# Per-VM chronological boundary
df["split_boundary"] = (
    grouped["raw_position"].transform("size") * 0.8
).astype(int)

df = df.dropna().copy()

features = [
    "avg_cpu",
    "min_cpu",
    "max_cpu",
    "cpu_lag_1",
    "cpu_lag_2",
    "cpu_lag_3"
]

# Leakage-aware chronological split
train_mask = df["target_position"] < df["split_boundary"]
test_mask = df["raw_position"] >= df["split_boundary"]

X_train = df.loc[train_mask, features]
y_train = df.loc[train_mask, "cpu_target"]

X_test = df.loc[test_mask, features]
y_test = df.loc[test_mask, "cpu_target"]

test_info = df.loc[test_mask, ["vm_id", "timestamp"]].copy()

# Train model
model = RandomForestRegressor(
    n_estimators=100,
    max_depth=8,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

# Predictions
predictions = model.predict(X_test)
baseline_predictions = X_test["avg_cpu"].to_numpy()

# Overall metrics
model_mae = mean_absolute_error(y_test, predictions)
model_rmse = np.sqrt(mean_squared_error(y_test, predictions))
model_r2 = r2_score(y_test, predictions)

baseline_mae = mean_absolute_error(y_test, baseline_predictions)
baseline_rmse = np.sqrt(
    mean_squared_error(y_test, baseline_predictions)
)

baseline_r2 = r2_score(y_test, baseline_predictions)

# Prediction bias
prediction_bias = np.mean(predictions - y_test.to_numpy())

# Absolute errors
absolute_errors = np.abs(y_test.to_numpy() - predictions)

# Per-VM evaluation
evaluation = test_info.copy()
evaluation["actual_cpu"] = y_test.to_numpy()
evaluation["predicted_cpu"] = predictions
evaluation["absolute_error"] = absolute_errors

per_vm_mae = (
    evaluation.groupby("vm_id")["absolute_error"]
    .mean()
    .sort_values(ascending=False)
)

# Results
print("\n========== CLOUDMIND MODEL VALIDATION ==========")

print("\nDataset:")
print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))
print("Testing VMs:", test_info["vm_id"].nunique())

print("\nRandom Forest:")
print(f"MAE:  {model_mae:.4f}")
print(f"RMSE: {model_rmse:.4f}")
print(f"R2:   {model_r2:.4f}")

print("\nPersistence Baseline:")
print(f"MAE:  {baseline_mae:.4f}")
print(f"RMSE: {baseline_rmse:.4f}")
print(f"R2:   {baseline_r2:.4f}")

print("\nPrediction Bias:")
print(f"{prediction_bias:.4f} percentage points")

print("\nError Distribution:")
print(f"Median absolute error: {np.median(absolute_errors):.4f}")
print(f"90th percentile error: {np.percentile(absolute_errors, 90):.4f}")
print(f"Maximum absolute error: {np.max(absolute_errors):.4f}")

print("\nPer-VM MAE (highest errors first):")
print(per_vm_mae.to_string())
print("\nWorst 10 individual predictions:")

worst_predictions = evaluation.sort_values(
    "absolute_error",
    ascending=False
).head(10)

print(worst_predictions.to_string(index=False))

print("\nFeature Importance:")
importance = pd.Series(
    model.feature_importances_,
    index=features
).sort_values(ascending=False)

print(importance.to_string())

print("\n===============================================")

# Save model
os.makedirs("models", exist_ok=True)

model_path = "models/cpu_forecasting_model.pkl"

joblib.dump(model, model_path)
joblib.dump(features, "models/cpu_forecasting_features.pkl")

print("\nModel saved successfully!")
print("Model location:", model_path)
