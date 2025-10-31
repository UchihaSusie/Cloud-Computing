import boto3, time, json, urllib.request

BUCKET = 'test-bucket-uchihasusie'
API_URL ="https://eb4oypfsu9.execute-api.us-east-1.amazonaws.com/prod/"

def put_object(key: str, body: str):
    boto3.client("s3").put_object(Bucket=BUCKET, Key=key, Body=body.encode("utf-8"))

def delete_object(key: str):
    boto3.client("s3").delete_object(Bucket=BUCKET, Key=key)

def call_plot_api():
    with urllib.request.urlopen(API_URL, timeout=30) as resp:
        return json.loads(resp.read().decode())

def lambda_handler():
    # 1) Create assignment1.txt
    put_object("assignment1.txt", "Empty Assignment 1")
    time.sleep(3)

    # 2) Update assignment1.txt
    put_object("assignment1.txt", "Empty Assignment 2222222222")
    time.sleep(3)

    # 3) Delete assignment1.txt
    delete_object("assignment1.txt")
    time.sleep(3)

    # 4) Create assignment2.txt
    put_object("assignment2.txt", "33")
    time.sleep(3)

    # 5) Call plotting API
    result = call_plot_api()

    return {
        "statusCode": 200,
        "body": json.dumps({"message": "driver done", "plot_api_result": result})
    }

lambda_handler()