import boto3
import json
from datetime import datetime

def create_s3_bucket():
    s3 = boto3.client('s3')
    s3.create_bucket(Bucket="test-bucket-uchihasusie")

def create_dynamodb_table():
    dynamodb = boto3.resource('dynamodb')
    table_name = 'S3-object-size-history'
    
    table = dynamodb.create_table(
        TableName=table_name,
        KeySchema=[
            {
                'AttributeName': 'bucket_name',
                'KeyType': 'HASH'
            },
            {
                'AttributeName': 'timestamp',
                'KeyType': 'RANGE'
            }
        ],
        AttributeDefinitions=[
            {
                'AttributeName': 'bucket_name',
                'AttributeType': 'S'
            },
            {
                'AttributeName': 'timestamp',
                'AttributeType': 'S'
            },
            {
                'AttributeName': 'total_size',
                'AttributeType': 'N'
            }
        ],
        GlobalSecondaryIndexes=[
            {
                'IndexName': 'SizeIndex',
                'KeySchema': [
                    {
                        'AttributeName': 'bucket_name',
                        'KeyType': 'HASH'
                    },
                    {
                        'AttributeName': 'total_size',
                        'KeyType': 'RANGE'
                    }
                ],
                'Projection': {
                    'ProjectionType': 'KEYS_ONLY'  
                }
            }
        ],
        BillingMode='PAY_PER_REQUEST' 
    )
    
    return table

if __name__ == "__main__":
    create_s3_bucket()
    create_dynamodb_table()