
from unified_optimizer import generate_unified_recommendations


def run_test(name, historical, cost, anomalies, forecasts):

    result = generate_unified_recommendations(
        historical_analysis=historical,
        cost_analysis=cost,
        anomaly_analysis=anomalies,
        forecasts=forecasts
    )

    print("\n" + "=" * 55)
    print(name)
    print("=" * 55)

    for vm in result["recommendations"]:

        print("VM:", vm["vm_name"])
        print("Decision:", vm["decision"])
        print("Recommendation:", vm["recommendation"])
        print("Severity:", vm["severity"])
        print("Confidence:", vm["confidence"])
        print(
            "Estimated monthly savings:",
            vm["estimated_monthly_savings_usd"]
        )
        print("Manual review:", vm["requires_manual_review"])

    return result


empty_historical = {
    "recommendations": []
}

empty_cost = {
    "recommendations": []
}

empty_anomalies = {
    "incidents": []
}


# ------------------------------------------
# TEST 1: Strong downsizing candidate
# ------------------------------------------

historical_1 = {
    "recommendations": [
        {
            "vm_id": "VM-001",
            "vm_name": "Test VM 1",
            "issue": "Sustained Resource Underutilization",
            "confidence": "High",
            "risk": "Low based on observed utilization",
            "evidence": {
                "monitoring_hours": 180
            }
        }
    ]
}

cost_1 = {
    "recommendations": [
        {
            "vm_id": "VM-001",
            "vm_name": "Test VM 1",
            "opportunity": "Strong downsizing candidate",
            "estimated_monthly_savings_usd": 18.0,
            "eligible_for_review": True,
            "confidence": "Eligible for review"
        }
    ]
}

test_1 = run_test(
    "TEST 1 - Strong downsizing",
    historical_1,
    cost_1,
    empty_anomalies,
    []
)


# ------------------------------------------
# TEST 2: Sustained anomaly
# ------------------------------------------

anomalies_2 = {
    "incidents": [
        {
            "vm_id": "VM-002",
            "vm_name": "Test VM 2",
            "incident_type": "Sustained",
            "severity": "High",
            "measurement_count": 3,
            "duration_seconds": 600,
            "start_time": "2026-12-24T10:00:00Z",
            "end_time": "2026-12-24T10:10:00Z"
        }
    ]
}

test_2 = run_test(
    "TEST 2 - Sustained anomaly",
    empty_historical,
    empty_cost,
    anomalies_2,
    []
)


# ------------------------------------------
# TEST 3: High predicted CPU
# ------------------------------------------

forecasts_3 = [
    {
        "vm_id": "VM-003",
        "vm_name": "Test VM 3",
        "status": "forecast_available",
        "current_cpu": 65.0,
        "predicted_cpu": 91.0,
        "forecast_minutes": 15
    }
]

test_3 = run_test(
    "TEST 3 - High predicted CPU",
    empty_historical,
    empty_cost,
    empty_anomalies,
    forecasts_3
)


# ------------------------------------------
# TEST 4: No optimization signals
# ------------------------------------------

test_4 = run_test(
    "TEST 4 - No actionable signals",
    empty_historical,
    empty_cost,
    empty_anomalies,
    []
)

# ------------------------------------------
# TEST 5: Conflicting signals
# Underutilization vs high predicted CPU
# ------------------------------------------

historical_5 = {
    "recommendations": [
        {
            "vm_id": "VM-005",
            "vm_name": "Test VM 5",
            "issue": "Sustained Resource Underutilization",
            "confidence": "High",
            "risk": "Low based on observed utilization",
            "evidence": {
                "monitoring_hours": 180
            }
        }
    ]
}

cost_5 = {
    "recommendations": [
        {
            "vm_id": "VM-005",
            "vm_name": "Test VM 5",
            "opportunity": "Strong downsizing candidate",
            "estimated_monthly_savings_usd": 18.0,
            "eligible_for_review": True,
            "confidence": "Eligible for review"
        }
    ]
}

forecasts_5 = [
    {
        "vm_id": "VM-005",
        "vm_name": "Test VM 5",
        "status": "forecast_available",
        "current_cpu": 70.0,
        "predicted_cpu": 91.0,
        "forecast_minutes": 15
    }
]

test_5 = run_test(
    "TEST 5 - Conflicting signals",
    historical_5,
    cost_5,
    empty_anomalies,
    forecasts_5
)

assert test_5["recommendations"][0]["decision"] == (
    "Capacity Investigation"
)

assert test_5["recommendations"][0][
    "estimated_monthly_savings_usd"
] == 0

