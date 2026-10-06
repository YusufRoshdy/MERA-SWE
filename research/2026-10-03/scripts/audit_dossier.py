#!/usr/bin/env python3
"""Check structural integrity of the research deliverable, not scientific truth."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parents[1]
WORKSPACE=ROOT.parents[1]
REQUIRED=["README.md","00_strategy_brief.md","01_challenge_rules_and_competitive_target.md","02_agent_architectures_and_localization.md","03_verification_search_and_ensembles.md","04_training_data_and_models.md","05_evaluation_and_publication.md","06_combinations_and_recommended_system.md","07_experiment_plan_and_decision_gates.md","08_research_prospects.md","09_approach_catalog.md","10_implementation_blueprint.md","BIBLIOGRAPHY.md","references.bib","bibliography_notes.md","RESEARCH_METHOD_AND_AUDIT.md","papers/README.md","reading_logs/README.md","reading_logs/architectures.md","reading_logs/verification.md","reading_logs/training_evaluation.md","reading_logs/foundations_and_frontier.md","sources/source_catalog.json","templates/experiment_manifest.json","templates/evidence_record.json"]

def main():
    report={"scope":"Structural/archival checks only; substantive claims also require human/model source review documented in RESEARCH_METHOD_AND_AUDIT.md", "missing_files":[p for p in REQUIRED if not (ROOT/p).is_file()],"broken_local_links":[],"invalid_json":[],"unrendered_citations":[],"pdf_provenance_errors":[]}
    for path in ROOT.rglob("*.json"):
        try:json.loads(path.read_text())
        except Exception as e:report["invalid_json"].append({"path":str(path.relative_to(ROOT)),"error":str(e)})
    for path in ROOT.rglob("*.md"):
        content=path.read_text()
        if re.search(r"[\ue200\ue201\ue202]|turn\d+(?:search|view|academia)\d+",content):report["unrendered_citations"].append(str(path.relative_to(ROOT)))
        for raw in re.findall(r"\[[^\]]*\]\((<[^>]+>|[^)]+)\)",content):
            target=raw.strip().strip('<>')
            if re.match(r"(?:https?|mailto|codex|app):",target) or target.startswith('#'):continue
            target=unquote(target.split('#')[0])
            if not target:continue
            candidate=Path(target) if target.startswith('/') else path.parent/target
            if not candidate.exists():report["broken_local_links"].append({"file":str(path.relative_to(ROOT)),"target":target})
    proofs={}
    for record in json.loads((ROOT/'sources/architectures.json').read_text()):
        a=record.get('archive',{})
        if a.get('path') and a.get('validation',{}).get('status')=='parsed_all_pages':proofs[a['path']]={'sha256':a['sha256'],'pages':a['validation']['page_count']}
    for folder in ['verification','collected']:
        validation=ROOT/'papers'/folder/'parse_validation.json'
        if validation.exists():
            for r in json.loads(validation.read_text())['results']:
                name=r.get('path') or f"papers/{folder}/{r['file']}"
                if r['status'] in ['valid','all_pages_parsed_and_extracted']:proofs[name]={'sha256':r['sha256'],'pages':r['pages']}
    for p in ROOT.glob('papers/**/*.pdf'):
        name=str(p.relative_to(ROOT));proof=proofs.get(name)
        if not proof:report['pdf_provenance_errors'].append({'path':name,'error':'No successful all-page parse evidence'})
        elif hashlib.sha256(p.read_bytes()).hexdigest()!=proof['sha256']:report['pdf_provenance_errors'].append({'path':name,'error':'Hash differs from parsed artifact'})
    report['valid_pdf_files']=len(proofs)
    report['validated_pdf_pages']=sum(x['pages'] for x in proofs.values())
    report['json_file_count']=len(list(ROOT.rglob('*.json')))
    report['markdown_file_count']=len(list(ROOT.rglob('*.md')))
    catalog=json.loads((ROOT/'sources/source_catalog.json').read_text())
    report['source_records']=catalog['record_count'];report['canonical_source_families']=catalog['canonical_source_family_count']
    report['future_dated_records']=[r['id'] for r in catalog['records'] if r.get('date') and r['date']>'2026-10-03']
    status=subprocess.run(['/Library/Developer/CommandLineTools/usr/bin/git','-C',str(WORKSPACE/'upstream/SWE-MERA-CHALLENGE'),'status','--porcelain'],capture_output=True,text=True)
    report['upstream_checkout_clean']=status.returncode==0 and not status.stdout.strip()
    report['upstream_status_error']=status.stderr.strip() or None
    errors=['missing_files','broken_local_links','invalid_json','unrendered_citations','pdf_provenance_errors','future_dated_records']
    report['passed']=all(not report[k] for k in errors) and report['upstream_checkout_clean']
    (ROOT/'sources/final_audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
