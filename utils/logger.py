import os
import json
from datetime import datetime

def log_batch(batch_id: str, raw_path: str, cleaned_path: str,meta_path: str,masked_path: str,blob_url: str,blob_name: str, record_count: int, status: str, log_path: str):

    log_entry = {
        "batch_id": batch_id,
        "timestamp": datetime.utcnow().isoformat(),
        "raw_file": raw_path,
        "cleaned_file": cleaned_path,
        "metadata_file": meta_path,
        "masked_file": masked_path,
        "blob_url": blob_url,
        "blob_name": blob_name,
        "records": record_count,
        "status": status
    }

    os.makedirs(os.path.dirname(log_path), exist_ok=True)

    if os.path.exists(log_path):
        with open(log_path, "r+", encoding="utf-8") as f:
            try:
                logs = json.load(f)
            except json.JSONDecodeError:
                logs = []
            logs.append(log_entry)
            f.seek(0)
            json.dump(logs, f, indent=4)
    else:
        with open(log_path, "w", encoding="utf-8") as f:
            json.dump([log_entry], f, indent=4)
