
from aws_connector import AWSConnector


def main():

    connector = AWSConnector()

    resources = connector.get_resources()

    print("\nAWS LOCALSTACK SYSTEM METRICS")
    print("=" * 45)

    for vm in resources:

        print(f"\nVM: {vm['name']}")
        print(f"Instance ID: {vm['id']}")
        print(f"Instance Type: {vm['instance_type']}")

        print(f"CPU: {vm['cpu_utilization']}%")
        print(f"RAM: {vm['ram_utilization']}%")
        print(f"Disk: {vm['disk_utilization']}%")

        print(f"Source: {vm['metric_source']}")

    print("\nTest completed.")


if __name__ == "__main__":
    main()
