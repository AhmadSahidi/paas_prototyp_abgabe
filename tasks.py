import storage

def enqueue_wordcount(note_id):
    # lokal direkt ausfuehren, spaeter Cloud Tasks (GCP), SQS (AWS), Queue Storage (Azure)
    storage.set_wordcount(note_id)