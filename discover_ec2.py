
import boto3

AWS_ENDPOINT = "http://localhost:4566"

session = boto3.Session(
    aws_access_key_id="test",
    aws_secret_access_key="test",
    region_name="us-east-1"
)

ec2 = session.client(
    "ec2",
    endpoint_url=AWS_ENDPOINT
)

response = ec2.describe_instances()

print("\n========== CLOUDMIND AWS RESOURCE DISCOVERY ==========\n")

total_instances = 0

for reservation in response["Reservations"]:

    for instance in reservation["Instances"]:

        total_instances += 1

        name = "Unnamed"

        for tag in instance.get("Tags", []):
            if tag["Key"] == "Name":
                name = tag["Value"]

        print(f"Name: {name}")
        print(f"Instance ID: {instance['InstanceId']}")
        print(f"Instance Type: {instance['InstanceType']}")
        print(f"State: {instance['State']['Name']}")
        print(f"Availability Zone: {instance['Placement']['AvailabilityZone']}")
        print("-" * 45)

print(f"\nTotal EC2 instances discovered: {total_instances}")
