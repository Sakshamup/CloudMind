
from aws_connector import AWSConnector
from unified_optimizer import generate_unified_recommendations


connector = AWSConnector()

resources = connector.get_resources()

result = generate_unified_recommendations(
    historical_analysis={"recommendations": []},
    cost_analysis={"recommendations": []},
    anomaly_analysis={"incidents": []},
    forecasts=[],
    resources=resources
)

print("\n========== AWS OPTIMIZATION TEST ==========\n")

for item in result["recommendations"]:

    cpu = next(
        (
            evidence["cpu_utilization"]
            for evidence in item["evidence"]
            if evidence["source"] == "AWS CloudWatch"
        ),
        None
    )

    print("VM:", item["vm_name"])
    print("CPU:", cpu)
    print("Decision:", item["decision"])
    print("Recommendation:", item["recommendation"])
    print("Confidence:", item["confidence"])
    print("-" * 45)

print("\n========== SUMMARY ==========\n")

print("Total VMs:", result["total_vms_analyzed"])
print("Capacity reviews:", result["capacity_reviews"])
print("Investigations:", result["investigations"])
print("Monthly savings:", result["estimated_monthly_savings_usd"])
