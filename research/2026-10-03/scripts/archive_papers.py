#!/usr/bin/env python3
"""Archive openly accessible research PDFs with hashes; never execute downloaded content.

Usage: python archive_papers.py sources/root.json [sources/training_evaluation.json]
Existing files are reused. Downloading a paper does not mean it has been read.
"""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import re
import sys
import urllib.request
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "collected"
OUT.mkdir(parents=True, exist_ok=True)

def fetch(record):
    url = record.get("pdf_url")
    result = {"id": record["id"], "title": record["title"], "source_url": record["url"], "pdf_url": url}
    if not url:
        return dict(result, status="no_pdf_url")
    name = re.sub(r"[^A-Za-z0-9_.-]+", "_", record["id"])
    path = OUT / (name + ".pdf")
    try:
        if not path.exists():
            req = urllib.request.Request(url, headers={"User-Agent": "MERA-research-reading-library/1.0"})
            with urllib.request.urlopen(req, timeout=40) as response:
                data = response.read(30_000_001)
                result["resolved_url"] = response.url
            if len(data) > 30_000_000 or not data.startswith(b"%PDF"):
                raise ValueError("Not a PDF or larger than archive limit")
            path.write_bytes(data)
        data = path.read_bytes()
        result.update(status="archived", local_path=str(path.relative_to(ROOT)), bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        try:
            from pypdf import PdfReader
            reader = PdfReader(path)
            text = "\n\n".join(f"--- PAGE {i+1} ---\n{page.extract_text() or ''}" for i, page in enumerate(reader.pages))
            text_path = path.with_suffix(".txt")
            text_path.write_text(text)
            result.update(pages=len(reader.pages), text_path=str(text_path.relative_to(ROOT)))
        except Exception as error:
            result["extraction_error"] = str(error)
            result["status"] = "pdf_validation_failed"
    except Exception as error:
        result.update(status="failed", error=str(error))
    result["retrieved_utc"] = datetime.now(timezone.utc).isoformat()
    return result

if __name__ == "__main__":
    records = []
    for arg in sys.argv[1:]:
        records.extend(json.loads(Path(arg).read_text()))
    unique = {r["id"]: r for r in records if isinstance(r, dict) and r.get("id")}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(fetch, unique.values()))
    manifest_path = ROOT / "sources" / "download_manifest.json"
    previous = json.loads(manifest_path.read_text()) if manifest_path.exists() else []
    merged = {r["id"]: r for r in previous}
    merged.update({r["id"]: r for r in results})
    manifest_path.write_text(json.dumps(list(merged.values()), indent=2) + "\n")
    for r in results:
        print(r["id"], r["status"], r.get("pages", ""), r.get("error", ""))
