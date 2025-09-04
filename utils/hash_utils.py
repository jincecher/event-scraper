import hashlib

def compute_event_hash(name, date, location):
    hash_input = f"{name}|{date}|{location}".lower().strip()
    return hashlib.sha256(hash_input.encode("utf-8")).hexdigest()
