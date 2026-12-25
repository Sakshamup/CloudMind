
import os
import joblib
import numpy as np
from datetime import datetime, timezone


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "models")

MODEL_PATH = os.path.join(MODEL_DIR, "workload_kmeans_model_v2.pkl")
SCALER_PATH = os.path.join(MODEL_DIR, "workload_scaler_v2.pkl")
FEATURES_PATH = os.path.join(MODEL_DIR, "workload_features_v2.pkl")

MINIMUM_READINGS = 10

# Load the existing trained model and preprocessing artifacts.
model = joblib.load(MODEL_PATH)
scaler = joblib.load(SCALER_PATH)
FEATURES = joblib.load(FEATURES_PATH)


def parse_timestamp(value):
    """Convert a database timestamp into Unix seconds."""

    if isinstance(value, (int, float)):
        return float(value)

    if isinstance(value, datetime):
        dt = value
    else:
        dt = datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        )

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)

    return dt.timestamp()


def extract_workload_features(history):
    """Calculate the exact features used by the training pipeline."""

    valid_records = []

    for record in history:
        cpu = record.get("cpu_utilization")
        timestamp = record.get("recorded_at")

        if cpu is None or timestamp is None:
            continue

        try:
            cpu = float(cpu)
            timestamp = parse_timestamp(timestamp)

            if not np.isfinite(cpu) or not np.isfinite(timestamp):
                continue

            valid_records.append((timestamp, cpu))

        except (ValueError, TypeError, OverflowError):
            continue

    if len(valid_records) < MINIMUM_READINGS:
        return None

    valid_records.sort(key=lambda item: item[0])

    timestamps = np.array(
        [item[0] for item in valid_records],
        dtype=float
    )

    cpu = np.array(
        [item[1] for item in valid_records],
        dtype=float
    )

    avg_cpu = float(np.mean(cpu))
    cpu_std = float(np.std(cpu))
    cpu_cv = float(cpu_std / (avg_cpu + 1e-6))

    # Match the training pipeline's trend calculation.
    trend_per_5min = float(
        np.polyfit(timestamps, cpu, 1)[0] * 300
    )

    spike_frequency = float(np.mean(cpu > 70) * 100)
    cpu_range = float(np.max(cpu) - np.min(cpu))

    features = {
        "avg_cpu": avg_cpu,
        "cpu_std": cpu_std,
        "cpu_cv": cpu_cv,
        "cpu_trend": trend_per_5min,
        "spike_frequency": spike_frequency,
        "cpu_range": cpu_range
    }

    return {
        feature: float(features[feature])
        for feature in FEATURES
    }


def classify_workload(vm_id, history):
    """Classify one VM using the saved V5.1 clustering model."""

    features = extract_workload_features(history)

    if features is None:
        return {
            "vm_id": vm_id,
            "status": "insufficient_history",
            "required_readings": MINIMUM_READINGS,
            "message": "At least 10 valid CPU measurements are required."
        }

    feature_vector = np.array(
        [[features[name] for name in FEATURES]],
        dtype=float
    )

    scaled_features = scaler.transform(feature_vector)

    cluster = int(model.predict(scaled_features)[0])

    # Derive the cluster description from the training centroids.
    centers = scaler.inverse_transform(model.cluster_centers_)

    avg_cpu_index = FEATURES.index("avg_cpu")
    variability_index = FEATURES.index("cpu_std")
    range_index = FEATURES.index("cpu_range")

    center = centers[cluster]

    is_bursty = (
        center[variability_index] > 10
        or center[range_index] > 40
    )

    profile = (
        "bursty_variable"
        if is_bursty
        else "stable_low_cpu"
    )

    return {
        "vm_id": vm_id,
        "status": "classified",
        "cluster": cluster,
        "workload_profile": profile,
        "description": (
            "Variable workload with significant CPU fluctuations."
            if is_bursty
            else "Relatively stable workload with low CPU variability."
        ),
        "features": features,
        "training_model": "CloudMind V5.1 KMeans",
        "training_silhouette_score": 0.756559,
        "evidence_source": "Current CloudMind historical CPU measurements",
        "recommendation": (
            "Investigate peak demand before considering downsizing."
            if is_bursty
            else "Consider historical utilization alongside RAM, peaks and monitoring duration before rightsizing."
        )
    }


def classify_multiple_workloads(workloads):
    """Classify multiple VMs from their historical measurements."""

    results = []

    for vm_id, history in workloads.items():
        results.append(
            classify_workload(vm_id, history)
        )

    return {
        "total_resources": len(results),
        "classified": sum(
            item["status"] == "classified"
            for item in results
        ),
        "insufficient_history": sum(
            item["status"] == "insufficient_history"
            for item in results
        ),
        "results": results
    }
