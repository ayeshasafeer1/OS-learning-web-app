"""Replays every samples/*_input.json through the app and compares with *_output.json.

Usage (from the repo root):   python samples/run_samples.py      or      make samples
Input files hold the exact JSON that the web page sends; output files hold the exact reply.
"""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / "src"))
from app import app  # noqa: E402

client = app.test_client()
failed = 0
for infile in sorted(Path(__file__).parent.glob("*_input.json")):
    route = "/api/banker" if infile.name.startswith("banker") else "/api/cpu"
    reply = client.post(route, json=json.loads(infile.read_text(encoding="utf-8"))).get_json()
    expected = json.loads(infile.with_name(infile.name.replace("_input", "_output")).read_text(encoding="utf-8"))
    ok = reply == expected
    failed += not ok
    print(("PASS " if ok else "FAIL ") + infile.name)
print("All samples match." if not failed else f"{failed} sample(s) differ.")
sys.exit(1 if failed else 0)
