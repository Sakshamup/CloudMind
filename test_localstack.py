
import boto3

AWS_ENDPOINT = "http://localhost:4566"

# LocalStack accepts dummy credentials for local development.
# These are not real AWS credentials.

session = boto3.Session(
    aws_access_key_id="test",
    aws_secret_access_key="test",
    region_name="us-east-1"
)

sts = session.client(
    "sts",
    endpoint_url=AWS_ENDPOINT
)

try:

    response = sts.get_caller_identity()

    print("\nLocalStack connection successful!")
    print("Account ID:", response["Account"])
    print("User ID:", response["UserId"])
    print("ARN:", response["Arn"])

except Exception as error:

    print("\nLocalStack connection failed!")
    print("Error:", error)
