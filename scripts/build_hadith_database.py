#!/usr/bin/env python3
"""Build local Arabic + Urdu Hadith editions from fawazahmed0/hadith-api.

Only Arabic and Urdu editions are imported. English translations are deliberately
excluded. Urdu translator attribution is not supplied by the upstream editions.
"""
import json, sys, urllib.request
from pathlib import Path

OUT = Path(sys.argv[1])
BASE = "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/"
BOOKS = {
    "bukhari": "صحیح البخاری",
    "muslim": "صحیح مسلم",
    "abudawud": "سنن ابی داؤد",
    "tirmidhi": "جامع الترمذی",
    "nasai": "سنن نسائی",
    "ibnmajah": "سنن ابن ماجہ",
    "malik": "موطا امام مالک",
}

def fetch(code):
    req = urllib.request.Request(BASE + code + ".json", headers={"User-Agent":"Noor-e-Islam-Hadith-Importer/1.0"})
    with urllib.request.urlopen(req, timeout=90) as response:
        return json.loads(response.read().decode("utf-8"))

def main():
    outdir = OUT / "collections"
    outdir.mkdir(parents=True, exist_ok=True)
    manifest=[]
    try:
        previous=json.loads((OUT/"manifest.json").read_text(encoding="utf-8"))
        pending_review=previous.get("pending_review", [])
    except (OSError, json.JSONDecodeError):
        pending_review=[]
    for book_id, name_ar in BOOKS.items():
        ar=fetch("ara-"+book_id)
        ur=fetch("urd-"+book_id)
        ur_map={str(x.get("hadithnumber")):x for x in ur.get("hadiths",[]) if x.get("hadithnumber") is not None}
        records=[]
        for h in ar.get("hadiths",[]):
            number=h.get("hadithnumber")
            u=ur_map.get(str(number),{})
            ar_text=h.get("text","")
            ur_text=u.get("text","")
            if not ar_text and not ur_text:
                continue
            ref=h.get("reference") or u.get("reference") or {}
            records.append({
                "number":number or "",
                "arabic_number":h.get("arabicnumber") or "",
                "reference": "Book "+str(ref.get("book",""))+", Hadith "+str(ref.get("hadith","")) if ref else "",
                "book":(ar.get("metadata",{}).get("name") or book_id),
                "chapter":ar.get("metadata",{}).get("sections",{}).get(str(ref.get("book","")),"") if ref else "",
                "text_ar":ar_text,
                "text_ur":ur_text,
                "translation_author":"نامعلوم (اپ اسٹریم ڈیٹا میں درج نہیں)",
                "source_url":"https://sunnah.com/"+book_id+"/"+str(number) if number else ""
            })
        dest=outdir/(book_id+".json")
        dest.write_text(json.dumps({"id":book_id,"name_ar":name_ar,"name_en":ar.get("metadata",{}).get("name",book_id),"records":records},ensure_ascii=False,separators=(",",":")),encoding="utf-8")
        ur_count=sum(1 for x in records if x["text_ur"])
        manifest.append({"id":book_id,"name_ar":name_ar,"name_en":ar.get("metadata",{}).get("name",book_id),"count":len(records),"urdu_count":ur_count,"file":"collections/"+dest.name})
        print(book_id, len(records), "records;", ur_count, "Urdu translations")
    total=sum(x["count"] for x in manifest)
    urdu=sum(x["urdu_count"] for x in manifest)
    if not total: raise SystemExit("No hadith records downloaded; refusing to publish empty database.")
    (OUT/"manifest.json").write_text(json.dumps({
        "source":"fawazahmed0/hadith-api (edition data, branch 1)",
        "license":"Upstream repository declares Unlicense/public-domain dedication; translation provenance and translator names are not fully documented.",
        "collections":manifest,"total_records":total,"total_urdu_records":urdu,"pending_review":pending_review,
        "not_available":["Musnad Ahmad","Sunan al-Darimi"],
        "notice":"Urdu translations are included where the upstream source supplies them. Translator attribution is unknown in upstream metadata; verify against printed editions. Not a substitute for scholarly verification."
    },ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":
    main()
