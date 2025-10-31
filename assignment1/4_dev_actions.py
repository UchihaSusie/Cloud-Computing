"""
4. Use the created user to assume the `Dev` role and create the following buckets and objects

 - 4.1. A bucket with a unique name (up to you what you want to call it)
 - 4.2. Create object `assignment1.txt` in the bucket, by uploading a txt file whose content is a string `Empty Assignment 1`
 - 4.3. Create object `assignment2.txt` in the bucket, by uploading another txt file whose content is `Empty Assignment 2`
 - 4.4. Create object `recording1.jpg` in the bucket, by uploading a small pic (your pick).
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

s3_client.create_bucket(Bucket=BUCKET_NAME)
s3_client.put_object(Bucket=BUCKET_NAME, Key='assignment1.txt', Body='Empty Assignment 1')
s3_client.put_object(Bucket=BUCKET_NAME, Key='assignment2.txt', Body='Empty Assignment 2')

img_path = '/Users/CS/Neu/25Fall/6620/projects/assignment1/IMG.png'
s3_client.upload_file(Filename=img_path, Bucket=BUCKET_NAME, Key='recording1.jpg', ExtraArgs={'ContentType': 'image/png'})