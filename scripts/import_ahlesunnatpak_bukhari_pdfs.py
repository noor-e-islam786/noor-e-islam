#!/usr/bin/env python3
"""Download and extract the six AhleSunnatPak Urdu Sahih Bukhari PDF volumes.

This preserves page-level source text and provenance. It deliberately does not
pretend page OCR is hadith-level structured data; a later alignment/QA pass is
required before merging into the canonical collection JSON.
"""
import json, os, re, sys, time, urllib.request
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "data/hadith")
CATALOG = ROOT / "ahlesunnatpak-catalog.json"
OUTPUT = ROOT / "ahlesunnatpak-bukhari-pages.jsonl"
META = ROOT / "ahlesunnatpak-bukhari-extraction.json"
TMP = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "ahlesunnatpak-pdfs"
UA = "Noor-e-Islam/1.0 (authorized Urdu Hadith archive; contact project maintainer)"

def download(url, target):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    last = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=180) as r, target.open("wb") as f:
                if r.status != 200:
                    raise RuntimeError(f"HTTP {r.status}")
                while True:
                    block = r.read(1024 * 1024)
                    if not block: break
                    f.write(block)
            if target.stat().st_size < 1024 or target.read_bytes()[:5] != b"%PDF-":
                raise RuntimeError("Response is not a valid PDF")
            return
        except Exception as e:
            last = e
            target.unlink(missing_ok=True)
            if attempt < 3: time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"Download failed for {url}: {last}")

def clean(s):
    s = (s or "").replace("\x00", "")
    return re.sub(r"[ \t]+", " ", s).strip()

def main():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    volumes = [v for v in catalog.get("volumes", []) if v.get("collection") == "bukhari" and v.get("language") == "ur"]
    if len(volumes) != 6:
        raise SystemExit(f"Expected 6 Urdu Bukhari volumes, found {len(volumes)}")
    TMP.mkdir(parents=True, exist_ok=True)
    records, summary = [], []
    for v in sorted(volumes, key=lambda x: x["volume"]):
        n = int(v["volume"])
        pdf = TMP / f"bukhari-urdu-{n}.pdf"
        print(f"Downloading volume {n}: {v['url']}", flush=True)
        download(v["url"], pdf)
        reader = PdfReader(str(pdf), strict=False)
        page_count, extracted_chars = len(reader.pages), 0
        for i, page in enumerate(reader.pages, start=1):
            text = clean(page.extract_text())
            if text:
                extracted_chars += len(text)
            records.append({
                "collection": "bukhari",
                "language": "ur",
                "volume": n,
                "page": i,
                "text": text,
                "source_pdf": v["url"],
                "extraction": "embedded_text" if text else "empty_page_needs_ocr"
            })
        summary.append({
            "volume": n, "title": v["title"], "source_pdf": v["url"],
            "pdf_bytes": pdf.stat().st_size, "pages": page_count,
            "embedded_text_characters": extracted_chars,
            "pages_with_text": sum(1 for x in records if x["volume"] == n and x["text"]),
            "pages_needing_ocr": sum(1 for x in records if x["volume"] == n and not x["text"])
        })
        if page_count == 0:
            raise SystemExit(f"Volume {n} has no pages")
        print(f"Volume {n}: {page_count} pages, {extracted_chars} extracted characters", flush=True)
    if sum(x["embedded_text_characters"] for x in summary) == 0:
        raise SystemExit("No embedded text found in any PDF. OCR is required; refusing empty import.")
    with OUTPUT.open("w", encoding="utf-8") as f:
        for row in records:
            f.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
    result = {
        "source": "AhleSunnatPak",
        "source_url": catalog.get("source_url"),
        "permission_basis": "Site owner reports explicit republication permission from the site's engineer/administrator in the project conversation; retain written confirmation with project records.",
        "status": "page_level_text_extracted_needs_hadith_alignment_and_quality_review",
        "volumes": summary,
        "total_pages": len(records),
        "total_pages_with_text": sum(1 for x in records if x["text"]),
        "total_pages_needing_ocr": sum(1 for x in records if not x["text"]),
        "output": OUTPUT.name,
        "warning": "Page-level extraction is not yet a hadith-by-hadith aligned edition. Do not merge into canonical hadith records until numbering, boundaries, OCR and translation accuracy are reviewed."
    }
    META.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2), flush=True)

if __name__ == "__main__":
    main()
