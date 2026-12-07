#!/usr/bin/env python3
"""Validate the bundled Hadith database before it is committed/published."""
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
manifest_path = root / "manifest.json"
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
collections = manifest.get("collections")
if not isinstance(collections, list) or not collections:
    raise SystemExit("Invalid manifest: collections must be a non-empty list.")

ids = set()
total = 0
total_urdu = 0
for item in collections:
    book_id = item.get("id")
    if not book_id or book_id in ids:
        raise SystemExit(f"Missing or duplicate collection id: {book_id!r}")
    ids.add(book_id)
    path = root / item["file"]
    if not path.is_file():
        raise SystemExit(f"Missing collection file: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    records = data.get("records")
    if not isinstance(records, list) or not records:
        raise SystemExit(f"{book_id}: records must be a non-empty list")
    if data.get("id") != book_id:
        raise SystemExit(f"{book_id}: collection id does not match manifest")
    required = ("number", "text_ar", "text_ur")
    urdu_count = 0
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise SystemExit(f"{book_id}: record {index} is not an object")
        missing = [key for key in required if key not in record]
        if missing:
            raise SystemExit(f"{book_id}: record {index} missing {', '.join(missing)}")
        if not (record.get("text_ar") or record.get("text_ur")):
            raise SystemExit(f"{book_id}: record {index} has no Arabic or Urdu text")
        if record.get("text_ur"):
            urdu_count += 1
    if len(records) != item.get("count"):
        raise SystemExit(f"{book_id}: manifest count {item.get('count')} != actual {len(records)}")
    if urdu_count != item.get("urdu_count"):
        raise SystemExit(f"{book_id}: manifest Urdu count {item.get('urdu_count')} != actual {urdu_count}")
    total += len(records)
    total_urdu += urdu_count
    print(f"OK {book_id}: {len(records)} records; {urdu_count} Urdu")

if total != manifest.get("total_records"):
    raise SystemExit(f"Total count mismatch: manifest {manifest.get('total_records')} != actual {total}")
if total_urdu != manifest.get("total_urdu_records"):
    raise SystemExit(f"Total Urdu mismatch: manifest {manifest.get('total_urdu_records')} != actual {total_urdu}")
print(f"VALID: {len(collections)} collections, {total} records, {total_urdu} Urdu records.")
