import uuid
 
from google.cloud import datastore
 
client = datastore.Client()
KIND = "Note"
 
 
def create_note(text):
    note = {"id": str(uuid.uuid4()), "text": text, "status": "pending", "wordcount": None}
    # "text" nicht indexieren: indexierte Texte sind in Datastore auf 1500 Byte begrenzt
    entity = datastore.Entity(key=client.key(KIND, note["id"]), exclude_from_indexes=("text",))
    entity.update(note)
    client.put(entity)
    return dict(note)
 
 
def list_notes():
    return [dict(entity) for entity in client.query(kind=KIND).fetch()]
 
 
def get_note(note_id):
    entity = client.get(client.key(KIND, note_id))
    return dict(entity) if entity else None
 
 
def set_wordcount(note_id):
    if not note_id:
        return
    entity = client.get(client.key(KIND, note_id))
    if entity:
        entity["wordcount"] = len(entity["text"].split())
        entity["status"] = "done"
        client.put(entity)