"""One-way copy: offline SQLite clients -> server. Nothing is deleted or overwritten."""
from api_client import FIELDS

def upload(local, server):
    sent = 0
    for client_id, name, phone in local.search():
        match = next((i for i, n, p in server.search() if (n, p) == (name, phone)), None)
        have = [d for _, d in server.history(match)] if match is not None else []
        for _, data in reversed(local.history(client_id)):  # oldest first
            wanted = {k: data[k] for k in FIELDS if k in data}
            if len(wanted) == len(FIELDS) and wanted not in have:
                server.save(name, phone, data)
                have.append(wanted)
                sent += 1
    return sent
