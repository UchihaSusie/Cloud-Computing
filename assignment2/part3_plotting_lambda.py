import json
import boto3
import matplotlib
matplotlib.use('Agg') 
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from io import BytesIO

def lambda_handler(event, context):
    dynamodb = boto3.resource('dynamodb')
    s3 = boto3.client('s3')
    
    bucket_name = 'test-bucket-uchihasusie'
    table_name = 'S3-object-size-history'
    
    # Query data from the last 10 seconds
    recent_data = query_recent_data(dynamodb, table_name, bucket_name, 10)
    
    # Query historical maximum size
    max_size = query_max_size(dynamodb, table_name, bucket_name)
    
    # Generate plot
    generate_plot(recent_data, max_size, s3, bucket_name)
    
    return {
        'statusCode': 200,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*'
        },
        'body': json.dumps({
            'message': 'Plot generated successfully'
        })
    }

def query_recent_data(dynamodb, table_name, bucket_name, seconds):
    table = dynamodb.Table(table_name)
    cutoff_time = datetime.utcnow() - timedelta(seconds=seconds)
    
    response = table.query(
        KeyConditionExpression='#bn = :bucket_name AND #ts >= :cutoff_time',
        ExpressionAttributeNames={
            '#bn': 'bucket_name',
            '#ts': 'timestamp'
        },
        ExpressionAttributeValues={
            ':bucket_name': bucket_name,
            ':cutoff_time': cutoff_time.isoformat()
        }
    )
    
    return response['Items']

def query_max_size(dynamodb, table_name, bucket_name):
    table = dynamodb.Table(table_name)
    
    response = table.query(
        IndexName='SizeIndex',
        KeyConditionExpression='bucket_name = :bucket_name',
        ExpressionAttributeValues={
            ':bucket_name': bucket_name
        },
        ScanIndexForward=False,  
        Limit=1  
    )
    
    if response['Items']:
        return response['Items'][0]['total_size']  # Get directly from the GSI
    return 0

def generate_plot(data, max_size, s3_client, bucket_name):
    if not data:
        print('No data in last 10 seconds')
        return
    
    # Prepare data
    timestamps = [datetime.fromisoformat(item['timestamp']) for item in data]
    sizes = [item['total_size'] for item in data]
    
    # Create plot
    plt.figure(figsize=(12, 6))
    plt.plot(timestamps, sizes, 'b-o', label='Bucket Size')
    plt.axhline(y=max_size, color='r', linestyle='--', label=f'Max Size: {max_size} bytes')
    
    plt.xlabel('Time')
    plt.ylabel('Size (bytes)')
    plt.title('S3 Bucket Size Over last 10 seconds Time')
    plt.legend()
    plt.grid(True)
    plt.xticks(rotation=45)
    
    # Save to S3
    buffer = BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight')
    buffer.seek(0)
    
    s3_client.put_object(
        Bucket=bucket_name,
        Key='plot',
        Body=buffer.getvalue(),
        ContentType='image/png'
    )
    
    plt.close()
