import os, time
import requests

BASE = os.environ.get("BASE_URL", "http://localhost:5000").rstrip("/")

def test_create_and_get():
    r = requests.post(f"{BASE}/notes", json={"text": "eins zwei drei"}, timeout=30)
    assert r.status_code == 201
    note_id = r.json()["id"]
    g = requests.get(f"{BASE}/notes/{note_id}", timeout=30)
    assert g.status_code == 200
    assert g.json()["text"] == "eins zwei drei"

def test_list_contains_note():
    note_id = requests.post(f"{BASE}/notes", json={"text": "liste"}, timeout=30).json()["id"]
    ids = [n["id"] for n in requests.get(f"{BASE}/notes", timeout=30).json()]
    assert note_id in ids

def test_not_found():
    assert requests.get(f"{BASE}/notes/gibt-es-nicht", timeout=30).status_code == 404

def test_missing_text():
    assert requests.post(f"{BASE}/notes", json={}, timeout=30).status_code == 400

def test_text_too_long():
    # setzt die Standardgrenze von 1000 Zeichen voraus (MAX_TEXT_LENGTH)
    assert requests.post(f"{BASE}/notes", json={"text": "x" * 1001}, timeout=30).status_code == 400

def test_wordcount_task():
    note_id = requests.post(f"{BASE}/notes", json={"text": "a b c d"}, timeout=30).json()["id"]
    for _ in range(20):
        note = requests.get(f"{BASE}/notes/{note_id}", timeout=30).json()
        if note["status"] == "done":
            assert note["wordcount"] == 4
            return
        time.sleep(1)
    assert False, "Task wurde nicht abgeschlossen"