
from aws_historical_optimizer import (
    analyze_aws_historical_resources
)

from database import get_aws_historical_metrics


def main():

    print("Fetching AWS historical metrics...")

    history = get_aws_historical_metrics(limit=1000)

    print("Records retrieved:", len(history))

    result = analyze_aws_historical_resources(history)

    print("\nAWS MULTI-METRIC HISTORICAL ANALYSIS")
    print("=" * 55)

    print("VMs analyzed:", result["total_vms_analyzed"])
    print("Recommendations:", result["total_recommendations"])
    print("Insufficient data VMs:", result["insufficient_data_vms"])

    for item in result["recommendations"]:

        print("\nVM:", item["vm_name"])
        print("Issue:", item["issue"])
        print("Severity:", item["severity"])
        print("Confidence:", item["confidence"])

        evidence = item["evidence"]

        print("Average CPU:", evidence["average_cpu"])
        print("Average RAM:", evidence["average_ram"])
        print("Average Disk:", evidence["average_disk"])

        print("Monitoring hours:", evidence["monitoring_hours"])
        print("Action:", item["action"])

    print("\nMetric source:", result["metric_type"])


if __name__ == "__main__":
    main()
