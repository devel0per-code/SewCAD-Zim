"""Same methods as Database, but through the Java API."""
import json
from urllib.request import Request, urlopen

FIELDS = ("bust", "waist", "hip", "shoulder", "neck", "back_length", "arm_length", "inseam")

class ApiClient:
    def __init__(self, url):
        self.url = url.rstrip("/") + "/api"

    def call(self, method, path, body=None):
        data = None if body is None else json.dumps(body).encode()
        request = Request(self.url + path, data, {"Content-Type": "application/json"}, method=method)
        with urlopen(request, timeout=10) as response:
            text = response.read()
        return json.loads(text) if text else None

    def search(self, text=""):
        text = text.lower()
        rows = [(c["client_id"], c["full_name"], c["phone"] or "") for c in self.call("GET", "/clients")]
        return sorted((r for r in rows if text in r[1].lower() or text in r[2]), key=lambda r: r[1].lower())

    def save(self, name, phone, measurements):
        client_id = next((i for i, n, p in self.search() if (n, p) == (name, phone)), None)
        if client_id is None:
            client_id = self.call("POST", "/clients", {"full_name": name, "phone": phone})["client_id"]
        self.call("POST", f"/clients/{client_id}/measurements",
                  {k: measurements[k] for k in FIELDS})
        return client_id

    def history(self, client_id):
        return [((r["created_at"] or "")[:19].replace("T", " "),
                 {k: r[k] for k in FIELDS if r[k] is not None})
                for r in self.call("GET", f"/clients/{client_id}/measurements")]

    def update(self, client_id, name, phone):
        self.call("PUT", f"/clients/{client_id}", {"full_name": name, "phone": phone})

    def delete(self, client_id):
        self.call("DELETE", f"/clients/{client_id}")

    def generate(self, style, measurements):
        return self.call("POST", f"/patterns/generate?style={style}", measurements)["pieces"]
