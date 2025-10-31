"""
2. Attach IAM policies to the roles so that `Dev` has full access to S3, while `User` can only list/get S3 buckets and objects
"""

import boto3

iam_client = boto3.client('iam')

# AmazonS3FullAccess: full access to S3
# AmazonS3ReadOnlyAccess: only list/get S3 buckets and objects

iam_client.attach_role_policy(
    RoleName='Dev',
    PolicyArn='arn:aws:iam::aws:policy/AmazonS3FullAccess'
)

iam_client.attach_role_policy(
    RoleName='User',
    PolicyArn='arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess'
)