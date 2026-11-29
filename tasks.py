import json
import os

import boto3

_sqs = boto3.client("sqs", region_name=os.environ.get("AWS_REGION", "eu-central-1"))


def enqueue_wordcount(note_id):
    
    _sqs.send_message(QueueUrl=os.environ["QUEUE_URL"], MessageBody=json.dumps({"id": note_id}))
