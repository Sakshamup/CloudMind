
from datetime import datetime, timedelta, timezone

from cost_optimizer import (
    get_data_confidence,
    analyze_historical_cost_optimization
)


def create_records(hours, count=30):
    now = datetime.now(timezone.utc)

    records = []

    for index in range(count):

        timestamp = now - timedelta(
            hours=hours * (count - index - 1) / (count - 1)
        )

        records.append({
            "snapshot_id": index + 1,
            "vm_id": "TEST-VM",
            "vm_name": "Test VM",
            "cpu_cores": 2,
            "memory_gb": 4,
            "cpu_utilization": 10.0,
            "ram_utilization": 20.0,
            "metric_snapshots": {
                "recorded_at": timestamp.isoformat()
            }
        })

    return records


# ------------------------------------------
# TEST 1: Less than 24 hours
# ------------------------------------------

records_1 = create_records(10)

result_1 = get_data_confidence(records_1)

assert result_1["confidence"] == "Insufficient data"
assert result_1["eligible_for_review"] is False


# ------------------------------------------
# TEST 2: At least 24 hours
# ------------------------------------------

records_2 = create_records(48)

result_2 = get_data_confidence(records_2)

assert result_2["confidence"] == "Preliminary"
assert result_2["eligible_for_review"] is False


# ------------------------------------------
# TEST 3: At least 168 hours
# ------------------------------------------

records_3 = create_records(200)

result_3 = get_data_confidence(records_3)

assert result_3["confidence"] == "Eligible for review"
assert result_3["eligible_for_review"] is True


# ------------------------------------------
# TEST 4: Full history vs latest 20
# ------------------------------------------

records_4 = create_records(200)

result_4 = analyze_historical_cost_optimization(
    records_4
)

vm_result = result_4["recommendations"][0]

assert vm_result["measurements_analyzed"] == 20

assert vm_result["monitoring_duration_hours"] == 200.0

assert vm_result["eligible_for_review"] is True

assert vm_result["estimated_monthly_savings_usd"] > 0


print("\nAll four cost optimizer tests passed successfully.")
