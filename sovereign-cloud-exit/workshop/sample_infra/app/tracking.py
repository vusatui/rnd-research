"""Tracking events. Written straight against DynamoDB and SQS: the data model (hash/range keys, streams) and the queue API leak into business code."""
import json
import time

import boto3

ddb = boto3.client("dynamodb")
sqs = boto3.client("sqs")
sns = boto3.client("sns")
QUEUE_URL = "https://sqs.eu-central-1.amazonaws.com/111122223333/label-jobs"
TOPIC_ARN = "arn:aws:sns:eu-central-1:111122223333:delivery-updates"


def record_event(parcel_id: str, status: str) -> None:
    ddb.put_item(TableName="tracking-events",
                 Item={"parcel_id": {"S": parcel_id}, "ts": {"N": str(int(time.time() * 1000))}, "status": {"S": status}})
    if status == "label_needed":
        sqs.send_message(QueueUrl=QUEUE_URL, MessageBody=json.dumps({"parcel_id": parcel_id}))
    if status == "delivered":
        sns.publish(TopicArn=TOPIC_ARN, Message=json.dumps({"parcel_id": parcel_id, "status": status}))
