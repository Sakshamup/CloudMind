
import boto3
from datetime import datetime, timezone


LOCALSTACK_ENDPOINT = "http://localhost:4566"

REGION = "us-east-1"

NAMESPACE = "CloudMind/LocalStack"


cloudwatch = boto3.client(
    "cloudwatch",
    endpoint_url=LOCALSTACK_ENDPOINT,
    region_name=REGION,
    aws_access_key_id="test",
    aws_secret_access_key="test"
)


# Synthetic demonstration measurements.
# These are NOT actual operating-system measurements.

TEST_METRICS = [
    {
        "name": "VM-001",
        "instance_id": "i-82e5377b317f4411e",
        "cpu": 15,
        "ram": 25,
        "disk": 40
    },
    {
        "name": "VM-002",
        "instance_id": "i-24e8c3c0177145333",
        "cpu": 55,
        "ram": 60,
        "disk": 55
    },
    {
        "name": "VM-003",
        "instance_id": "i-e6f3b7863862aae35",
        "cpu": 92,
        "ram": 75,
        "disk": 70
    }
]


def publish_metric(instance_id, metric_name, value):

    cloudwatch.put_metric_data(
        Namespace=NAMESPACE,
        MetricData=[
            {
                "MetricName": metric_name,
                "Dimensions": [
                    {
                        "Name": "InstanceId",
                        "Value": instance_id
                    }
                ],
                "Timestamp": datetime.now(timezone.utc),
                "Value": float(value),
                "Unit": "Percent"
            }
        ]
    )


def main():

    print("Publishing synthetic LocalStack system metrics...")
    print()

    for vm in TEST_METRICS:

        publish_metric(
            vm["instance_id"],
            "CPUUtilization",
            vm["cpu"]
        )

        publish_metric(
            vm["instance_id"],
            "RAMUtilization",
            vm["ram"]
        )

        publish_metric(
            vm["instance_id"],
            "DiskUtilization",
            vm["disk"]
        )

        print(
            f'{vm["name"]}: '
            f'CPU={vm["cpu"]}% | '
            f'RAM={vm["ram"]}% | '
            f'Disk={vm["disk"]}%'
        )

    print()
    print("All synthetic system metrics published successfully.")


if __name__ == "__main__":
    main()
