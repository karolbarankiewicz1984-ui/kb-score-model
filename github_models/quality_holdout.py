"""Prospective, prediction-only holdout receipts from the existing frozen cycle.

No providers, labels, fitting, publishing or production parameter changes.
Receipts reserve observations; unknown training lineage blocks validation.
"""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import re
from pathlib import Path
import subprocess

from github_models.quality_audit import stamp, digest, finite

BASELINE_SHA='bc77240ba97481b278cf4e793c9e012b98bd6b64'
START='2026-12-05T00:00:00+01:00'


def physical(f):
    fields=('country_code','league_id','home_team_id','away_team_id')
    if any(not isinstance(f.get(k),str) or not f[k].strip() for k in fields):
        raise ValueError('incomplete_native_identity')
    return [*(f[k] for k in fields),stamp(f['kickoff_utc']).date().isoformat()]


def exclusions(queues):
    ids=set();identities=set()
    for q in queues:
        for f in q['fixtures']:
            ids.add(str(f['fixture_id']))
            try:identities.add(digest(physical(f)))
            except (ValueError,KeyError,TypeError):pass
    return ids,identities


def collect(bundle, baseline_queues, *, observed_at, source_run, source_attempt, source_sha):
    """Capture before kickoff, fail closed, keep all models for whole fixtures.

    Conservatively exclude EVERY queued baseline fixture (not only accepted picks).
    Registration in PR #103 predates START; original freeze must also be >= START.
    No result fields from daily audit are read. Training eligibility remains unknown.
    """
    now=stamp(observed_at);start=stamp(START)
    if now<start:raise ValueError('holdout_not_started')
    if not re.fullmatch(r'[1-9][0-9]*',str(source_run)) or not re.fullmatch(r'[1-9][0-9]*',str(source_attempt)) or not re.fullmatch(r'[a-f0-9]{40}',source_sha):
        raise ValueError('invalid_source_attempt')
    cutoffs={stamp(b['generated_at_utc']) for b in bundle.values()}
    if len(cutoffs)!=1 or not start<=next(iter(cutoffs))<=now:raise ValueError('freeze_outside_registered_window')
    ids,identities=exclusions(baseline_queues)
    fixtures=bundle['queues']['fixtures'];by_id={str(f['fixture_id']):f for f in fixtures}
    if len(by_id)!=len(fixtures):raise ValueError('duplicate_fixture')
    payloads={'frozen':'predictions','markets':'markets','shadow':'candidates'}
    for kind,field in payloads.items():
        for r in bundle[kind][field]:
            if str(r['fixture_id']) not in by_id:raise ValueError('orphan_prediction')
    accepted=[];reasons=Counter()
    for fid,f in sorted(by_id.items()):
        try:
            if fid in ids or digest(physical(f)) in identities:raise ValueError('previously_observed_fixture')
            if not now<stamp(f['kickoff_utc']):raise ValueError('receipt_not_prematch')
            records={kind:[r for r in bundle[kind][field] if str(r['fixture_id'])==fid] for kind,field in payloads.items()}
            if not any(records.values()):raise ValueError('no_frozen_prediction')
            for rows in records.values():
                for r in rows:
                    if not next(iter(cutoffs))==stamp(r['frozen_at_utc'])<stamp(f['kickoff_utc']):
                        raise ValueError('forecast_freeze_mismatch')
                    for k in ('probability','p_home','p_draw','p_away'):
                        if k in r and (not finite(r[k]) or not 0<=r[k]<=1):raise ValueError('invalid_frozen_probability')
                    if any(k in r for k in ('hit','actual_goals','actual_events','result_published_at_utc')):
                        raise ValueError('outcome_in_prediction')
            accepted.append(dict(fixture=f,physical_identity_sha256=digest(physical(f)),records=records,
                quality_feature_receipt=dict(observed_at_utc=now.isoformat(),
                    forecast_frozen_at_utc=next(iter(cutoffs)).isoformat(),
                    probabilities_source='immutable_records_above',
                    present_lanes=[k for k,v in records.items() if v],
                    native_identity_complete=True,training_result_availability_proven=False,
                    completeness_before_forecast_proven=False,score=None,top_eligible=False)))
        except (ValueError,KeyError,TypeError) as e:reasons[str(e) if isinstance(e,ValueError) else 'incomplete_record']+=1
    return dict(schema='multimodel-holdout-receipt-v1',registered_start_utc=stamp(START).isoformat(),
                baseline_archive_sha=BASELINE_SHA,baseline_excluded_fixtures=len(ids),baseline_ids_sha256=digest(sorted(ids)),
                observed_at_utc=now.isoformat(),source_run=str(source_run),source_attempt=str(source_attempt),source_sha=source_sha,
                source_sha256={k:digest(v) for k,v in bundle.items()},fixtures=accepted,rejections=dict(reasons),
                independent_validation_ready=False,independent_settled_fixtures=0,calibration_authorized=False,
                blockers=['training_lineage_and_48h_embargo_unproven','features_hypotheses_and_final_evaluation_not_locked'],
                meaning='reserved_prediction_pool_not_validated_holdout',paid_api_calls=0)


