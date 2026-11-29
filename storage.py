import os
import uuid
from decimal import Decimal

import boto3

_table = boto3.resource(
    "dynamodb", region_name=os.environ.get("AWS_REGION", "eu-central-1")
).Table(os.environ.get("TABLE_NAME", "notes"))


def _to_note(item):
    # DynamoDB gibt Zahlen als Decimal zurück, hier werden sie zu int
    note = dict(item)
    if isinstance(note.get("wordcount"), Decimal):
        note["wordcount"] = int(note["wordcount"])
    return note


def create_note(text):
    note = {"id": str(uuid.uuid4()), "text": text, "status": "pending", "wordcount": None}
    _table.put_item(Item=note)
    return dict(note)


def list_notes():
    items, kwargs = [], {}
    while True:
        page = _table.scan(**kwargs)
        items.extend(page.get("Items", []))
        if "LastEvaluatedKey" not in page:
            return [_to_note(i) for i in items]
        kwargs["ExclusiveStartKey"] = page["LastEvaluatedKey"]


def get_note(note_id):
    item = _table.get_item(Key={"id": note_id}).get("Item")
    return _to_note(item) if item else None


def set_wordcount(note_id):
    if not note_id:
        return
    item = _table.get_item(Key={"id": note_id}).get("Item")
    if item:
        _table.update_item(
            Key={"id": note_id},
            UpdateExpression="SET wordcount = :w, #s = :s",
            ExpressionAttributeNames={"#s": "status"},  # status ist in DynamoDB ein reserviertes Wort
            ExpressionAttributeValues={":w": len(item["text"].split()), ":s": "done"},
        )
