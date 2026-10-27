from flask import Flask, jsonify, request
import storage, tasks

app = Flask(__name__)

@app.post("/notes")
def create_note():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()
    if not text:
        return jsonify({"error": "text required"}), 400
    note = storage.create_note(text)
    tasks.enqueue_wordcount(note["id"])
    return jsonify(note), 201

@app.get("/notes")
def list_notes():
    return jsonify(storage.list_notes())

@app.get("/notes/<note_id>")
def get_note(note_id):
    note = storage.get_note(note_id)
    if note is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(note)

@app.post("/tasks/wordcount")
def run_wordcount():
    data = request.get_json(silent=True) or {}
    storage.set_wordcount(data.get("id"))
    return "", 204