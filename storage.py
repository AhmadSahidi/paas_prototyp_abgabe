import uuid
from google.cloud import firestore
db = firestore.Client()
notes = db.collection("notes")

notes.document(note_id).set(note)        # anlegen
doc = notes.document(note_id).get()      # lesen
doc.exists, doc.to_dict()                # gibt es das Dokument? Inhalt als dict
[d.to_dict() for d in notes.stream()]    # alle lesen
notes.document(note_id).update({...})    # Felder ändern


def create_note(text):
    note = {"id": str(uuid.uuid4()), "text": text, "status": "pending", "wordcount": None}
    notes.document(note["id"]).set(note)
    return dict(note)

def list_notes():
    return list(_notes.values())

def get_note(note_id):
    return _notes.get(note_id)

def set_wordcount(note_id):
    note = _notes.get(note_id)
    if note:
        note["wordcount"] = len(note["text"].split())
        note["status"] = "done"