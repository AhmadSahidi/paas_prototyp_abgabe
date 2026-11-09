import uuid
 
from google.cloud import firestore
 
db = firestore.Client()
notes = db.collection("notes")
 
 
def create_note(text):
    note = {"id": str(uuid.uuid4()), "text": text, "status": "pending", "wordcount": None}
    notes.document(note["id"]).set(note)
    return dict(note)
 
 
def list_notes():
    return [doc.to_dict() for doc in notes.stream()]
 
 
def get_note(note_id):
    doc = notes.document(note_id).get()
    return doc.to_dict() if doc.exists else None
 
 
def set_wordcount(note_id):
    if not note_id:
        return
    note = get_note(note_id)
    if note:
        notes.document(note_id).update({
            "wordcount": len(note["text"].split()),
            "status": "done",
        })