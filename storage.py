import os
import uuid

from azure.cosmos import CosmosClient
from azure.cosmos.exceptions import CosmosResourceNotFoundError
from azure.identity import DefaultAzureCredential

client = CosmosClient(url=os.environ["COSMOS_ENDPOINT"], credential=DefaultAzureCredential())
container = client.get_database_client(os.environ["COSMOS_DATABASE"]).get_container_client(os.environ["COSMOS_CONTAINER"])


def _clean(item):
    # Systemfelder von Cosmos DB (_rid, _etag, _ts ...) nicht nach außen geben
    return {k: v for k, v in item.items() if not k.startswith("_")}


def create_note(text):
    note = {"id": str(uuid.uuid4()), "text": text, "status": "pending", "wordcount": None}
    container.create_item(body=note)
    return dict(note)


def list_notes():
    return [_clean(item) for item in container.read_all_items()]


def get_note(note_id):
    try:
        return _clean(container.read_item(item=note_id, partition_key=note_id))
    except CosmosResourceNotFoundError:
        return None


def set_wordcount(note_id):
    if not note_id:
        return
    try:
        item = container.read_item(item=note_id, partition_key=note_id)
    except CosmosResourceNotFoundError:
        return
    item["wordcount"] = len(item["text"].split())
    item["status"] = "done"
    container.replace_item(item=note_id, body=item)
