"""

6. Quit the `User` role and now assume the `Dev` role, then delete the all the objects and the bucket.

"""

import boto3
import json

with open('/Users/CS/Neu/25Fall/6620/projects/assignment1/constants.json') as f:
    creds = json.load(f)

susie_sts = boto3.client('sts',
    aws_access_key_id=creds['AccessKeyId'],
    aws_secret_access_key=creds['SecretAccessKey']
)

ACCOUNT_ID = susie_sts.get_caller_identity()['Account']

BUCKET_NAME = 'uchihasusie' 

assume_response = susie_sts.assume_role(
    RoleArn=f'arn:aws:iam::{ACCOUNT_ID}:role/Dev',
    RoleSessionName='susie-dev-session'
)


s3_client = boto3.client('s3',
    aws_access_key_id=assume_response['Credentials']['AccessKeyId'],
    aws_secret_access_key=assume_response['Credentials']['SecretAccessKey'],
    aws_session_token=assume_response['Credentials']['SessionToken']
)


resp = s3_client.list_objects_v2(Bucket=BUCKET_NAME)
objects = resp.get('Contents', [])

for obj in objects:
    s3_client.delete_object(Bucket=BUCKET_NAME, Key=obj['Key'])

s3_client.delete_bucket(Bucket=BUCKET_NAME)