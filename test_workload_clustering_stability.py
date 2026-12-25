
import numpy as np
import pandas as pd

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, adjusted_rand_score

# --------------------------------------------------
# 1. LOAD DATASET
# --------------------------------------------------

DATASET_PATH = "datasets/azure2019/azure_cpu_selected.csv"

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
# 2. EXTRACT FEATURES
# --------------------------------------------------

print("\nExtracting workload characteristics...")

workloads = []

for vm_id, group in df.groupby("vm_id"):

    if len(group) < 10:
        continue

    cpu = group["avg_cpu"].to_numpy(dtype=float)
    timestamps = group["timestamp"].to_numpy(dtype=float)

    avg_cpu = np.mean(cpu)
    cpu_std = np.std(cpu)
    cpu_cv = cpu_std / (avg_cpu + 1e-6)

    trend_per_5min = np.polyfit(
        timestamps, cpu, 1
    )[0] * 300

    spike_frequency = np.mean(cpu > 70) * 100
    cpu_range = np.max(cpu) - np.min(cpu)

    workloads.append({
        "vm_id": vm_id,
        "avg_cpu": avg_cpu,
        "cpu_std": cpu_std,
        "cpu_cv": cpu_cv,
        "cpu_trend": trend_per_5min,
        "spike_frequency": spike_frequency,
        "cpu_range": cpu_range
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

print("\nScaling features...")

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# --------------------------------------------------
# 4. TEST 10 RANDOM SEEDS
# --------------------------------------------------

print("\nRunning K-Means with 10 random seeds...")

seeds = [0, 7, 21, 42, 77, 100, 123, 202, 365, 999]

all_labels = []
results = []

for seed in seeds:

    model = KMeans(
        n_clusters=2,
        random_state=seed,
        n_init=1
    )

    labels = model.fit_predict(X_scaled)

    score = silhouette_score(X_scaled, labels)

    cluster_sizes = pd.Series(labels).value_counts()

    results.append({
        "seed": seed,
        "silhouette_score": score,
        "cluster_0_size": int(cluster_sizes.get(0, 0)),
        "cluster_1_size": int(cluster_sizes.get(1, 0))
    })

    all_labels.append(labels)

    print(
        f"Seed={seed:>3} | "
        f"Silhouette={score:.4f} | "
        f"Cluster sizes={sorted(cluster_sizes.tolist())}"
    )

# --------------------------------------------------
# 5. COMPARE CLUSTER AGREEMENT
# --------------------------------------------------

print("\nComparing cluster assignments...")

ari_scores = []

for i in range(len(all_labels)):

    for j in range(i + 1, len(all_labels)):

        ari = adjusted_rand_score(
            all_labels[i],
            all_labels[j]
        )

        ari_scores.append(ari)

        print(
            f"Seed {seeds[i]} vs {seeds[j]}: "
            f"ARI={ari:.4f}"
        )

# --------------------------------------------------
# 6. FINAL SUMMARY
# --------------------------------------------------

results_df = pd.DataFrame(results)

print("\n" + "=" * 60)
print("CLOUDMIND V5.1 — CLUSTERING STABILITY TEST")
print("=" * 60)

print("\nSilhouette Score Statistics:")
print(f"Mean: {results_df['silhouette_score'].mean():.4f}")
print(f"Minimum: {results_df['silhouette_score'].min():.4f}")
print(f"Maximum: {results_df['silhouette_score'].max():.4f}")

print("\nCluster Agreement Statistics:")
print(f"Mean ARI: {np.mean(ari_scores):.4f}")
print(f"Minimum ARI: {np.min(ari_scores):.4f}")
print(f"Maximum ARI: {np.max(ari_scores):.4f}")

print("\nAll Run Results:")
print(results_df.to_string(index=False))

# --------------------------------------------------
# 7. SAVE RESULTS
# --------------------------------------------------

results_df.to_csv(
    "models/workload_clustering_stability.csv",
    index=False
)

ari_df = pd.DataFrame({
    "ari_score": ari_scores
})

ari_df.to_csv(
    "models/workload_clustering_stability_ari.csv",
    index=False
)

print("\nStability results saved successfully.")
