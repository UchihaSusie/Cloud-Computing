"""

5. Quit the `Dev` role and now assume the `User` role, and do the following

-  Find all the objects whose key has the prefix `assignment` and compute the total size of those objects.
 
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
    RoleArn=f'arn:aws:iam::{ACCOUNT_ID}:role/User',
    RoleSessionName='susie-user-session'
)

s3_client = boto3.client('s3',
    aws_access_key_id=assume_response['Credentials']['AccessKeyId'],
    aws_secret_access_key=assume_response['Credentials']['SecretAccessKey'],
    aws_session_token=assume_response['Credentials']['SessionToken']
)


resp = s3_client.list_objects_v2(Bucket= BUCKET_NAME, Prefix='assignment')
objects = resp.get('Contents', [])
total_size = 0

for obj in objects:
    print(f"Matched objects: {obj['Key']}")
    total_size += obj['Size']

print(f"Total size (bytes) for prefix assignment': {total_size}")


