import json
import os

def append_to_json(new_data, filepath, batch_id=None):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            existing_data = json.load(f)
    else:
        existing_data = {}

    if batch_id:
        existing_data[batch_id] = new_data

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(existing_data, f, indent=4)

    return existing_data