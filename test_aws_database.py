
from aws_connector import AWSConnector
from database import (
    save_aws_resource_metrics,
    get_aws_historical_metrics
)


def main():

    print("Connecting to LocalStack...")

    connector = AWSConnector()

    resources = connector.get_resources()

    print("\nSaving AWS metrics to Supabase...")

    result = save_aws_resource_metrics(resources)

    print("\nSAVE RESULT")
    print(result)

    print("\nVERIFYING SAVED METRICS")

    history = get_aws_historical_metrics(limit=10)

    for vm in history:

        print(
            f"VM: {vm['vm_name']} | "
            f"CPU: {vm['cpu_utilization']}% | "
            f"RAM: {vm['ram_utilization']}% | "
            f"Disk: {vm['disk_utilization']}%"
        )


if __name__ == "__main__":
    main()
