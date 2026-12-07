#!/usr/bin/env python3
"""Build an Arabic-only local Hadith corpus from Jaguar16/open-hadith-data v1.1.0.
English translations are intentionally excluded because their redistribution terms
are separate from the CC0 structured-data dedication.
"""
import json, re, sys
from pathlib import Path

source = Path(sys.argv[1])
out = Path(sys.argv[2])
collections_dir = out / "collections"
collections_dir.mkdir(parents=True, exist_ok=True)

def walk_json_files(root):
    for p in root.rglob("*.json"):
        if p.is_file():
            yield p

def normalize_collection(obj, fallback):
    if not isinstance(obj, dict):
        return None
    col = obj.get("collection") or {}
    cid = str(col.get("id") or fallback).lower()
    records = []
    def add(h, book=None, chapter=None):
        if not isinstance(h, dict): return
        text = h.get("text_ar") or h.get("matn_ar") or h.get("hadeeth")
        if not text: return
        records.append({
            "number": h.get("hadith_number") or h.get("number") or "",
            "reference": h.get("reference") or h.get("in_book_reference") or "",
            "book": (book or {}).get("name_ar") or (book or {}).get("name_en") or "",
            "chapter": (chapter or {}).get("name_ar") or (chapter or {}).get("name_en") or "",
            "narrator": h.get("narrator") or "",
            "text_ar": text,
            "isnad_ar": h.get("isnad_ar") or "",
            "matn_ar": h.get("matn_ar") or text,
            "grade_ar": h.get("grade_ar") or "",
            "source_url": h.get("url_source") or ""
        })
    for book in obj.get("books") or []:
        for ch in book.get("chapters") or []:
            for h in ch.get("hadiths") or []:
                add(h, book, ch)
        for h in book.get("hadiths") or []:
            add(h, book, None)
    for h in obj.get("hadiths") or []:
        add(h)
    if not records: return None
    return {"id":cid,"name_ar":col.get("name_ar") or cid,"name_en":col.get("name_en") or cid,"records":records}

manifest=[]
seen=set()
for path in walk_json_files(source):
    try:
        obj=json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        continue
    data=normalize_collection(obj,path.stem)
    if not data or data["id"] in seen: continue
    seen.add(data["id"])
    dest=collections_dir/(data["id"]+".json")
    dest.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    manifest.append({"id":data["id"],"name_ar":data["name_ar"],"name_en":data["name_en"],"count":len(data["records"]),"file":"collections/"+dest.name})
if not manifest:
    raise SystemExit("No collection JSON files with Arabic hadith records were found; refusing to publish an empty database.")
manifest.sort(key=lambda x:x["id"])
(out/"manifest.json").write_text(json.dumps({"source":"Jaguar16/open-hadith-data v1.1.0","license":"Structured data CC0 1.0; Arabic text provenance must be checked against source editions","collections":manifest,"total_records":sum(x["count"] for x in manifest)},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("Built",len(manifest),"collections and",sum(x["count"] for x in manifest),"Arabic records")
