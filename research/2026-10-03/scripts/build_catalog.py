#!/usr/bin/env python3
"""Build the dossier's navigable source index without changing source records."""
import collections
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
FILES = ["root", "classical", "architectures", "verification", "training_evaluation"]
LOGS = {"root":"foundations_and_frontier", "classical":"foundations_and_frontier", "architectures":"architectures", "verification":"verification", "training_evaluation":"training_evaluation"}

def canonical(record):
    for field in ("url", "pdf_url"):
        match = re.search(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})(?:v\d+)?", record.get(field) or "")
        if match:
            return "arxiv:" + match.group(1)
    return record["url"].rstrip("/")

def escape(value):
    return str(value or "—").replace("|", "\\|").replace("\n", " ")

def main():
    records=[]
    downloads={r['id']:r for r in json.loads((ROOT/'sources/download_manifest.json').read_text())}
    for name in FILES:
        for record in json.loads((ROOT/"sources"/(name+".json")).read_text()):
            merged=dict(record, catalog_origin=name, canonical_family=canonical(record), reading_log="reading_logs/"+LOGS[name]+".md")
            if record['id'] in downloads:
                merged['local_archive']=downloads[record['id']]
            records.append(merged)
    ids=[r["id"] for r in records]
    if len(ids)!=len(set(ids)):
        raise ValueError("Duplicate source IDs")
    groups=collections.defaultdict(list)
    for r in records:groups[r["canonical_family"]].append(r["id"])
    catalog={"research_date":"2026-10-03", "record_count":len(records), "canonical_source_family_count":len(groups), "note":"Records may inspect different versions or aspects of one paper. Date semantics differ by source record; archival availability does not imply full reading.", "families":dict(groups), "records":records}
    (ROOT/"sources/source_catalog.json").write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+"\n")
    lines=["# Bibliography and source index", "", f"**{len(records)} source records covering {len(groups)} canonical source families**, checked for this 2026-10-03 research snapshot. This includes papers, software documentation, official rules and benchmark pages; it is not a count of independently replicated studies.", "", "Versions and reading depth remain explicit in the [structured catalog](sources/source_catalog.json). The [BibTeX library](references.bib) has separate [metadata notes](bibliography_notes.md). Downloaded documents are indexed in the [paper library](papers/README.md).", ""]
    for name in FILES:
        lines.extend(["## "+name.replace("_"," ").title(),"",f"[Reading log](reading_logs/{LOGS[name]}.md)","", "| ID | Source | Year | Reading depth | Local copy |", "|---|---|---|---|---|"])
        for r in records:
            if r["catalog_origin"]==name:
                archive=r.get('local_archive',{})
                local=r.get('local_pdf') or r.get('archive',{}).get('path') or (archive.get('local_path') if archive.get('status')=='archived' else None) or r.get('local_html') or archive.get('fallback_html')
                link=f"[Open]({local})" if local else '—'
                lines.append(f"| {r['id']} | [{escape(r['title'])}]({r['url']}) | {escape(r.get('year'))} | {escape(r['reading_depth'])} | {link} |")
        lines.append("")
    lines.extend(["## Multiple records for the same source family", "", "These are deliberate: different research tracks inspected different aspects or revisions. Never add their results together as independent evidence.", ""])
    for family,group_ids in groups.items():
        if len(group_ids)>1:lines.append(f"- `{family}`: "+", ".join(group_ids))
    (ROOT/"BIBLIOGRAPHY.md").write_text("\n".join(lines)+"\n")
    pdfs=list(ROOT.glob("papers/**/*.pdf"))
    approach_ids=re.findall(r"^\| ([LAPVDB]\d{2}) \|",(ROOT/"09_approach_catalog.md").read_text(),re.M)
    words=sum(len(p.read_text().split()) for p in ROOT.glob("*.md")) + sum(len(p.read_text().split()) for p in (ROOT/"reading_logs").glob("*.md"))
    stats={"source_records":len(records), "source_families":len(groups), "arxiv_paper_families":sum(k.startswith('arxiv:') for k in groups), "pdf_files":len(pdfs), "approach_catalog_entries":len(approach_ids), "main_and_reading_log_words":words, "source_file_sha256":{n:hashlib.sha256((ROOT/'sources'/(n+'.json')).read_bytes()).hexdigest() for n in FILES}}
    (ROOT/"sources/catalog_statistics.json").write_text(json.dumps(stats,indent=2)+"\n")
    print(json.dumps(stats,indent=2))

if __name__=="__main__":main()
