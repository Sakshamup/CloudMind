import boto3
from datetime import datetime, timezone

AWS_ENDPOINT = "http://localhost:4566"

session = boto3.Session(
    aws_access_key_id="test",
    aws_secret_access_key="test",
    region_name="us-east-1"
)

cloudwatch = session.client(
    "cloudwatch",
    endpoint_url=AWS_ENDPOINT
)

test_metrics = [
    {
        "name": "VM-001",
        "instance_id": "i-82e5377b317f4411e",
        "cpu": 15.0
    },
    {
        "name": "VM-002",
        "instance_id": "i-24e8c3c0177145333",
        "cpu": 55.0
    },
    {
        "name": "VM-003",
        "instance_id": "i-e6f3b7863862aae35",
        "cpu": 92.0
    }
]

for vm in test_metrics:
    cloudwatch.put_metric_data(
        Namespace="CloudMind/LocalStack",
        MetricData=[
            {
                "MetricName": "CPUUtilization",
                "Dimensions": [
                    {
                        "Name": "InstanceId",
                        "Value": vm["instance_id"]
                    }
                ],
                "Timestamp": datetime.now(timezone.utc),
                "Value": vm["cpu"],
                "Unit": "Percent"
            }
        ]
    )

    print(
        f"Published CPU metric for {vm['name']}: "
        f"{vm['cpu']}%"
    )

print("\nSynthetic CloudWatch metrics published successfully!")