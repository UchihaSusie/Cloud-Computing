"""
3. Create an IAM user (name is up to you)
"""

import boto3
import json

iam_client = boto3.client('iam')
iam_client.create_user(UserName='susie')

resp = iam_client.create_access_key(UserName='susie')
creds = {
    "AccessKeyId": resp['AccessKey']['AccessKeyId'],
    "SecretAccessKey": resp['AccessKey']['SecretAccessKey'],
}

iam_client.attach_user_policy(
    UserName='susie',
    PolicyArn='arn:aws:iam::aws:policy/PowerUserAccess'
)

with open('/Users/CS/Neu/25Fall/6620/projects/assignment1/constants.json', 'w') as f:
    json.dump(creds, f)


