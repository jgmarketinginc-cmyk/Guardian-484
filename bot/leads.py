import json
import time
from pathlib import Path

LEADS_FILE = Path("leads.jsonl")


def save_lead(lead: dict, path: Path = LEADS_FILE) -> None:
    record = {**lead, "ts": int(time.time())}
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
