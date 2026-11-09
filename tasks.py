import storage

def enqueue_wordcount(note_id):
    
    storage.set_wordcount(note_id)