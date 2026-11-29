import json
import os
 
from google.cloud import tasks_v2
 
_client = None
 
 
def _get_client():
# Der Client entsteht erst beim ersten Aufruf, so klappt der Import auch ohne Zugangsdaten
    global _client
    if _client is None:
        _client = tasks_v2.CloudTasksClient()
    return _client
 
 
def enqueue_wordcount(note_id):
    client = _get_client()
    parent = client.queue_path(os.environ["GOOGLE_CLOUD_PROJECT"],
                               os.environ["TASKS_LOCATION"],
                               os.environ["TASKS_QUEUE"])
    task = {
        "app_engine_http_request": {
            "http_method": tasks_v2.HttpMethod.POST,
            "relative_uri": "/tasks/wordcount",
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"id": note_id}).encode(),
        }
    }
    client.create_task(parent=parent, task=task)
 