import json, os
from google.cloud import tasks_v2

client = tasks_v2.CloudTasksClient()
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