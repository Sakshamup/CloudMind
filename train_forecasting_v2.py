
import os
import joblib
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

FILE_PATH = r"datasets\azure2019\azure_cpu_selected.csv"

FORECAST_STEPS = 3

MODEL_PATH = r"models\cpu_forecasting_model_v2.pkl"
FEATURES_PATH = r"models\cpu_forecasting_features_v2.pkl"


# --------------------------------------------------
# LOAD AND PREPARE DATA
# --------------------------------------------------

print("\nLoading Azure CPU dataset...")

df = pd.read_csv(FILE_PATH)

df = df.sort_values(
    ["vm_id", "timestamp"]
).copy()

df["raw_position"] = (
    df.groupby("vm_id").cumcount()
)

grouped = df.groupby("vm_id", sort=False)


# --------------------------------------------------
# ORIGINAL FEATURES: CPU HISTORY
# --------------------------------------------------

print("Creating CPU lag features...")

for lag in [1, 2, 3]:
    df[f"cpu_lag_{lag}"] = (
        grouped["avg_cpu"].shift(lag)
    )


# --------------------------------------------------
# NEW FEATURES: CPU CHANGES
# --------------------------------------------------

print("Creating CPU change features...")

df["cpu_change_1"] = (
    df["avg_cpu"] - df["cpu_lag_1"]
)

df["cpu_change_3"] = (
    df["avg_cpu"] - df["cpu_lag_3"]
)


# --------------------------------------------------
# NEW FEATURES: ROLLING STATISTICS
# --------------------------------------------------

print("Creating rolling statistics...")

df["rolling_mean_3"] = (
    df.groupby("vm_id")["avg_cpu"]
    .transform(
        lambda values: values.rolling(
            window=3,
            min_periods=3
        ).mean()
    )
)

df["rolling_std_3"] = (
    df.groupby("vm_id")["avg_cpu"]
    .transform(
        lambda values: values.rolling(
            window=3,
            min_periods=3
        ).std()
    )
)


# --------------------------------------------------
# TARGET: CPU 15 MINUTES INTO THE FUTURE
# --------------------------------------------------

print("Creating forecasting target...")

grouped = df.groupby("vm_id", sort=False)

df["cpu_target"] = (
    grouped["avg_cpu"].shift(-FORECAST_STEPS)
)

df["target_position"] = (
    grouped["raw_position"].shift(-FORECAST_STEPS)
)

df["split_boundary"] = (
    grouped["raw_position"]
    .transform("size") * 0.8
).astype(int)


# --------------------------------------------------
# FEATURE SELECTION
# --------------------------------------------------

features = [
    "avg_cpu",
    "min_cpu",
    "max_cpu",
    "cpu_lag_1",
    "cpu_lag_2",
    "cpu_lag_3",
    "cpu_change_1",
    "cpu_change_3",
    "rolling_mean_3",
    "rolling_std_3"
]


# Remove rows with unavailable historical or future data.
df = df.dropna().copy()


# --------------------------------------------------
# CHRONOLOGICAL TRAIN / TEST SPLIT
# --------------------------------------------------

train_mask = (
    df["target_position"] < df["split_boundary"]
)

test_mask = (
    df["raw_position"] >= df["split_boundary"]
)

train_df = df[train_mask].copy()
test_df = df[test_mask].copy()

X_train = train_df[features]
y_train = train_df["cpu_target"]

X_test = test_df[features]
y_test = test_df["cpu_target"]


print("\nDataset split:")
print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))
print("Testing VMs:", test_df["vm_id"].nunique())

if len(X_train) != 3000 or len(X_test) != 600:
    raise ValueError(
        "Unexpected sample counts. "
        "Check dataset and feature construction before comparing V1 and V2."
    )


# --------------------------------------------------
# TRAIN RANDOM FOREST MODEL
# --------------------------------------------------

print("\nTraining Random Forest V2...")

