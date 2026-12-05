"""Attach independently verified research to AUDIT inside the existing private ZIP.

No new R2 object, public artifact, endpoint, provider or freshness exception.
Eight payloads remain byte identical. Old readers ignore the optional AUDIT key.
"""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED
from github_models.panel_export import encode, decode, digest, stamp, verify
from tools.panel_publish import check
from tools.mm_quality_verify import verify as verify_quality


def attach(base, report, progress, out):
    manifest=check(base)
    if report.get('production_promotion') is not False or report['quality_score']!={'status':'experimental_definition_only','production_score':None,'top_eligible':False}:
        raise ValueError('quality_promotion_forbidden')
    if (progress['schema']!='multimodel-holdout-progress-v1' or
        any(progress[k] is not False for k in ('independent_validation_ready','calibration_authorized','top_eligible')) or
        progress['independent_settled_fixtures']!=0):
        raise ValueError('holdout_promotion_forbidden')
    with ZipFile(base) as z:payload={n:z.read(n) for n in manifest['files']}
    audit=decode(payload['AUDIT.json']);results=decode(payload['RESULTS.json'])
    bound=max(stamp(manifest['audit_as_of_utc']),stamp(audit['abc']['as_of_utc']))
    if stamp(report['as_of_utc'])>bound:raise ValueError('quality_after_bundle_cutoff')
    role='abc_audit' if 'abc_audit' in manifest['sources'] else 'abc'
    members=manifest['sources'][role].get('members',{})
    for key,source,name in [('history_sha256','source_results','settlement_verified_results'),('events_sha256','source_events','settlement_verified_events')]:
        expected={digest(encode(results[source])),members.get('data/github_models/'+name+'.json')}
        if report['sources'][key] not in expected:raise ValueError('quality_label_source_mismatch')
    # Verify actual labels against the base's source evidence, not merely the
    # arithmetic of self-reported row outcomes.
    evidence={hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest():r
              for rows in (results['source_results'],results['source_events']) for r in rows}
    for row in report['rows']:
        if row['status']!='settled':continue
        source=evidence.get(row.get('source_result_sha256'))
        if source is None or any(row.get(k)!=source.get(v) for k,v in (
                ('source_fixture_id','fixture_id'),('result_published_at_utc','published_at_utc'),
                ('result_completed_at_utc','completed_at_utc'))):
            raise ValueError('quality_row_not_in_verified_labels')
        if row.get('actual_goals')!=[source.get('home_goals'),source.get('away_goals')] or row.get('actual_events')!=source.get('events'):
            raise ValueError('quality_outcome_mismatch')
    audit_review=verify_quality(report)
    if 'mm06' in audit:raise ValueError('quality_already_attached')
    audit['mm06']=dict(schema='multimodel-quality-delivery-v1',report=report,holdout_progress=progress,
        verification={**audit_review,'report_sha256':digest(encode(report))},
        delivery='private_existing_snapshot',historical_report_has_own_cutoff=True)
    payload['AUDIT.json']=encode(audit)
    manifest['files']['AUDIT.json']={'sha256':digest(payload['AUDIT.json']),'bytes':len(payload['AUDIT.json'])}
    # The output is exclusively new and verified BEFORE becoming visible.
    out=Path(out)
    with tempfile.TemporaryDirectory(dir=out.parent) as d:
        tmp=Path(d)/'candidate.zip'
        with ZipFile(tmp,'w',ZIP_DEFLATED) as z:
            for k,v in payload.items():z.writestr(k,v)
            z.writestr('MANIFEST.json',encode(manifest))
        check(tmp)
        import os
        os.link(tmp,out)
    return {'verification':audit_review,'bytes':out.stat().st_size,'audit_uncompressed_bytes':len(payload['AUDIT.json'])}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('base','report','progress','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();print(json.dumps(attach(a.base,json.loads(a.report.read_bytes()),json.loads(a.progress.read_bytes()),a.out)))

if __name__=='__main__':main()
