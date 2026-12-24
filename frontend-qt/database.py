import json, sqlite3
from pathlib import Path

DEFAULT = Path.home() / "sewcad.db"  # outside the project, so client data is not committed to Git

class Database:
    def __init__(self, path=DEFAULT):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS clients (
                client_id INTEGER PRIMARY KEY, full_name TEXT NOT NULL,
                phone TEXT NOT NULL DEFAULT '', UNIQUE(full_name, phone));
            CREATE TABLE IF NOT EXISTS measurement_profiles (
                profile_id INTEGER PRIMARY KEY, client_id INTEGER REFERENCES clients(client_id),
                data TEXT NOT NULL, created_at TEXT DEFAULT (datetime('now','localtime')));
        """)

    def save(self, name, phone, measurements):
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO clients (full_name, phone) VALUES (?, ?)", (name, phone))
            client_id = self.db.execute("SELECT client_id FROM clients WHERE full_name=? AND phone=?",
                                        (name, phone)).fetchone()[0]
            self.db.execute("INSERT INTO measurement_profiles (client_id, data) VALUES (?, ?)",
                            (client_id, json.dumps(measurements)))
        return client_id

    def search(self, text=""):
        like = f"%{text}%"
        return self.db.execute("SELECT client_id, full_name, phone FROM clients "
                               "WHERE full_name LIKE ? OR phone LIKE ? ORDER BY full_name", (like, like)).fetchall()

    def history(self, client_id):
        rows = self.db.execute("SELECT created_at, data FROM measurement_profiles WHERE client_id=? "
                               "ORDER BY profile_id DESC", (client_id,))
        return [(date, json.loads(data)) for date, data in rows]

    def update(self, client_id, name, phone):
        with self.db:
            self.db.execute("UPDATE clients SET full_name=?, phone=? WHERE client_id=?", (name, phone, client_id))

    def delete(self, client_id):
        with self.db:
            self.db.execute("DELETE FROM measurement_profiles WHERE client_id=?", (client_id,))
            self.db.execute("DELETE FROM clients WHERE client_id=?", (client_id,))
