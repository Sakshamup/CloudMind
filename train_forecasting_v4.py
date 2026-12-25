
import os
import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import (
    RandomForestRegressor,
    HistGradientBoostingRegressor
)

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

RESULTS_DIR = "models"

FEATURES = [
    "avg_cpu",
    "min_cpu",
    "max_cpu",
    "cpu_lag_1",
    "cpu_lag_2",
    "cpu_lag_3"
]


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("\nLoading Azure CPU dataset...")

df = pd.read_csv(FILE_PATH)

df = df.sort_values(
    ["vm_id", "timestamp"]
).copy()

vm_ids = sorted(df["vm_id"].unique())

rng = np.random.RandomState(RANDOM_STATE)
shuffled_vm_ids = rng.permutation(vm_ids)

split_index = int(len(shuffled_vm_ids) * 0.8)

train_vm_ids = sorted(
    shuffled_vm_ids[:split_index]
)

test_vm_ids = sorted(
    shuffled_vm_ids[split_index:]
)

print("Total VMs:", len(vm_ids))
print("Training VMs:", len(train_vm_ids))
print("Testing VMs:", len(test_vm_ids))


# --------------------------------------------------
# SAVE VM SPLIT
# --------------------------------------------------

os.makedirs(RESULTS_DIR, exist_ok=True)

split_data = {
    "random_state": RANDOM_STATE,
    "train_vm_ids": train_vm_ids,
    "test_vm_ids": test_vm_ids
}

joblib.dump(
    split_data,
    os.path.join(
        RESULTS_DIR,
        "forecasting_v4_vm_split.pkl"
    )
)

print("\nVM split saved.")


# --------------------------------------------------
# FEATURE ENGINEERING
# --------------------------------------------------

print("\nCreating CPU lag features...")

grouped = df.groupby("vm_id", sort=False)

for lag in [1, 2, 3]:
    df[f"cpu_lag_{lag}"] = (
        grouped["avg_cpu"].shift(lag)
    )

df["cpu_target"] = (
    grouped["avg_cpu"].shift(-FORECAST_STEPS)
)

df = df.dropna().copy()


# --------------------------------------------------
# TRAIN / TEST SPLIT
# --------------------------------------------------

train_df = df[
    df["vm_id"].isin(train_vm_ids)
].copy()

test_df = df[
    df["vm_id"].isin(test_vm_ids)
].copy()

X_train = train_df[FEATURES]
X_test = test_df[FEATURES]

y_train = train_df["cpu_target"]
y_test = test_df["cpu_target"]

print("\nDataset split:")
print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))
print("Training VMs:", train_df["vm_id"].nunique())
print("Testing VMs:", test_df["vm_id"].nunique())

if set(train_df["vm_id"]).intersection(
    set(test_df["vm_id"])
):
    raise ValueError("VM leakage detected!")


# --------------------------------------------------
# MODEL 1: RANDOM FOREST
# --------------------------------------------------

print("\nTraining Random Forest...")

rf_model = RandomForestRegressor(
    n_estimators=100,
    max_depth=8,
    min_samples_leaf=2,
    random_state=RANDOM_STATE,
    n_jobs=-1
)

rf_model.fit(X_train, y_train)

rf_predictions = rf_model.predict(X_test)


# --------------------------------------------------
# MODEL 2: HIST GRADIENT BOOSTING
# --------------------------------------------------

print("\nTraining HistGradientBoosting...")

hgb_model = HistGradientBoostingRegressor(
    max_iter=150,
    learning_rate=0.05,
    max_leaf_nodes=15,
    l2_regularization=1.0,
    random_state=RANDOM_STATE
)

hgb_model.fit(X_train, y_train)

hgb_predictions = hgb_model.predict(X_test)


# --------------------------------------------------
# BASELINE
# --------------------------------------------------

baseline_predictions = (
    test_df["avg_cpu"].to_numpy()
)


# --------------------------------------------------
# EVALUATION FUNCTION
# --------------------------------------------------

