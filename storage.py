import uuid

_notes = {}

def create_note(text):
    note = {"id": str(uuid.uuid4()), "text": text, "status": "pending", "wordcount": None}
    _notes[note["id"]] = note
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