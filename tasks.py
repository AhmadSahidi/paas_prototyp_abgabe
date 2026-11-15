import json
import os

from azure.identity import DefaultAzureCredential
from azure.storage.queue import QueueServiceClient

_client = None


def _get_client():
    # erst beim ersten Aufruf anlegen, damit der Import auch lokal ohne Zugangsdaten klappt
    global _client
    if _client is None:
        _client = QueueServiceClient(account_url=os.environ["QUEUE_ACCOUNT_URL"],
                                     credential=DefaultAzureCredential())
    return _client


def enqueue_wordcount(note_id):
    client = _get_client()
    queue_client = client.get_queue_client(os.environ["QUEUE_NAME"])
    queue_client.send_message(json.dumps({"id": note_id}))