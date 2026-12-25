
import os
import joblib
import numpy as np
import pandas as pd

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

# --------------------------------------------------
# 1. LOAD DATASET
# --------------------------------------------------

DATASET_PATH = "datasets/azure2019/azure_cpu_selected.csv"
MODEL_DIR = "models"

os.makedirs(MODEL_DIR, exist_ok=True)

print("Loading Azure CPU dataset...")

df = pd.read_csv(
    DATASET_PATH,
    header=None,
    names=[
        "timestamp",
        "vm_id",
        "min_cpu",
        "max_cpu",
        "avg_cpu"
    ]
)

df = df.sort_values(["vm_id", "timestamp"])

print(f"Total records: {len(df)}")
print(f"Total VMs: {df['vm_id'].nunique()}")

# --------------------------------------------------
# 2. EXTRACT WORKLOAD FEATURES
# --------------------------------------------------

print("\nExtracting improved workload characteristics...")

workloads = []

for vm_id, group in df.groupby("vm_id"):

    if len(group) < 10:
        continue

    cpu = group["avg_cpu"].to_numpy(dtype=float)
    timestamps = group["timestamp"].to_numpy(dtype=float)

    # Average CPU utilization
    avg_cpu = np.mean(cpu)

    # CPU variability
    cpu_std = np.std(cpu)

    # Coefficient of variation
    cpu_cv = cpu_std / (avg_cpu + 1e-6)

    # CPU trend in percentage points per 5 minutes
    trend_per_5min = np.polyfit(timestamps, cpu, 1)[0] * 300

    # Percentage of readings above 70% CPU
    spike_frequency = np.mean(cpu > 70) * 100

    # CPU range
    cpu_range = np.max(cpu) - np.min(cpu)

    workloads.append({
        "vm_id": vm_id,
        "avg_cpu": avg_cpu,
        "cpu_std": cpu_std,
        "cpu_cv": cpu_cv,
        "cpu_trend": trend_per_5min,
        "spike_frequency": spike_frequency,
        "cpu_range": cpu_range,
        "peak_cpu": np.max(cpu),
        "min_cpu": np.min(cpu)
    })

workload_df = pd.DataFrame(workloads)

FEATURES = [
    "avg_cpu",
    "cpu_std",
    "cpu_cv",
    "cpu_trend",
    "spike_frequency",
    "cpu_range"
]

X = workload_df[FEATURES].replace(
    [np.inf, -np.inf], np.nan
).fillna(0)

# --------------------------------------------------
# 3. SCALE FEATURES
# --------------------------------------------------

print("\nScaling workload features...")

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# --------------------------------------------------
# 4. TEST DIFFERENT CLUSTER COUNTS
# --------------------------------------------------

print("\nTesting cluster counts from 2 to 6...")

cluster_scores = []

for k in range(2, 7):

    model = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=20
    )

    labels = model.fit_predict(X_scaled)

    score = silhouette_score(X_scaled, labels)

    cluster_scores.append({
        "clusters": k,
        "silhouette_score": score,
        "smallest_cluster": pd.Series(labels).value_counts().min()
    })

    print(
        f"K={k} | "
        f"Silhouette Score={score:.4f} | "
        f"Smallest cluster={cluster_scores[-1]['smallest_cluster']}"
    )

# --------------------------------------------------
# 5. SELECT BEST CLUSTER COUNT
# --------------------------------------------------

scores_df = pd.DataFrame(cluster_scores)

best_k = int(
    scores_df.loc[
        scores_df["silhouette_score"].idxmax(),
        "clusters"
    ]
)

print(f"\nBest cluster count by silhouette score: {best_k}")

# --------------------------------------------------
# 6. TRAIN FINAL MODEL
# --------------------------------------------------

print("\nTraining final K-Means model...")

final_model = KMeans(
    n_clusters=best_k,
    random_state=42,
    n_init=20
)

workload_df["cluster"] = final_model.fit_predict(X_scaled)

final_score = silhouette_score(
    X_scaled,
    workload_df["cluster"]
)

# --------------------------------------------------
# 7. CLUSTER SUMMARY
# --------------------------------------------------

summary = workload_df.groupby("cluster").agg(
    vm_count=("vm_id", "count"),
    avg_cpu=("avg_cpu", "mean"),
    cpu_std=("cpu_std", "mean"),
    cpu_cv=("cpu_cv", "mean"),
    cpu_trend=("cpu_trend", "mean"),
    spike_frequency=("spike_frequency", "mean"),
    cpu_range=("cpu_range", "mean"),
    peak_cpu=("peak_cpu", "mean"),
    min_cpu=("min_cpu", "mean")
).round(3)

print("\n" + "=" * 65)
print("CLOUDMIND V5.1 — IMPROVED WORKLOAD CLUSTERING")
print("=" * 65)

print(f"\nSelected clusters: {best_k}")
print(f"Silhouette Score: {final_score:.4f}")

print("\nCluster Summary:")
print(summary)

# --------------------------------------------------
# 8. SAVE RESULTS
# --------------------------------------------------

workload_df.to_csv(
    os.path.join(MODEL_DIR, "workload_clustering_v2_results.csv"),
    index=False
)

scores_df.to_csv(
    os.path.join(MODEL_DIR, "workload_clustering_v2_scores.csv"),
    index=False
)

joblib.dump(
    final_model,
    os.path.join(MODEL_DIR, "workload_kmeans_model_v2.pkl")
)

joblib.dump(
    scaler,
    os.path.join(MODEL_DIR, "workload_scaler_v2.pkl")
)

joblib.dump(
    FEATURES,
    os.path.join(MODEL_DIR, "workload_features_v2.pkl")
)

print("\nSaved V5.1 models and results successfully.")
