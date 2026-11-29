import json
import os

import boto3

_sqs = boto3.client("sqs", region_name=os.environ.get("AWS_REGION", "eu-central-1"))


def enqueue_wordcount(note_id):
    # Der Worker von Elastic Beanstalk holt die Nachricht und ruft /tasks/wordcount auf
    _sqs.send_message(QueueUrl=os.environ["QUEUE_URL"], MessageBody=json.dumps({"id": note_id}))
