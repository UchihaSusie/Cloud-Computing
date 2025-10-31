"""
1. Create two IAM roles. One is called `Dev` and the other `User`
"""

import boto3
import json

sts_client = boto3.client('sts')
account_id = sts_client.get_caller_identity()['Account']

trust_policy = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {
                "AWS": f"arn:aws:iam::{account_id}:root"
            },
            "Action": "sts:AssumeRole"
        }
    ]
}

iam_client = boto3.client('iam')

iam_client.create_role(
    RoleName='Dev',
    AssumeRolePolicyDocument=json.dumps(trust_policy)
)

iam_client.create_role(
    RoleName='User',
    AssumeRolePolicyDocument=json.dumps(trust_policy)
)