def evaluate(actual, predicted):

    actual = np.asarray(actual)
    predicted = np.asarray(predicted)

    errors = np.abs(actual - predicted)

    return {
        "MAE": mean_absolute_error(
            actual, predicted
        ),
        "RMSE": np.sqrt(
            mean_squared_error(actual, predicted)
        ),
        "R2": r2_score(
            actual, predicted
        ),
        "Bias": np.mean(
            predicted - actual
        ),
        "Median Error": np.median(errors),
        "90th Percentile Error": np.percentile(
            errors, 90
        ),
        "Maximum Error": np.max(errors)
    }


# --------------------------------------------------
# COMPARE MODELS
# --------------------------------------------------

results = {
    "Random Forest": evaluate(
        y_test, rf_predictions
    ),
    "HistGradientBoosting": evaluate(
        y_test, hgb_predictions
    ),
    "Persistence Baseline": evaluate(
        y_test, baseline_predictions
    )
}

comparison = pd.DataFrame(results).T

print("\n" + "=" * 65)
print("CLOUDMIND V4 — ALGORITHM COMPARISON")
print("=" * 65)

print(
    comparison.round(4).to_string()
)


# --------------------------------------------------
# WORST PREDICTIONS
# --------------------------------------------------

analysis = test_df[
    ["vm_id", "timestamp", "avg_cpu", "cpu_target"]
].copy()

analysis["rf_prediction"] = rf_predictions
analysis["hgb_prediction"] = hgb_predictions
analysis["baseline_prediction"] = baseline_predictions

analysis["rf_error"] = np.abs(
    analysis["cpu_target"] - analysis["rf_prediction"]
)

analysis["hgb_error"] = np.abs(
    analysis["cpu_target"] - analysis["hgb_prediction"]
)

analysis["baseline_error"] = np.abs(
    analysis["cpu_target"] - analysis["baseline_prediction"]
)

print("\n" + "=" * 65)
print("WORST 10 RANDOM FOREST PREDICTIONS")
print("=" * 65)

print(
    analysis.nlargest(
        10, "rf_error"
    )[
        [
            "vm_id",
            "timestamp",
            "cpu_target",
            "rf_prediction",
            "rf_error"
        ]
    ].round(4).to_string(index=False)
)

print("\n" + "=" * 65)
print("WORST 10 GRADIENT BOOSTING PREDICTIONS")
print("=" * 65)

print(
    analysis.nlargest(
        10, "hgb_error"
    )[
        [
            "vm_id",
            "timestamp",
            "cpu_target",
            "hgb_prediction",
            "hgb_error"
        ]
    ].round(4).to_string(index=False)
)


# --------------------------------------------------
# FEATURE IMPORTANCE
# --------------------------------------------------

print("\n" + "=" * 65)
print("RANDOM FOREST FEATURE IMPORTANCE")
print("=" * 65)

importance = pd.DataFrame({
    "feature": FEATURES,
    "importance": rf_model.feature_importances_
})

print(
    importance.sort_values(
        "importance",
        ascending=False
    ).round(6).to_string(index=False)
)


# --------------------------------------------------
# SAVE RESULTS
# --------------------------------------------------

comparison.to_csv(
    os.path.join(
        RESULTS_DIR,
        "forecasting_v4_comparison.csv"
    )
)

analysis.to_csv(
    os.path.join(
        RESULTS_DIR,
        "forecasting_v4_predictions.csv"
    ),
    index=False
)

joblib.dump(
    rf_model,
    os.path.join(
        RESULTS_DIR,
        "forecasting_v4_random_forest.pkl"
    )
)

joblib.dump(
    hgb_model,
    os.path.join(
        RESULTS_DIR,
        "forecasting_v4_gradient_boosting.pkl"
    )
)

joblib.dump(
    FEATURES,
    os.path.join(
        RESULTS_DIR,
        "forecasting_v4_features.pkl"
    )
)

print("\n" + "=" * 65)
print("V4 EXPERIMENT COMPLETED")
print("=" * 65)

print("VM split saved.")
print("Comparison saved.")
print("Predictions saved.")
print("Both models saved.")

print("\nExisting CloudMind forecasting models were not modified.")
