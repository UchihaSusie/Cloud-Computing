import os
import json
import boto3
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from datetime import datetime, timedelta, timezone
import matplotlib.dates as mdates
from io import BytesIO

def lambda_handler(event, context):
    dynamodb = boto3.resource('dynamodb')
    s3 = boto3.client('s3')

    bucket_name = os.environ['BUCKET_NAME']
    table_name = os.environ['TABLE_NAME']

    # Plot window in seconds
    window_seconds = 10
    recent_data = query_recent_data(dynamodb, table_name, bucket_name, window_seconds)
    max_size = query_max_size(dynamodb, table_name, bucket_name)

    generate_plot(recent_data, max_size, s3, bucket_name, window_seconds)

    return {
        'statusCode': 200,
        'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
        'body': json.dumps({'message': 'Plot generated successfully'})
    }

def query_recent_data(dynamodb, table_name, bucket_name, seconds):
    table = dynamodb.Table(table_name)
    cutoff_time = datetime.now(timezone.utc) - timedelta(seconds=seconds)
    resp = table.query(
        KeyConditionExpression='#bn = :bucket_name AND #ts >= :cutoff_time',
        ExpressionAttributeNames={'#bn': 'bucket_name', '#ts': 'timestamp'},
        ExpressionAttributeValues={':bucket_name': bucket_name, ':cutoff_time': cutoff_time.isoformat()}
    )
    return resp.get('Items', [])

def query_max_size(dynamodb, table_name, bucket_name):
    table = dynamodb.Table(table_name)
    resp = table.query(
        IndexName='SizeIndex',
        KeyConditionExpression='bucket_name = :bucket_name',
        ExpressionAttributeValues={':bucket_name': bucket_name},
        ScanIndexForward=False,
        Limit=1
    )
    if resp.get('Items'):
        return resp['Items'][0]['total_size']
    return 0

def generate_plot(data, max_size, s3_client, bucket_name, window_seconds):
    if not data:
        print(f'No data in last {window_seconds} seconds')
        return

    timestamps = [datetime.fromisoformat(item['timestamp']) for item in data]
    sizes = [item['total_size'] for item in data]

    plt.figure(figsize=(12, 6))
    plt.plot(timestamps, sizes, 'b-o', label='Bucket Size')
    plt.axhline(y=max_size, color='r', linestyle='--', label=f'Max Size: {max_size} bytes')
    # Fix x-axis to the last `window_seconds`
    now = datetime.now(timezone.utc)
    start = now - timedelta(seconds=window_seconds)
    plt.xlim(start, now)

    ax = plt.gca()
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
    plt.xlabel('Time')
    plt.ylabel('Size (bytes)')
    plt.title(f'S3 Bucket Size Over last {window_seconds} seconds')
    plt.legend()
    plt.grid(True)
    plt.xticks(rotation=45)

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