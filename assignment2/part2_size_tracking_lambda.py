import json
import boto3
from datetime import datetime

def lambda_handler(event, context):
    s3 = boto3.client('s3')
    dynamodb = boto3.resource('dynamodb')
    
    bucket_name = 'test-bucket-uchihasusie'
    table_name = 'S3-object-size-history'
    
    # calculate bucket total size
    total_size, object_count = calculate_bucket_size(s3, bucket_name)
    
    # store to DynamoDB
    table = dynamodb.Table(table_name)
    timestamp = datetime.utcnow().isoformat()
    
    table.put_item(
        Item={
            'bucket_name': bucket_name,
            'timestamp': timestamp,
            'total_size': total_size,
            'object_count': object_count
        }
    )
    
    print(f"Stored: bucket={bucket_name}, size={total_size}, count={object_count}")
    
    
    return {
        'statusCode': 200,
        'body': json.dumps({
            'bucket': bucket_name,
            'total_size': total_size,
            'object_count': object_count
        })
    }

def calculate_bucket_size(s3_client, bucket_name):
    total_size = 0
    object_count = 0
    
    paginator = s3_client.get_paginator('list_objects_v2')
    for page in paginator.paginate(Bucket=bucket_name):
        if 'Contents' in page:
            for obj in page['Contents']:
                total_size += obj['Size']
                object_count += 1
    
    return total_size, object_count
