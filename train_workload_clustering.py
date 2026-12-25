
import os
import joblib
import numpy as np
import pandas as pd

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

FILE_PATH = r"datasets\azure2019\azure_cpu_selected.csv"

N_CLUSTERS = 4
RANDOM_STATE = 42

OUTPUT_DIR = "models"


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("\nLoading Azure CPU dataset...")

df = pd.read_csv(FILE_PATH)

df = df.sort_values(
    ["vm_id", "timestamp"]
).copy()

print("Total records:", len(df))
print("Total VMs:", df["vm_id"].nunique())


# --------------------------------------------------
# FEATURE ENGINEERING
# --------------------------------------------------

print("\nExtracting workload characteristics...")

workload_features = []

for vm_id, group in df.groupby("vm_id"):

    cpu = group["avg_cpu"].to_numpy()

    timestamps = group["timestamp"].to_numpy()

    if len(cpu) < 10:
        continue

    # 1. Average CPU utilization
    avg_cpu = np.mean(cpu)

    # 2. CPU variability
    cpu_std = np.std(cpu)

    # 3. CPU trend
    trend = np.polyfit(
        timestamps,
        cpu,
        1
    )[0]

    # 4. Spike frequency
    # A reading is considered high when CPU exceeds 70%.
    spike_frequency = np.mean(cpu > 70) * 100

    # Additional useful features
    peak_cpu = np.max(cpu)

    min_cpu = np.min(cpu)

    workload_features.append({
        "vm_id": vm_id,
        "avg_cpu": avg_cpu,
        "cpu_std": cpu_std,
        "cpu_trend": trend,
        "spike_frequency": spike_frequency,
        "peak_cpu": peak_cpu,
        "min_cpu": min_cpu
    })


features_df = pd.DataFrame(workload_features)

FEATURE_COLUMNS = [
    "avg_cpu",
    "cpu_std",
    "cpu_trend",
    "spike_frequency"
]

X = features_df[FEATURE_COLUMNS]


# --------------------------------------------------
# FEATURE SCALING
# --------------------------------------------------

print("\nScaling workload features...")

scaler = StandardScaler()

X_scaled = scaler.fit_transform(X)


# --------------------------------------------------
# K-MEANS CLUSTERING
# --------------------------------------------------

print("\nTraining K-Means clustering model...")

kmeans = KMeans(
    n_clusters=N_CLUSTERS,
    random_state=RANDOM_STATE,
    n_init=10
)

features_df["cluster"] = kmeans.fit_predict(
    X_scaled
)


# --------------------------------------------------
# CLUSTER EVALUATION
# --------------------------------------------------

score = silhouette_score(
    X_scaled,
    features_df["cluster"]
)

print("\n" + "=" * 60)
print("CLOUDMIND V5 — WORKLOAD CLUSTERING")
print("=" * 60)

print("\nSilhouette Score:", round(score, 4))


# --------------------------------------------------
# CLUSTER SUMMARY
# --------------------------------------------------

print("\nCluster Summary:")

summary = features_df.groupby("cluster").agg(
    vm_count=("vm_id", "count"),
    avg_cpu=("avg_cpu", "mean"),
    cpu_std=("cpu_std", "mean"),
    cpu_trend=("cpu_trend", "mean"),
    spike_frequency=("spike_frequency", "mean"),
    peak_cpu=("peak_cpu", "mean"),
    min_cpu=("min_cpu", "mean")
)

print(summary.round(3).to_string())


# --------------------------------------------------
# DISPLAY VM ASSIGNMENTS
# --------------------------------------------------

print("\n" + "=" * 60)
print("VM CLUSTER ASSIGNMENTS")
print("=" * 60)

print(
    features_df[
        [
            "vm_id",
            "avg_cpu",
            "cpu_std",
            "cpu_trend",
            "spike_frequency",
            "cluster"
        ]
    ].round(3).to_string(index=False)
)


# --------------------------------------------------
# SAVE RESULTS
# --------------------------------------------------

os.makedirs(OUTPUT_DIR, exist_ok=True)

features_df.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "workload_clustering_results.csv"
    ),
    index=False
)

joblib.dump(
    kmeans,
    os.path.join(
        OUTPUT_DIR,
        "workload_kmeans_model.pkl"
    )
)

joblib.dump(
    scaler,
    os.path.join(
        OUTPUT_DIR,
        "workload_scaler.pkl"
    )
)

joblib.dump(
    FEATURE_COLUMNS,
    os.path.join(
        OUTPUT_DIR,
        "workload_features.pkl"
    )
)

print("\n" + "=" * 60)
print("WORKLOAD CLUSTERING COMPLETED")
print("=" * 60)

print("Results saved.")
print("K-Means model saved.")
print("Scaler saved.")
print("Feature list saved.")

print("\nExisting forecasting models were not modified.")
