import json, sqlite3
from database import DEFAULT

class PatternStore:
    def __init__(self, path=DEFAULT):
        self.db = sqlite3.connect(path)
        with self.db:
            self.db.execute("CREATE TABLE IF NOT EXISTS saved_patterns (name TEXT PRIMARY KEY, data TEXT NOT NULL)")

    def save(self, name, style, measurements, pieces):
        data = json.dumps({"style": style, "measurements": measurements, "pieces": pieces})
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO saved_patterns VALUES (?, ?)", (name, data))

    def names(self):
        return [row[0] for row in self.db.execute("SELECT name FROM saved_patterns ORDER BY name")]

    def load(self, name):
        row = self.db.execute("SELECT data FROM saved_patterns WHERE name=?", (name,)).fetchone()
        return json.loads(row[0])