def save_receipt(directory,receipt):
    """Idempotent immutable file, atomic publication; parallel writers cannot replace it."""
    import os
    import tempfile
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    path=directory/(receipt['source_run']+'-'+receipt['source_attempt']+'.json')
    raw=(json.dumps(receipt,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n').encode()
    fd,temp=tempfile.mkstemp(dir=directory)
    try:
        with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
        try:os.link(temp,path)
        except FileExistsError:
            if path.read_bytes()!=raw:raise ValueError('immutable_receipt_conflict')
    finally:os.unlink(temp)
    return path


def merge_receipts(receipts):
    """Deduplicate repeated cycle receipts by whole fixture, never count retries.

    First actually observed freeze wins. Quarantine identity changes/aliases
    rather than retroactively promoting later forecasts into the same sample.
    """
    from collections import defaultdict
    groups=defaultdict(list);identities=defaultdict(set);aliases=defaultdict(set)
    kickoffs=defaultdict(set);cycles={}
    for r in receipts:
        if (r['schema']!='multimodel-holdout-receipt-v1' or r['baseline_archive_sha']!=BASELINE_SHA
                or r['independent_validation_ready'] is not False):
            raise ValueError('invalid_receipt')
        cycle=(r['source_run'],r['source_attempt'])
        proof=(r['source_sha'],digest(r['source_sha256']))
        if cycle in cycles and cycles[cycle]!=proof:raise ValueError('conflicting_source_attempt')
        cycles[cycle]=proof
        for item in r['fixtures']:
            f=item['fixture'];fid=f['fixture_id'];pid=digest(physical(f))
            if pid!=item['physical_identity_sha256'] or not stamp(START)<=stamp(r['observed_at_utc'])<stamp(f['kickoff_utc']):
                raise ValueError('invalid_receipt_chronology_or_identity')
            identities[fid].add(pid);aliases[pid].add(fid)
            kickoffs[fid].add(stamp(f['kickoff_utc']))
            groups[fid].append((stamp(r['observed_at_utc']),item))
    out=[];quarantined=[]
    for fid,items in sorted(groups.items()):
        if len(identities[fid])!=1 or len(kickoffs[fid])!=1 or any(len(aliases[p])>1 for p in identities[fid]):
            quarantined.append(fid);continue
        items.sort(key=lambda i:i[0]);first=items[0]
        if len({digest(i[1]) for i in items if i[0]==first[0]})>1:
            quarantined.append(fid);continue
        out.append(first[1])
    return dict(fixtures=out,quarantined_fixture_ids=quarantined,reserved_fixtures=len(out),
                independent_settled_fixtures=0,independent_validation_ready=False)


def git_json(root,sha,path):
    return json.loads(subprocess.check_output(['git','-C',str(root),'show',sha+':'+path]))


def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('archive','freeze-sha','day','source-run','source-attempt','out'):p.add_argument('--'+k,required=True)
    a=p.parse_args()
    # Read fixed commits, never moving worktree files or postmatch results.
    baseline_paths=subprocess.check_output(['git','-C',a.archive,'ls-tree','-r','--name-only',BASELINE_SHA,'--','queues'],text=True).splitlines()
    if not baseline_paths:raise ValueError('baseline_missing')
    queues=[git_json(a.archive,BASELINE_SHA,s) for s in baseline_paths if s.endswith('.json')]
    relative=a.day+'/'+a.source_run+'.json'
    bundle={k:git_json(a.archive,a.freeze_sha,k+'/'+relative) for k in ('queues','frozen','markets','shadow')}
    receipt=collect(bundle,queues,observed_at=datetime.now(timezone.utc).isoformat(),source_run=a.source_run,source_attempt=a.source_attempt,source_sha=a.freeze_sha)
    path=save_receipt(a.out,receipt)
    print(json.dumps(dict(receipt=str(path),reserved_fixtures=len(receipt['fixtures']),independent_validation_ready=False)))

if __name__=='__main__':main()