model = RandomForestRegressor(
    n_estimators=100,
    max_depth=8,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

predictions = model.predict(X_test)


# --------------------------------------------------
# PERSISTENCE BASELINE
# --------------------------------------------------

# Baseline assumes CPU stays at its current value.

baseline_predictions = test_df["avg_cpu"].to_numpy()


# --------------------------------------------------
# EVALUATION
# --------------------------------------------------

def evaluate_model(actual, predicted):

    mae = mean_absolute_error(
        actual,
        predicted
    )

    rmse = np.sqrt(
        mean_squared_error(actual, predicted)
    )

    r2 = r2_score(
        actual,
        predicted
    )

    bias = np.mean(
        predicted - actual
    )

    absolute_errors = np.abs(
        predicted - actual
    )

    return {
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2,
        "Bias": bias,
        "Median Absolute Error": np.median(
            absolute_errors
        ),
        "90th Percentile Error": np.percentile(
            absolute_errors, 90
        ),
        "Maximum Absolute Error": np.max(
            absolute_errors
        )
    }


rf_metrics = evaluate_model(
    y_test,
    predictions
)

baseline_metrics = evaluate_model(
    y_test,
    baseline_predictions
)


# --------------------------------------------------
# PRINT RESULTS
# --------------------------------------------------

print("\n" + "=" * 55)
print("CLOUDMIND CPU FORECASTING V2 RESULTS")
print("=" * 55)

print("\nRandom Forest V2:")

for metric, value in rf_metrics.items():
    print(f"{metric}: {value:.4f}")

print("\nPersistence Baseline:")

for metric, value in baseline_metrics.items():
    print(f"{metric}: {value:.4f}")


improvement = (
    baseline_metrics["MAE"] - rf_metrics["MAE"]
)

improvement_percentage = (
    improvement / baseline_metrics["MAE"]
) * 100

print("\nMAE Improvement:")
print(f"{improvement:.4f} percentage points")

print(
    f"Improvement percentage: "
    f"{improvement_percentage:.2f}%"
)


# --------------------------------------------------
# PER-VM ERROR ANALYSIS
# --------------------------------------------------

print("\n" + "=" * 55)
print("PER-VM TEST PERFORMANCE")
print("=" * 55)

results = test_df[
    ["vm_id", "timestamp", "avg_cpu", "cpu_target"]
].copy()

results["actual_cpu"] = y_test.to_numpy()
results["predicted_cpu"] = predictions

results["absolute_error"] = np.abs(
    results["actual_cpu"] - results["predicted_cpu"]
)

per_vm_mae = (
    results.groupby("vm_id")["absolute_error"]
    .mean()
    .sort_values(ascending=False)
)

print("\nWorst 10 VMs by MAE:")

print(
    per_vm_mae.head(10).round(4).to_string()
)


# --------------------------------------------------
# WORST INDIVIDUAL PREDICTIONS
# --------------------------------------------------

print("\n" + "=" * 55)
print("WORST 10 INDIVIDUAL PREDICTIONS")
print("=" * 55)

worst_predictions = (
    results.sort_values(
        "absolute_error",
        ascending=False
    )
    .head(10)
)

print(
    worst_predictions[
        [
            "vm_id",
            "timestamp",
            "actual_cpu",
            "predicted_cpu",
            "absolute_error"
        ]
    ].round(4).to_string(index=False)
)


# --------------------------------------------------
# FEATURE IMPORTANCE
# --------------------------------------------------

print("\n" + "=" * 55)
print("FEATURE IMPORTANCE")
print("=" * 55)

importance = pd.DataFrame({
    "feature": features,
    "importance": model.feature_importances_
})

importance = importance.sort_values(
    "importance",
    ascending=False
)

print(
    importance.round(6).to_string(index=False)
)


# --------------------------------------------------
# SAVE V2 MODEL SEPARATELY
# --------------------------------------------------

os.makedirs("models", exist_ok=True)

joblib.dump(model, MODEL_PATH)

joblib.dump(features, FEATURES_PATH)

print("\n" + "=" * 55)
print("V2 MODEL SAVED SUCCESSFULLY")
print("=" * 55)

print("Model:", MODEL_PATH)
print("Features:", FEATURES_PATH)

print("\nV1 model files were not modified.")
