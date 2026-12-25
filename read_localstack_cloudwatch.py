import boto3
from datetime import datetime, timedelta, timezone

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

instances = [
    ("VM-001", "i-82e5377b317f4411e"),
    ("VM-002", "i-24e8c3c0177145333"),
    ("VM-003", "i-e6f3b7863862aae35")
]

print("\n========== CLOUDMIND CLOUDWATCH METRICS ==========\n")

end_time = datetime.now(timezone.utc) + timedelta(minutes=1)
start_time = end_time - timedelta(hours=1)

for name, instance_id in instances:

    response = cloudwatch.get_metric_statistics(
        Namespace="CloudMind/LocalStack",
        MetricName="CPUUtilization",
        Dimensions=[
            {
                "Name": "InstanceId",
                "Value": instance_id
            }
        ],
        StartTime=start_time,
        EndTime=end_time,
        Period=60,
        Statistics=["Average"]
    )

    datapoints = response["Datapoints"]

    print(f"Instance: {name}")

    if datapoints:
        latest = max(datapoints, key=lambda point: point["Timestamp"])
        print(f"CPU Utilization: {latest['Average']}%")
    else:
        print("No CPU metrics found.")

    print("-" * 45)