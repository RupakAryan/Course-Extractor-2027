"""Private storage for user-authorized exports; no shared restricted cache."""
import sqlite3
import hashlib
from pathlib import Path

class ExportVault:
    def __init__(self, path):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS exports (owner INTEGER NOT NULL, course TEXT NOT NULL, digest TEXT NOT NULL, body TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(owner, course, digest))")

    def save(self, owner, course, body):
        if not isinstance(body, str) or not body.strip():
            raise ValueError("EMPTY_RESPONSE")
        if not course.strip():
            raise ValueError("Missing course identifier")
        digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT OR IGNORE INTO exports(owner, course, digest, body) VALUES (?, ?, ?, ?)", (int(owner), course, digest, body))
        return digest

    def history(self, owner):
        with sqlite3.connect(self.path) as db:
            return db.execute("SELECT course, digest, created FROM exports WHERE owner=? ORDER BY created DESC", (int(owner),)).fetchall()

    def retrieve(self, owner, course, digest):
        with sqlite3.connect(self.path) as db:
            row = db.execute("SELECT body FROM exports WHERE owner=? AND course=? AND digest=?", (int(owner), course, digest)).fetchone()
        return row[0] if row else None

def message_chunks(text, limit=3500):
    if not 1 <= limit <= 3500:
        raise ValueError("Invalid chunk limit")
    return [text[i:i+limit] for i in range(0, len(text), limit)]

def classify_http_status(status):
    return {401:"TOKEN_EXPIRED_OR_INVALID",403:"ACCESS_DENIED",404:"NOT_FOUND",429:"RATE_LIMIT"}.get(status, "SERVER_ERROR" if status >= 500 else "HTTP_ERROR")
