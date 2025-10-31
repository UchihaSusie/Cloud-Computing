# S3 + DynamoDB + GSI

from constructs import Construct
from aws_cdk import (
    Stack,
    RemovalPolicy,
    aws_s3 as s3,
    aws_dynamodb as dynamodb,
)

class StorageStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # S3 bucket: no hardcoded name (CDK generates a unique name)
        self.bucket = s3.Bucket(
            self,
            "TestBucket",
            auto_delete_objects=True,
            removal_policy=RemovalPolicy.DESTROY,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            enforce_ssl=True,
            event_bridge_enabled=True,
        )

        # DynamoDB table: PK bucket_name (S), SK timestamp (S)
        self.table = dynamodb.Table(
            self,
            "S3ObjectSizeHistory",
            partition_key=dynamodb.Attribute(name="bucket_name", type=dynamodb.AttributeType.STRING),
            sort_key=dynamodb.Attribute(name="timestamp", type=dynamodb.AttributeType.STRING),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            removal_policy=RemovalPolicy.DESTROY,
        )

        # GSI: bucket_name (S) + total_size (N), KEYS_ONLY projection
        self.table.add_global_secondary_index(
            index_name="SizeIndex",
            partition_key=dynamodb.Attribute(name="bucket_name", type=dynamodb.AttributeType.STRING),
            sort_key=dynamodb.Attribute(name="total_size", type=dynamodb.AttributeType.NUMBER),
            projection_type=dynamodb.ProjectionType.KEYS_ONLY,
        )