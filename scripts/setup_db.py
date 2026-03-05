import os
from dotenv import load_dotenv
import boto3
from botocore.exceptions import ClientError

load_dotenv()

def create_table_if_not_exists(dynamo_resource):
    try:
        urls_table = dynamo_resource.create_table(
            TableName=os.getenv("DYNAMO_TABLE_NAME", "url_mapping"), 
            KeySchema=[{'AttributeName': 'short_id','KeyType': 'HASH'}],
            AttributeDefinitions=[{'AttributeName': 'short_id','AttributeType': 'S'}],
            ProvisionedThroughput={'ReadCapacityUnits': 2,'WriteCapacityUnits': 2})
        urls_table.wait_until_exists()
        print("Table url_mapping created successfully.")
    except ClientError as ce:
        if ce.response['Error']['Code'] == 'ResourceInUseException':
            print("Table url_mapping already exists. Skipping creation.")
        else:
            print(f"Unexpected error: {ce}")
            raise
        
def enable_ttl(dynamo_client, table_name: str, ttl_attribute_name: str):
    try:
        dynamo_client.update_time_to_live(
            TableName=table_name,
            TimeToLiveSpecification={
                'Enabled': True,
                'AttributeName': ttl_attribute_name
            }
        )
        print("TTL has been enabled successfully.")
    except ClientError as ce:
        if ce.response['Error']['Code'] == 'ValidationException':
             print(f"TTL is already enabled in table {table_name}. Skipping.")
        else:
            print(f"Couldn't enable TTL: {ce}")
            raise
    except Exception as ex:
        print(f"Non-AWS Error: {ex}")
        raise

if __name__ == "__main__":
    endpoint = f"{os.getenv("DYNAMO_PROTOCOL")}://{os.getenv("DYNAMO_HOST")}:{os.getenv("DYNAMO_PORT")}"
    dynamo_resource = boto3.resource(
        "dynamodb",
        endpoint_url=endpoint,
        region_name=os.getenv("AWS_REGION", "us-east-1"),                 
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "test"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "test")
    )
    table_name = os.getenv("DYNAMO_TABLE_NAME", "url_mapping")
    create_table_if_not_exists(dynamo_resource)
    enable_ttl(dynamo_resource.meta.client, table_name, 'expires_at')

            