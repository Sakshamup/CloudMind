
# CloudMind - Chronological ML Anomaly Detection
# Incident Grouping + Sustained Anomaly Detection

from collections import defaultdict
from datetime import datetime

import numpy as np
from sklearn.ensemble import IsolationForest


MINIMUM_MEASUREMENTS = 20

MINIMUM_CPU_DEVIATION = 15
MINIMUM_RAM_DEVIATION = 15

TRAINING_RATIO = 0.80

# CloudMind monitoring runs every 300 seconds (5 minutes).
# Allow up to 420 seconds for scheduling and processing delays.
# Snapshot IDs must also be consecutive.
MAX_INCIDENT_GAP_SECONDS = 420

# Two or more consecutive anomaly measurements indicate sustained behavior.
MINIMUM_SUSTAINED_MEASUREMENTS = 2


def parse_timestamp(timestamp):

    if not timestamp:
        return None

    try:

        return datetime.fromisoformat(
            timestamp.replace("Z", "+00:00")
        )

    except (ValueError, TypeError):

        return None


def classify_severity(cpu, ram):

    maximum_usage = max(cpu, ram)

    if maximum_usage >= 95:
        return "Critical"

    elif maximum_usage >= 85:
        return "High"

    elif maximum_usage >= 70:
        return "Medium"

    else:
        return "Low"


def group_anomalies_into_incidents(anomalies):

    grouped_vms = defaultdict(list)

    for anomaly in anomalies:
        grouped_vms[anomaly["vm_id"]].append(anomaly)

    incidents = []

    for vm_id, vm_anomalies in grouped_vms.items():

        vm_anomalies.sort(
            key=lambda item: item["snapshot_id"]
        )

        current_group = []

        for anomaly in vm_anomalies:

            if not current_group:
                current_group.append(anomaly)
                continue

            previous = current_group[-1]

            previous_dt = parse_timestamp(
                previous.get("recorded_at")
            )

            current_dt = parse_timestamp(
                anomaly.get("recorded_at")
            )

            consecutive = (
                anomaly["snapshot_id"]
                == previous["snapshot_id"] + 1
            )

            within_time_limit = False

            if previous_dt and current_dt:

                # Avoid comparing timezone-aware and naive timestamps.
                if (
                    previous_dt.tzinfo is None
                    and current_dt.tzinfo is not None
                ):
                    previous_dt = previous_dt.replace(
                        tzinfo=current_dt.tzinfo
                    )

                elif (
                    current_dt.tzinfo is None
                    and previous_dt.tzinfo is not None
                ):
                    current_dt = current_dt.replace(
                        tzinfo=previous_dt.tzinfo
                    )

                gap = (
                    current_dt - previous_dt
                ).total_seconds()

                within_time_limit = (
                    0 <= gap <= MAX_INCIDENT_GAP_SECONDS
                )

            if consecutive and within_time_limit:

                current_group.append(anomaly)

            else:

                incidents.append(
                    create_incident(vm_id, current_group)
                )

                current_group = [anomaly]

        if current_group:

            incidents.append(
                create_incident(vm_id, current_group)
            )

    return incidents


def create_incident(vm_id, measurements):

    first = measurements[0]
    last = measurements[-1]

    sustained = (
        len(measurements) >= MINIMUM_SUSTAINED_MEASUREMENTS
    )

    severity_order = {
        "Low": 1,
        "Medium": 2,
        "High": 3,
        "Critical": 4
    }

    highest_severity = max(
        measurements,
        key=lambda item: severity_order[item["severity"]]
    )["severity"]

    duration_seconds = 0

    if len(measurements) > 1:

        start = parse_timestamp(
            first.get("recorded_at")
        )

        end = parse_timestamp(
            last.get("recorded_at")
        )

        if start and end:

            if start.tzinfo is None and end.tzinfo is not None:
                start = start.replace(tzinfo=end.tzinfo)

            elif end.tzinfo is None and start.tzinfo is not None:
                end = end.replace(tzinfo=start.tzinfo)

            duration_seconds = max(
                0,
                int((end - start).total_seconds())
            )

    return {

        "incident_id": f"{vm_id}-{first['snapshot_id']}",

        "vm_id": vm_id,
        "vm_name": first["vm_name"],

        "incident_type": (
            "Sustained" if sustained else "Transient"
        ),

        "severity": highest_severity,

        "measurement_count": len(measurements),

        "duration_seconds": duration_seconds,

        "start_time": first.get("recorded_at"),
        "end_time": last.get("recorded_at"),

        "measurements": measurements

    }


