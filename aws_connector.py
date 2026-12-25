
import boto3
from datetime import datetime, timedelta, timezone


class AWSConnector:

    LOCALSTACK_ENDPOINT = "http://localhost:4566"
    REGION = "us-east-1"
    NAMESPACE = "CloudMind/LocalStack"

    INSTANCE_SPECS = {
        "t2.micro": {
            "cpu_cores": 1,
            "memory_gb": 1
        },
        "t2.small": {
            "cpu_cores": 1,
            "memory_gb": 2
        },
        "t2.medium": {
            "cpu_cores": 2,
            "memory_gb": 4
        }
    }

    def __init__(self):

        self.ec2 = boto3.client(
            "ec2",
            endpoint_url=self.LOCALSTACK_ENDPOINT,
            region_name=self.REGION,
            aws_access_key_id="test",
            aws_secret_access_key="test"
        )

        self.cloudwatch = boto3.client(
            "cloudwatch",
            endpoint_url=self.LOCALSTACK_ENDPOINT,
            region_name=self.REGION,
            aws_access_key_id="test",
            aws_secret_access_key="test"
        )

    # ------------------------------------------
    # Retrieve one CloudWatch metric
    # ------------------------------------------

    def get_metric_value(self, instance_id, metric_name):

        end_time = datetime.now(timezone.utc) + timedelta(minutes=1)
        start_time = end_time - timedelta(hours=1)

        response = self.cloudwatch.get_metric_statistics(
            Namespace=self.NAMESPACE,
            MetricName=metric_name,
            Dimensions=[
                {
                    "Name": "InstanceId",
                    "Value": instance_id
                }
            ],
            StartTime=start_time,
            EndTime=end_time,
            Period=60,
            Statistics=["Average", "Maximum"],
            Unit="Percent"
        )

        datapoints = response.get("Datapoints", [])

        if not datapoints:
            return None

        latest = max(
            datapoints,
            key=lambda point: point["Timestamp"]
        )

        return {
            "average": round(float(latest["Average"]), 2),
            "maximum": round(float(latest["Maximum"]), 2),
            "timestamp": latest["Timestamp"].isoformat()
        }

    # ------------------------------------------
    # Retrieve EC2 instances
    # ------------------------------------------

    def get_ec2_instances(self):

        response = self.ec2.describe_instances()

        instances = []

        for reservation in response.get("Reservations", []):

            for instance in reservation.get("Instances", []):

                name = "Unnamed Instance"

                for tag in instance.get("Tags", []):

                    if tag["Key"] == "Name":
                        name = tag["Value"]
                        break

                instances.append({
                    "id": instance["InstanceId"],
                    "name": name,
                    "instance_type": instance["InstanceType"],
                    "status": instance["State"]["Name"],
                    "availability_zone": instance.get(
                        "Placement", {}
                    ).get("AvailabilityZone")
                })

        return instances

    # ------------------------------------------
    # Normalize AWS resource
    # ------------------------------------------

    def normalize_resource(self, instance):

        instance_id = instance["id"]
        instance_type = instance["instance_type"]

        specifications = self.INSTANCE_SPECS.get(
            instance_type,
            {}
        )

        cpu_data = self.get_metric_value(
            instance_id,
            "CPUUtilization"
        )

        ram_data = self.get_metric_value(
            instance_id,
            "RAMUtilization"
        )

        disk_data = self.get_metric_value(
            instance_id,
            "DiskUtilization"
        )

        return {
            "id": instance_id,
            "name": instance["name"],

            "cpu_cores": specifications.get("cpu_cores"),
            "memory_gb": specifications.get("memory_gb"),

            "cpu_utilization": (
                cpu_data["average"] if cpu_data else None
            ),

            "ram_utilization": (
                ram_data["average"] if ram_data else None
            ),

            "disk_utilization": (
                disk_data["average"] if disk_data else None
            ),

            "network_mbps": None,

            "status": instance["status"],
            "instance_type": instance_type,
            "availability_zone": instance["availability_zone"],

            "source": "aws_localstack",

            "metric_source": (
                "synthetic_localstack_cloudwatch"
            ),

            "metric_details": {
                "cpu": cpu_data,
                "ram": ram_data,
                "disk": disk_data
            }
        }

    # ------------------------------------------
    # Get all AWS resources with metrics
    # ------------------------------------------

    def get_resources(self):

        instances = self.get_ec2_instances()

        resources = []

        for instance in instances:

            resources.append(
                self.normalize_resource(instance)
            )

        return resources
