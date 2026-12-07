#!/usr/bin/env python3
"""OCR AhleSunnatPak Urdu Sahih Bukhari PDFs page by page.

The PDF font maps are unreliable, so OCR is authoritative for this import.
Hadith numbers are recorded only when OCR finds an explicit number label;
unlabelled/ambiguous pages remain flagged for manual alignment.
"""
import json, os, re, subprocess, sys, time, urllib.request
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "data/hadith")
CATALOG = ROOT / "ahlesunnatpak-catalog.json"
OUTPUT = ROOT / "ahlesunnatpak-bukhari-pages.jsonl"
META = ROOT / "ahlesunnatpak-bukhari-extraction.json"
TMP = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "ahlesunnatpak-pdfs"
UA = "Noor-e-Islam/1.0 (authorized Urdu Hadith archive; contact project maintainer)"
DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")

def download(url, target):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    last = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=180) as r, target.open("wb") as f:
                if r.status != 200: raise RuntimeError(f"HTTP {r.status}")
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

def find_number_candidates(text):
    # Only capture numbers explicitly attached to a Hadith-number label.
    normalized = (text or "").translate(DIGITS)
    patterns = [
        r"(?:حدیث|حديث)\s*(?:نمبر|نمبر\s*)\s*[:：#-]?\s*([0-9]{1,6})",
        r"(?:حدیث|حديث)\s*[#:]\s*([0-9]{1,6})",
        r"(?:HADITH|HADEES)\s*(?:NO\.?|NUMBER)\s*[:#-]?\s*([0-9]{1,6})",
    ]
    found = []
    for pattern in patterns:
        for match in re.finditer(pattern, normalized, re.IGNORECASE):
            value = int(match.group(1))
            if value not in found: found.append(value)
    return found

def ocr_page(pdf, page_no, work):
    stem = work / f"page-{page_no:04d}"
    subprocess.run(
        ["pdftoppm", "-f", str(page_no), "-l", str(page_no), "-r", "240",
         "-gray", "-singlefile", "-png", str(pdf), str(stem)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE
    )
    image = Path(str(stem) + ".png")
    try:
        result = subprocess.run(
            ["tesseract", str(image), "stdout", "-l", "urd+ara+eng", "--psm", "6"],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            encoding="utf-8", errors="replace"
        )
        return re.sub(r"[ \t]+", " ", result.stdout).strip()
    finally:
        image.unlink(missing_ok=True)

def main():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    volumes = [v for v in catalog.get("volumes", []) if v.get("collection") == "bukhari" and v.get("language") == "ur"]
    if len(volumes) != 6: raise SystemExit(f"Expected 6 Urdu Bukhari volumes, found {len(volumes)}")
    for command in ("pdftoppm", "tesseract"):
        if subprocess.run(["which", command], capture_output=True).returncode:
            raise SystemExit(f"Missing required OCR command: {command}")
    TMP.mkdir(parents=True, exist_ok=True)
    summary, total_pages, numbered_pages = [], 0, 0
    with OUTPUT.open("w", encoding="utf-8") as out:
        for v in sorted(volumes, key=lambda x: x["volume"]):
            n = int(v["volume"])
            pdf = TMP / f"bukhari-urdu-{n}.pdf"
            work = TMP / f"volume-{n}"
            work.mkdir(exist_ok=True)
            print(f"Downloading volume {n}: {v['url']}", flush=True)
            download(v["url"], pdf)
            reader = PdfReader(str(pdf), strict=False)
            page_count = len(reader.pages)
            volume_numbered = 0
            for i in range(1, page_count + 1):
                text = ocr_page(pdf, i, work)
                candidates = find_number_candidates(text)
                if candidates: volume_numbered += 1
                row = {
                    "collection": "bukhari", "language": "ur", "volume": n, "page": i,
                    "text": text, "hadith_number_candidates": candidates,
                    "number_status": "candidate_found_needs_verification" if candidates else "not_detected_manual_alignment_required",
                    "source_pdf": v["url"], "extraction": "tesseract_ocr_urd_ara_240dpi"
                }
                out.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
                if i % 50 == 0:
                    out.flush()
                    print(f"Volume {n}: OCR page {i}/{page_count}; pages with number candidates {volume_numbered}", flush=True)
            summary.append({
                "volume": n, "title": v["title"], "source_pdf": v["url"],
                "pdf_bytes": pdf.stat().st_size, "pages": page_count,
                "pages_with_hadith_number_candidates": volume_numbered,
                "pages_without_detected_hadith_number": page_count - volume_numbered
            })
            total_pages += page_count
            numbered_pages += volume_numbered
            print(f"Volume {n} complete: {page_count} pages; {volume_numbered} pages with number candidates", flush=True)
    result = {
        "source": "AhleSunnatPak", "source_url": catalog.get("source_url"),
        "permission_basis": "Site owner reports explicit republication permission from the site's engineer/administrator in the project conversation; retain written confirmation with project records.",
        "status": "full_page_ocr_completed_hadith_number_candidates_require_verification_and_hadith_level_segmentation",
        "ocr": {"engine": "Tesseract", "languages": ["urd", "ara", "eng"], "dpi": 240, "page_segmentation_mode": 6},
        "volumes": summary, "total_pages": total_pages,
        "pages_with_hadith_number_candidates": numbered_pages,
        "pages_without_detected_hadith_number": total_pages - numbered_pages,
        "output": OUTPUT.name,
        "warning": "OCR text and detected number candidates are not yet a verified hadith-by-hadith edition. A page may contain multiple hadiths or a hadith may span pages. Review OCR, segment each hadith, and verify numbering against a trusted edition before treating candidates as canonical numbers."
    }
    META.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2), flush=True)

if __name__ == "__main__":
    main()