assert test_5["recommendations"][0][
    "requires_manual_review"
] is True


# ------------------------------------------
# TEST 6: High utilization vs cost savings
# ------------------------------------------

historical_6 = {
    "recommendations": [
        {
            "vm_id": "VM-006",
            "vm_name": "Test VM 6",
            "issue": "Consistently High Resource Utilization",
            "confidence": "High",
            "risk": "Elevated",
            "evidence": {
                "monitoring_hours": 180
            }
        }
    ]
}

cost_6 = {
    "recommendations": [
        {
            "vm_id": "VM-006",
            "vm_name": "Test VM 6",
            "opportunity": "Strong downsizing candidate",
            "estimated_monthly_savings_usd": 18.0,
            "eligible_for_review": True,
            "confidence": "Eligible for review"
        }
    ]
}

test_6 = run_test(
    "TEST 6 - High utilization vs cost savings",
    historical_6,
    cost_6,
    empty_anomalies,
    []
)

assert test_6["recommendations"][0]["decision"] == (
    "Capacity Review"
)

assert test_6["recommendations"][0][
    "estimated_monthly_savings_usd"
] == 0

assert test_6["recommendations"][0][
    "requires_manual_review"
] is True

# ------------------------------------------
# TEST 7: Sustained anomaly vs underutilization
# ------------------------------------------

historical_7 = {
    "recommendations": [
        {
            "vm_id": "VM-007",
            "vm_name": "Test VM 7",
            "issue": "Sustained Resource Underutilization",
            "confidence": "High",
            "risk": "Low based on observed utilization",
            "evidence": {
                "monitoring_hours": 180
            }
        }
    ]
}

cost_7 = {
    "recommendations": [
        {
            "vm_id": "VM-007",
            "vm_name": "Test VM 7",
            "opportunity": "Strong downsizing candidate",
            "estimated_monthly_savings_usd": 18.0,
            "eligible_for_review": True,
            "confidence": "Eligible for review"
        }
    ]
}

anomalies_7 = {
    "incidents": [
        {
            "vm_id": "VM-007",
            "vm_name": "Test VM 7",
            "incident_type": "Sustained",
            "severity": "High",
            "measurement_count": 3,
            "duration_seconds": 600,
            "start_time": "2026-12-24T10:00:00Z",
            "end_time": "2026-12-24T10:10:00Z"
        }
    ]
}

test_7 = run_test(
    "TEST 7 - Sustained anomaly vs underutilization",
    historical_7,
    cost_7,
    anomalies_7,
    []
)

assert len(test_7["recommendations"]) == 1

assert test_7["recommendations"][0]["decision"] == (
    "Investigate"
)

assert test_7["recommendations"][0][
    "estimated_monthly_savings_usd"
] == 0

assert test_7["recommendations"][0][
    "requires_manual_review"
] is True


# ------------------------------------------
# TEST 8: Insufficient historical evidence
# ------------------------------------------

historical_8 = {
    "recommendations": [
        {
            "vm_id": "VM-008",
            "vm_name": "Test VM 8",
            "issue": "Sustained Resource Underutilization",
            "confidence": "Insufficient",
            "risk": "Low based on observed utilization",
            "evidence": {
                "monitoring_hours": 10
            }
        }
    ]
}

cost_8 = {
    "recommendations": [
        {
            "vm_id": "VM-008",
            "vm_name": "Test VM 8",
            "opportunity": "Strong downsizing candidate",
            "estimated_monthly_savings_usd": 18.0,
            "eligible_for_review": False,
            "confidence": "Insufficient data"
        }
    ]
}

test_8 = run_test(
    "TEST 8 - Insufficient historical evidence",
    historical_8,
    cost_8,
    empty_anomalies,
    []
)

assert test_8["recommendations"][0]["decision"] == (
    "Continue Monitoring"
)

assert test_8["recommendations"][0][
    "estimated_monthly_savings_usd"
] == 0

assert test_8["recommendations"][0][
    "requires_manual_review"
] is False
# ------------------------------------------
# BASIC VALIDATION
# ------------------------------------------

assert test_1["recommendations"][0]["decision"] == (
    "Downsizing Review"
)

assert test_1["recommendations"][0][
    "estimated_monthly_savings_usd"
] == 18.0

assert test_2["recommendations"][0]["decision"] == (
    "Investigate"
)

assert test_2["recommendations"][0][
    "requires_manual_review"
] is True

assert test_3["recommendations"][0]["decision"] == (
    "Capacity Investigation"
)

assert test_4["total_vms_analyzed"] == 0

print("\nAll four basic tests passed successfully.")
