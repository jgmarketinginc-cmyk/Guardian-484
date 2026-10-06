import json

from bot.leads import save_lead


def test_save_lead(tmp_path):
    p = tmp_path / "l.jsonl"
    save_lead({"name": "A"}, p)
    rec = json.loads(p.read_text())
    assert rec["name"] == "A" and "ts" in rec
