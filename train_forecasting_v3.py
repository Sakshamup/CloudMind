
import os
import joblib
import numpy as np
import pandas as pd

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
RANDOM_STATE = 42

V1_FEATURES = [
    "avg_cpu",
    "min_cpu",
    "max_cpu",
    "cpu_lag_1",
    "cpu_lag_2",
    "cpu_lag_3"
]

V2_FEATURES = V1_FEATURES + [
    "cpu_change_1",
    "cpu_change_3",
    "rolling_mean_3",
    "rolling_std_3"
]


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("\nLoading Azure CPU dataset...")

df = pd.read_csv(FILE_PATH)

df = df.sort_values(
    ["vm_id", "timestamp"]
).copy()

# Assign each VM a stable chronological position.
vm_ids = sorted(df["vm_id"].unique())

rng = np.random.RandomState(RANDOM_STATE)
shuffled_vm_ids = rng.permutation(vm_ids)

# 80% of VMs for training, 20% for testing.
split_index = int(len(shuffled_vm_ids) * 0.8)

train_vm_ids = set(shuffled_vm_ids[:split_index])
test_vm_ids = set(shuffled_vm_ids[split_index:])

print("Total VMs:", len(vm_ids))
print("Training VMs:", len(train_vm_ids))
print("Testing VMs:", len(test_vm_ids))


# --------------------------------------------------
# FEATURE ENGINEERING
# --------------------------------------------------

print("\nCreating CPU history features...")

grouped = df.groupby("vm_id", sort=False)

df["raw_position"] = grouped.cumcount()

for lag in [1, 2, 3]:
    df[f"cpu_lag_{lag}"] = (
        grouped["avg_cpu"].shift(lag)
    )

df["cpu_change_1"] = (
    df["avg_cpu"] - df["cpu_lag_1"]
)

df["cpu_change_3"] = (
    df["avg_cpu"] - df["cpu_lag_3"]
)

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

df["cpu_target"] = (
    grouped["avg_cpu"].shift(-FORECAST_STEPS)
)

df = df.dropna().copy()


# --------------------------------------------------
# SPLIT BY VM ID
# --------------------------------------------------

train_df = df[
    df["vm_id"].isin(train_vm_ids)
].copy()

test_df = df[
    df["vm_id"].isin(test_vm_ids)
].copy()

X_train_v1 = train_df[V1_FEATURES]
X_test_v1 = test_df[V1_FEATURES]

X_train_v2 = train_df[V2_FEATURES]
X_test_v2 = test_df[V2_FEATURES]

y_train = train_df["cpu_target"]
y_test = test_df["cpu_target"]

print("\nDataset split:")
print("Training samples:", len(train_df))
print("Testing samples:", len(test_df))
print("Training VMs:", train_df["vm_id"].nunique())
print("Testing VMs:", test_df["vm_id"].nunique())

overlap = train_vm_ids.intersection(test_vm_ids)

if overlap:
    raise ValueError("VM leakage detected!")

print("VM overlap: 0")


# --------------------------------------------------
# MODEL TRAINING FUNCTION
# --------------------------------------------------

def create_model():
    return RandomForestRegressor(
        n_estimators=100,
        max_depth=8,
        min_samples_leaf=2,
        random_state=RANDOM_STATE,
        n_jobs=-1
    )


print("\nTraining V1-feature model...")

model_v1 = create_model()
model_v1.fit(X_train_v1, y_train)

pred_v1 = model_v1.predict(X_test_v1)


print("\nTraining V2-feature model...")

model_v2 = create_model()
model_v2.fit(X_train_v2, y_train)

pred_v2 = model_v2.predict(X_test_v2)


# --------------------------------------------------
# PERSISTENCE BASELINE
# --------------------------------------------------

baseline_predictions = test_df["avg_cpu"].to_numpy()


# --------------------------------------------------
# EVALUATION
# --------------------------------------------------

def evaluate(actual, predicted):

    absolute_errors = np.abs(
        np.asarray(actual) - np.asarray(predicted)
    )

    return {
        "MAE": mean_absolute_error(actual, predicted),
        "RMSE": np.sqrt(
            mean_squared_error(actual, predicted)
        ),
        "R2": r2_score(actual, predicted),
        "Bias": np.mean(
            np.asarray(predicted) - np.asarray(actual)
        ),
        "Median Error": np.median(absolute_errors),
        "90th Percentile Error": np.percentile(
            absolute_errors, 90
        ),
        "Maximum Error": np.max(absolute_errors)
    }


results = {
    "Random Forest V1 Features": evaluate(y_test, pred_v1),
    "Random Forest V2 Features": evaluate(y_test, pred_v2),
    "Persistence Baseline": evaluate(
        y_test, baseline_predictions
    )
}


# --------------------------------------------------
# PRINT COMPARISON
# --------------------------------------------------

print("\n" + "=" * 65)
print("CLOUDMIND V3 — UNSEEN VM EVALUATION")
print("=" * 65)

comparison = pd.DataFrame(results).T

print(comparison.round(4).to_string())


# --------------------------------------------------
# PER-VM ERROR ANALYSIS
# --------------------------------------------------

analysis = test_df[
    ["vm_id", "timestamp", "avg_cpu", "cpu_target"]
].copy()

analysis["v1_prediction"] = pred_v1
analysis["v2_prediction"] = pred_v2
analysis["baseline_prediction"] = baseline_predictions

analysis["v1_error"] = np.abs(
    analysis["cpu_target"] - analysis["v1_prediction"]
)

analysis["v2_error"] = np.abs(
    analysis["cpu_target"] - analysis["v2_prediction"]
)

analysis["baseline_error"] = np.abs(
    analysis["cpu_target"] - analysis["baseline_prediction"]
)

per_vm = analysis.groupby("vm_id").agg(
    v1_mae=("v1_error", "mean"),
    v2_mae=("v2_error", "mean"),
    baseline_mae=("baseline_error", "mean")
)

print("\n" + "=" * 65)
print("PER-VM RESULTS — WORST 10 V1 VMs")
print("=" * 65)

print(
    per_vm.sort_values(
        "v1_mae",
        ascending=False
    ).head(10).round(4).to_string()
)


# --------------------------------------------------
# FEATURE IMPORTANCE
# --------------------------------------------------

print("\n" + "=" * 65)
print("V1 FEATURE IMPORTANCE")
print("=" * 65)

importance_v1 = pd.DataFrame({
    "feature": V1_FEATURES,
    "importance": model_v1.feature_importances_
})

print(
    importance_v1.sort_values(
        "importance",
        ascending=False
    ).round(6).to_string(index=False)
)


print("\n" + "=" * 65)
print("V2 FEATURE IMPORTANCE")
print("=" * 65)

importance_v2 = pd.DataFrame({
    "feature": V2_FEATURES,
    "importance": model_v2.feature_importances_
})

print(
    importance_v2.sort_values(
        "importance",
        ascending=False
    ).round(6).to_string(index=False)
)


# --------------------------------------------------
# SAVE EXPERIMENT RESULTS
# --------------------------------------------------

os.makedirs("models", exist_ok=True)

comparison.to_csv(
    r"models\forecasting_v3_comparison.csv"
)

per_vm.to_csv(
    r"models\forecasting_v3_per_vm.csv"
)

print("\nV3 evaluation completed.")
print("Comparison saved: models\\forecasting_v3_comparison.csv")
print("Per-VM results saved: models\\forecasting_v3_per_vm.csv")

print("\nExisting V1 and V2 model files were not modified.")
