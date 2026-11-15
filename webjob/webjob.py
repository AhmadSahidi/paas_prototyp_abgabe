import glob
import os
import sys
import time
import urllib.request

# Falls die Pakete der App nicht direkt sichtbar sind: virtuelle Umgebung der App anhängen
try:
    from azure.identity import DefaultAzureCredential
    from azure.storage.queue import QueueClient
except ModuleNotFoundError:
    for site in glob.glob("/home/site/wwwroot/antenv/lib/python*/site-packages") + \
                glob.glob("/tmp/*/antenv/lib/python*/site-packages"):
        sys.path.append(site)
    from azure.identity import DefaultAzureCredential
    from azure.storage.queue import QueueClient

ZIEL = "https://" + os.environ["WEBSITE_HOSTNAME"] + "/tasks/wordcount"

queue = QueueClient(account_url=os.environ["QUEUE_ACCOUNT_URL"],
                    queue_name=os.environ["QUEUE_NAME"],
                    credential=DefaultAzureCredential())

print("WebJob gestartet, Ziel:", ZIEL, flush=True)

while True:
    leer = True
    try:
        for msg in queue.receive_messages(messages_per_page=5, visibility_timeout=60):
            leer = False
            anfrage = urllib.request.Request(ZIEL, data=msg.content.encode(),
                                             headers={"Content-Type": "application/json"},
                                             method="POST")
            try:
                with urllib.request.urlopen(anfrage, timeout=30) as antwort:
                    status = antwort.status
            except urllib.error.HTTPError as fehler:
                status = fehler.code
            if 200 <= status < 300:
                queue.delete_message(msg)
                print("zugestellt und gelöscht:", msg.id, status, flush=True)
            else:
                print("nicht gelöscht:", msg.id, status, flush=True)
    except Exception as fehler:
        print("Fehler:", fehler, flush=True)
    if leer:
        time.sleep(5)