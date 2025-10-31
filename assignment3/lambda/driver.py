import os
import time
import json
import urllib.request
import boto3

BUCKET = os.environ['BUCKET_NAME']
PLOT_LAMBDA_NAME = os.environ.get('PLOT_LAMBDA_NAME')
PLOT_API_URL = os.environ.get('PLOT_API_URL')  # Optional: prefer API if provided

def put_object(key: str, body: str):
    boto3.client("s3").put_object(Bucket=BUCKET, Key=key, Body=body.encode("utf-8"))

def delete_object(key: str):
    boto3.client("s3").delete_object(Bucket=BUCKET, Key=key)

def call_plot_api_via_http():
    if not PLOT_API_URL:
        raise RuntimeError("PLOT_API_URL not set")
    with urllib.request.urlopen(PLOT_API_URL, timeout=30) as resp:
        return json.loads(resp.read().decode())

def call_plot_lambda_direct():
    if not PLOT_LAMBDA_NAME:
        raise RuntimeError("PLOT_LAMBDA_NAME not set")
    client = boto3.client("lambda")
    resp = client.invoke(FunctionName=PLOT_LAMBDA_NAME, InvocationType="RequestResponse")
    payload = resp.get("Payload").read().decode()
    try:
        return json.loads(payload)
    except Exception:
        return {"raw": payload}

def lambda_handler(event=None, context=None):
    # 1) Create
    put_object("assignment1.txt", "Empty Assignment 1")
    time.sleep(2)

    # 2) Update
    put_object("assignment1.txt", "Empty Assignment 2222222222")
    time.sleep(2)

    # 3) Delete
    delete_object("assignment1.txt")
    time.sleep(2)

    # 4) Create another
    put_object("assignment2.txt", "33")
    time.sleep(2)

    # 5) Trigger plotting (HTTP API preferred; fallback to direct invoke)
    try:
        if PLOT_API_URL:
            result = call_plot_api_via_http()
        else:
            result = call_plot_lambda_direct()
    except Exception as e:
        result = {"error": str(e)}

    return {"statusCode": 200, "body": json.dumps({"message": "driver done", "plot_result": result})}