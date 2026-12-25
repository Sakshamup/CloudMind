
from anomaly_detector import (
    group_anomalies_into_incidents,
    MAX_INCIDENT_GAP_SECONDS
)


def create_anomaly(snapshot_id, seconds):

    from datetime import datetime, timedelta, timezone

    start = datetime(2026, 12, 24, 10, 0, 0, tzinfo=timezone.utc)

    timestamp = start + timedelta(seconds=seconds)

    return {
        "vm_id": "VM-TEST",
        "vm_name": "Test VM",
        "snapshot_id": snapshot_id,
        "recorded_at": timestamp.isoformat(),
        "cpu_utilization": 90.0,
        "ram_utilization": 40.0,
        "severity": "High"
    }


# TEST 1: Consecutive anomalies 300 seconds apart.
# Expected: One sustained incident.

test_1 = [
    create_anomaly(101, 0),
    create_anomaly(102, 300)
]

result_1 = group_anomalies_into_incidents(test_1)

assert len(result_1) == 1
assert result_1[0]["incident_type"] == "Sustained"
assert result_1[0]["measurement_count"] == 2


# TEST 2: Consecutive anomalies 420 seconds apart.
# Expected: One sustained incident.

test_2 = [
    create_anomaly(201, 0),
    create_anomaly(202, 420)
]

result_2 = group_anomalies_into_incidents(test_2)

assert len(result_2) == 1
assert result_2[0]["incident_type"] == "Sustained"


# TEST 3: Consecutive anomalies 421 seconds apart.
# Expected: Two separate transient incidents.

test_3 = [
    create_anomaly(301, 0),
    create_anomaly(302, 421)
]

result_3 = group_anomalies_into_incidents(test_3)

assert len(result_3) == 2

assert all(
    incident["incident_type"] == "Transient"
    for incident in result_3
)


# TEST 4: Non-consecutive snapshot IDs.
# Expected: Two separate transient incidents,
# even though timestamps are only 300 seconds apart.

test_4 = [
    create_anomaly(401, 0),
    create_anomaly(403, 300)
]

result_4 = group_anomalies_into_incidents(test_4)

assert len(result_4) == 2


# TEST 5: Three consecutive anomalies.
# Expected: One sustained incident with three measurements.

test_5 = [
    create_anomaly(501, 0),
    create_anomaly(502, 300),
    create_anomaly(503, 600)
]

result_5 = group_anomalies_into_incidents(test_5)

assert len(result_5) == 1
assert result_5[0]["measurement_count"] == 3
assert result_5[0]["duration_seconds"] == 600


print("Maximum incident gap:", MAX_INCIDENT_GAP_SECONDS, "seconds")
print("TEST 1 passed: 300-second interval")
print("TEST 2 passed: 420-second interval")
print("TEST 3 passed: 421-second interval")
print("TEST 4 passed: Non-consecutive snapshots")
print("TEST 5 passed: Three consecutive anomalies")
print("\nAll five incident grouping tests passed!")