def detect_resource_anomalies(history):

    grouped_vms = defaultdict(list)

    for record in history:
        grouped_vms[record["vm_id"]].append(record)

    results = []

    analyzed_vms = 0

    for vm_id, records in grouped_vms.items():

        if len(records) < MINIMUM_MEASUREMENTS:
            continue

        records.sort(
            key=lambda record: record["snapshot_id"]
        )

        features = np.array([
            [
                float(record["cpu_utilization"]),
                float(record["ram_utilization"])
            ]
            for record in records
        ])

        split_index = int(
            len(features) * TRAINING_RATIO
        )

        training_data = features[:split_index]
        testing_data = features[split_index:]

        if len(training_data) < 15 or len(testing_data) == 0:
            continue

        model = IsolationForest(
            contamination="auto",
            random_state=42
        )

        model.fit(training_data)

        predictions = model.predict(testing_data)

        scores = model.decision_function(testing_data)

        median_cpu = float(np.median(training_data[:, 0]))
        median_ram = float(np.median(training_data[:, 1]))

        analyzed_vms += 1

        for index, prediction in enumerate(predictions):

            if prediction != -1:
                continue

            record_index = split_index + index
            record = records[record_index]

            cpu = float(testing_data[index, 0])
            ram = float(testing_data[index, 1])

            cpu_deviation = abs(cpu - median_cpu)
            ram_deviation = abs(ram - median_ram)

            if (
                cpu_deviation < MINIMUM_CPU_DEVIATION
                and ram_deviation < MINIMUM_RAM_DEVIATION
            ):
                continue

            snapshot_info = record.get("metric_snapshots") or {}

            severity = classify_severity(cpu, ram)

            results.append({

                "vm_id": vm_id,
                "vm_name": record["vm_name"],

                "snapshot_id": record["snapshot_id"],

                "recorded_at": snapshot_info.get("recorded_at"),

                "cpu_utilization": cpu,
                "ram_utilization": ram,

                "cpu_deviation": round(cpu_deviation, 2),
                "ram_deviation": round(ram_deviation, 2),

                "anomaly_score": round(
                    float(scores[index]), 4
                ),

                "severity": severity,

                "detection_method": (
                    "Chronological Isolation Forest + Baseline Deviation"
                )

            })

    incidents = group_anomalies_into_incidents(results)

    sustained_count = sum(
        1 for incident in incidents
        if incident["incident_type"] == "Sustained"
    )

    transient_count = sum(
        1 for incident in incidents
        if incident["incident_type"] == "Transient"
    )

    return {

        "data_source": "Supabase historical metrics",

        "algorithm": (
            "Chronological Isolation Forest + "
            "Baseline Deviation + Incident Grouping"
        ),

        "minimum_measurements_required": MINIMUM_MEASUREMENTS,

        "training_ratio": TRAINING_RATIO,

        "total_vms_analyzed": analyzed_vms,

        "total_vms_waiting_for_data": (
            len(grouped_vms) - analyzed_vms
        ),

        "total_anomalies_detected": len(results),

        "total_incidents_detected": len(incidents),

        "sustained_incidents": sustained_count,

        "transient_incidents": transient_count,

        "incidents": incidents,

        # Retained for compatibility with the existing dashboard.
        "anomalies": results

    }
