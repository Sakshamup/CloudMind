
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

# Create a security group for our simulated environment.
try:
    security_group = ec2.create_security_group(
        GroupName="cloudmind-security-group",
        Description="CloudMind simulated environment"
    )

    security_group_id = security_group["GroupId"]

except ec2.exceptions.ClientError:
    security_group_id = ec2.describe_security_groups(
        GroupNames=["cloudmind-security-group"]
    )["SecurityGroups"][0]["GroupId"]


# Create three simulated EC2 instances.
instances = [
    {
        "name": "VM-001",
        "instance_type": "t2.micro"
    },
    {
        "name": "VM-002",
        "instance_type": "t2.small"
    },
    {
        "name": "VM-003",
        "instance_type": "t2.medium"
    }
]

for vm in instances:

    response = ec2.run_instances(
        ImageId="ami-12345678",
        InstanceType=vm["instance_type"],
        MinCount=1,
        MaxCount=1,
        SecurityGroupIds=[security_group_id],
        TagSpecifications=[
            {
                "ResourceType": "instance",
                "Tags": [
                    {
                        "Key": "Name",
                        "Value": vm["name"]
                    },
                    {
                        "Key": "Project",
                        "Value": "CloudMind"
                    }
                ]
            }
        ]
    )

    instance_id = response["Instances"][0]["InstanceId"]

    print(
        f"Created {vm['name']} | "
        f"Type: {vm['instance_type']} | "
        f"ID: {instance_id}"
    )

print("\nCloudMind simulated EC2 setup completed!")
